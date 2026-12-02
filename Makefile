TROUPE ?= ../Troupe
LATEXMK ?= latexmk

.PHONY: all pdf check check-local check-network config clean

all: check

config:
	mkdir -p build
	@printf '\\def\\TroupeRoot{\\detokenize{%s}}\n' "$(abspath $(TROUPE))" > build/config.tex

pdf: config
	$(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error -file-line-error -recorder main.tex

check: pdf
	$(MAKE) -C "$(TROUPE)" rt lib/out/.build-stamp
	python3 tools/check-listings.py --troupe "$(TROUPE)"

check-local: pdf
	$(MAKE) -C "$(TROUPE)" rt lib/out/.build-stamp
	python3 tools/check-listings.py --troupe "$(TROUPE)" --scope local

check-network: pdf
	$(MAKE) -C "$(TROUPE)" rt lib/out/.build-stamp
	python3 tools/check-listings.py --troupe "$(TROUPE)" --scope network

clean:
	$(LATEXMK) -C main.tex
	rm -rf build
