# Troupe PDF user guide

`main.pdf` is the external user guide; `main-internal.pdf` is the internal
guide for project contributors and agents. The manual uses the original presentation
from commit `49676d2`: Times text, Computer Modern mathematics, unscaled `zlmtt`,
3 cm A4 margins, the original heading and paragraph settings, and the original
listing frames, background, and comment styling. `prelude.tex` and `defs.tex`
are unchanged from that baseline. Alternative styles are retired.

Content is organized by prerequisites: basic values and expressions, functions
and patterns, syntactic variants, modules, local concurrency, DC labels,
monitoring, downgrading, mailboxes, and networking. Detailed language mechanisms
follow the main progression. Separate parts cover application libraries and
compiler/runtime options; reference appendices follow. The library part includes
`Unit` for testing application programs. `Bench`, `TestQuestions`, and
`VariantsDemo` are documented in the implementation appendix: the latter two
are regression fixtures, not application libraries. Collection entries distinguish
ordinary operations from representation inspection and validation.

## Version and edition

The language designation is **Troupe 2 (Beta)**. Manual editions use a date,
not semantic version numbers. A new distributed revision updates the edition
date; corrections distributed on the same day belong to that day's edition.
The build reports retain the exact PDF hash and the implementation snapshot
used for example checks. Rebuilding the same sources does not by itself create
a new edition.

The two title-page fields are defined once in `main.tex` as `\guideversion`
and `\guideedition`. Retain the beta designation until the author declares
the language ready to leave beta. A changed manual date makes no claim about
compatibility between runtime revisions.

## Built-in reference

The language-reference appendix documents the application interfaces, grouped
by purpose in `chapters/builtins-values.tex` and `chapters/builtins-stateful.tex`.
`chapters/builtins-internal.tex` separately documents compiler support,
receive-protocol primitives, diagnostics, and implementation/test hooks.
This grouping describes use, not a new runtime visibility boundary or an API
stability guarantee.

The inventory in `editorial/builtin-inventory.tsv` accounts for all 109 names
recognized by `compiler/src/BaseFunctions.hs`: 89 in the application reference
and 20 in the implementation appendix. It records source locations and manual
targets. The ordinary `authority` binding and `raisedTo` expression are also
described, with their distinction from function calls made explicit. Raw
JavaScript helpers used by generated code have separate calling conventions;
the appendix identifies the source files that define them.

The source audit identifies broken `_getSystemProcess` and `_setFailureRate`
hooks. Their entries describe the defects rather than promise successful calls.
The documentation revision does not fix those runtime implementations.

## Build and check

The standard library chapter on HTTPS imports the loopback scenarios
from the implementation. Use a built Troupe checkout containing both
`tests/rt/https-endpoint/` and the existing region examples. The internal
edition also needs the DLM examples.

With LaTeX/latexmk installed and a built sibling Troupe checkout:

```sh
/usr/bin/make external TROUPE=../Troupe  # main.pdf (also: make pdf)
/usr/bin/make internal TROUPE=../Troupe  # main-internal.pdf
/usr/bin/make check TROUPE=../Troupe     # external listings
/usr/bin/make check-internal TROUPE=../Troupe  # includes experimental listings
```

The default target runs `check`; `pdf`, `external`, and `internal` only typeset.
Each edition has an independent directory under `build/`, including its listing
manifest, source index, LaTeX auxiliary files, and test reports. Both editions
can be built with `make -j2 external internal`. `check-local` and `check-network`
check the external edition; `make check-internal CHECK_SCOPE=local` (or `network`)
selects the corresponding internal checks.

The LaTeX conditional `\ifguideinternal ... \fi` marks experimental material.
It is false by default; the internal build driver defines `\GuideInternalEdition`
to enable it. The internal cover identifies its edition. The DLM chapter and
DLM-specific references and configuration details are included only internally.
Keep their source in place, and guard cross-references with the same conditional.
Both editions retain the implementation and diagnostic appendix.

Build Troupe's compiler
first if its source changed. The check target refreshes the runtime and library
builds, then delegates imported local listings to the existing `bin/golden`
harness, distributed examples to the Node multinode tests, and HTTPS
scenarios to `tests/rt/https-endpoint/test-https-endpoint.mjs`. The latter
two run under `check-network`. The HTTPS driver starts its own loopback
server and requires Node and OpenSSL. No new testing
framework or golden format is introduced.

## Imported listings

Use `\guideexample[listing options]{tests/path.trp}{Caption}`. The file is read
directly from the implementation checkout. `firstline`, `lastline`, or `linerange`
may select an excerpt; prose identifies omitted context. The check executes the
complete fixture, including its existing options, input, and model configuration.

Use `\guidemoduleexample[listing options]{module.trp}{consumer-fixture.trp}{Caption}`
for modules. The existing consumer compiles and exercises the module.

`manual-support.tex` supplies literal-character handling using the original
`\textcode` font, notation, and these imports. Source dollar signs remain literal
in imported listings (`mathescape=false` locally); the original global listing
settings remain unchanged except for the requested `showstringspaces=false`.
Comment Unicode mappings support existing source text.
Listings retain fixed columns and no wrapping. Choose compact excerpts that fit
those original settings; do not shrink fonts or restyle the manual to fit code.

LaTeX records selected fixtures in `build/<edition>/listings.txt`. The small adapter in
`tools/check-listings.py` selects and invokes existing harness cases; missing
fixtures, golden references, or discovery matches fail. It does not generate
expected output. `check-local` and `check-network` select one scope.

## Validation

Before the editions were separated, the 61-fixture manifest passed 236 existing local golden cases (59 local
files, optimized and unoptimized in both color modes). The basic-echo multinode
group passed with and without a relay. Reports and logs remain under `build/`.
The restoration added eight existing fixtures; no fixture or golden reference
was changed during this prose revision.

Listing captions contain no source paths. The reproducibility appendix indexes
the imported listings, with links back to each listing and module consumer
associations where applicable. These anchors and paths were checked.

The original author's suitable explanations have been restored. The records in
`editorial/original-*-restoration.txt` identify the restored passages and explain
necessary semantic corrections and exclusions. `editorial/publication-reading.txt`
records the original publications consulted and exactly how much was read.

The subsequent prose review uses the author's OCaml primer as an additional
exemplar. It covers the language, security, libraries, tool reference, and
appendices; `editorial/close-prose-review.txt` records the scope and decisions.
The imported fixture set and source hashes remain unchanged from the successful
harness runs above. The prose review does not claim a new runtime test run.
During final verification, concurrent changes to the DLM model and its property
tests were detected, along with their compiled artifacts. The earlier reports
therefore do not validate that newer implementation. The close-layout review
records the changed paths and hashes.

The original PDF is retained as `build/original-main.pdf`. The source inventory,
organization decisions, and remaining implementation findings are recorded in
`editorial/coverage-audit.txt`.
