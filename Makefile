TROUPE ?= ../Troupe
LATEXMK ?= latexmk
CHECK_SCOPE ?= all
GUIDE_STYLE ?= times-lmvtt

.PHONY: all pdf external internal check check-local check-network check-internal clean

all: check

# Each edition has its own driver, configuration, auxiliary files and listings.
# main.pdf is always the external edition; main-internal.pdf includes experiments.
# Switch visual style via GUIDE_STYLE=times-lmvtt | times-web | cm-web.
pdf: external

external internal:
	mkdir -p build/$@
	@printf '\\def\\TroupeRoot{\\detokenize{%s}}\n' "$(abspath $(TROUPE))" > build/$@/config.tex
	@{ printf '\\def\\GuideBuildDir{build/%s}\n' '$@'; \
	   printf '\\def\\GuideStyle{%s}\n' '$(GUIDE_STYLE)'; \
	   if [ '$@' = internal ]; then printf '\\def\\GuideInternalEdition{}\n'; fi; \
	   printf '\\input{main.tex}\n'; } > build/$@/edition.tex
	$(LATEXMK) -pdf -interaction=nonstopmode -halt-on-error -file-line-error -recorder -outdir=build/$@ -jobname=main build/$@/edition.tex
	cp build/$@/main.pdf $(if $(filter internal,$@),main-internal.pdf,main.pdf)

check-local: CHECK_SCOPE = local
check-network: CHECK_SCOPE = network
check check-local check-network: external
	$(MAKE) -C "$(TROUPE)" rt lib/out/.build-stamp
	python3 tools/check-listings.py --troupe "$(TROUPE)" --manifest build/external/listings.txt --scope $(CHECK_SCOPE)

check-internal: internal
	$(MAKE) -C "$(TROUPE)" rt lib/out/.build-stamp
	python3 tools/check-listings.py --troupe "$(TROUPE)" --manifest build/internal/listings.txt --scope $(CHECK_SCOPE)

clean:
	$(LATEXMK) -C main.tex
	rm -f main-internal.pdf
	rm -rf build
