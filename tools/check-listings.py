#!/usr/bin/env python3
"""Delegate the PDF's imported fixtures to Troupe's existing test harnesses."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("--troupe", type=Path, required=True)
parser.add_argument("--manifest", type=Path, default=Path("build/external/listings.txt"))
parser.add_argument("--scope", choices=("all", "local", "network"), default="all")
args = parser.parse_args()
root = args.troupe.resolve()
paths = sorted(set(args.manifest.read_text().splitlines()))
if not paths:
    sys.exit("No imported listings: build the PDF before checking it.")
local, network, https = [], set(), []
for name in paths:
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file() or path.suffix != ".trp":
        sys.exit(f"Invalid listing source: {name}")
    if name.startswith(("tests/rt/pos/", "tests/rt/neg/", "tests/lib/")):
        if "modsrc" in path.parts:
            sys.exit(f"List the runnable importing fixture instead of module source: {name}")
        for suffix in (".golden", ".nocolor.golden"):
            if not path.with_suffix(suffix).is_file():
                sys.exit(f"Missing existing golden reference: {path.with_suffix(suffix)}")
        local.append(name)
    elif Path(name).parent == Path("tests/rt/https-endpoint/scenarios"):
        if not path.with_suffix(".expected").is_file():
            sys.exit(f"Missing HTTPS reference: {path.with_suffix('.expected')}")
        https.append(path.stem)
    elif name.startswith("tests/rt/multinode-tests/"):
        group = Path(*Path(name).parts[:4]) / "config.json"
        if not (root / group).is_file():
            sys.exit(f"Missing existing multinode configuration: {group}")
        network.add(str(group))
    else:
        sys.exit(f"Listing is not in an existing supported harness: {name}")

def git(*command):
    return subprocess.check_output(["git", *command], cwd=root, text=True).strip()

report = {"scope": args.scope, "troupe": str(root), "head": git("rev-parse", "HEAD"),
          "branch": git("branch", "--show-current"), "status_before": git("status", "--short"),
          "listings": {name: hashlib.sha256((root / name).read_bytes()).hexdigest()
                       for name in paths}, "runs": [], "passed": False}
out = args.manifest.parent
out.mkdir(exist_ok=True)

def run(command, log_name):
    print("Running", " ".join(command), flush=True)
    with (out / log_name).open("w") as log:
        log.write("COMMAND " + json.dumps(command) + "\n")
        log.flush()
        result = subprocess.run(command, cwd=root, stdout=log, stderr=subprocess.STDOUT)
    report["runs"].append({"command": command, "log": log_name, "exit_code": result.returncode})


try:
    if local and args.scope in ("all", "local"):
        # Like Troupe's test/local target, provide the directory used by save and restore.
        (root / "out").mkdir(exist_ok=True)
        pattern = " || ".join("$NF == " + json.dumps(name) for name in local)
        for color in ([], ["--no-color"]):
            command = [str(root / "bin/golden"), *color, "--pattern", pattern]
            discovered = subprocess.check_output([*command, "--list-tests"], cwd=root, text=True)
            for name in local:
                if sum(line.endswith(name) for line in discovered.splitlines()) != 2:
                    raise RuntimeError(f"Expected optimized and unoptimized golden cases for {name}")
            run(command, "golden-nocolor.log" if color else "golden-color.log")
    if args.scope in ("all", "network"):
        if https:
            run(["node", "tests/rt/https-endpoint/test-https-endpoint.mjs", *https], "https.log")
        for index, config in enumerate(sorted(network)):
            scenarios = Path(config).parents[1] / "scenarios.test.mjs"
            if (root / scenarios).is_file():
                if Path(config).parent.name != "basic-echo":
                    raise RuntimeError(f"No Node test selected for {config}")
                command = ["node", "--test", "--test-name-pattern=basic-echo", str(scenarios)]
            else:
                command = [str(root / "scripts/multinode-runner.sh"), config]
            run(command, f"network-{index}.log")
    changed = [name for name, digest in report["listings"].items()
               if hashlib.sha256((root / name).read_bytes()).hexdigest() != digest]
    if changed:
        raise RuntimeError(f"Listing sources changed during validation: {changed}")
    report["passed"] = all(run["exit_code"] == 0 for run in report["runs"])
finally:
    report["status_after"] = git("status", "--short")
    (out / "listing-checks.json").write_text(json.dumps(report, indent=2) + "\n")
if not report["passed"]:
    sys.exit(f"Existing harness checks failed; see {out / 'listing-checks.json'} and its logs.")
print(f"Checked {len(local)} local listing files and {len(network)} network groups, {len(https)} HTTPS scenarios; scope={args.scope}.")
