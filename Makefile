PY ?= python3
SKILL := skills/buk
DEMO := flashes/dagger-heart

# Every target starts with buk- (":" is reserved by make).
.PHONY: buk-help buk-link buk-test buk-demo buk-classics buk-motifs buk-package \
        buk-research-list buk-research-fetch buk-coverage buk-clean

buk-help:
	@echo "make buk-link            link the skill for Claude Code (.claude/skills/buk)"
	@echo "make buk-test            end-to-end tests"
	@echo "make buk-demo            rebuild the dagger-heart example flash and its stencils"
	@echo "make buk-classics        rebuild the library of real flashes (CC0 images required)"
	@echo "make buk-motifs          rebuild the drawn pieces and their plates"
	@echo "make buk-package         dist/buk.zip to upload to claude.ai (Skills)"
	@echo "make buk-research-list   list the videos (research/sources.yaml)"
	@echo "make buk-research-fetch  transcribe a batch of 5 videos (stops when coverage is reached)"
	@echo "make buk-coverage        research coverage status"
	@echo "make buk-clean           remove dist/ and caches"

buk-link:
	mkdir -p .claude/skills && rm -f .claude/skills/buk && ln -sfn ../../skills/buk .claude/skills/buk
	@echo ".claude/skills/buk -> skills/buk"

buk-test:
	$(PY) -m unittest discover -s tests -v

buk-demo:
	$(PY) $(SKILL)/assets/flash/_generate_dagger_heart.py
	mkdir -p $(DEMO)
	cp $(SKILL)/assets/flash/dagger_heart.svg $(DEMO)/dagger-heart.svg
	$(PY) $(SKILL)/scripts/buk_validate.py $(DEMO)/dagger-heart.svg
	$(PY) $(SKILL)/scripts/buk_stencil.py $(DEMO)/dagger-heart.svg --by both --out $(DEMO)/stencils

buk-classics:
	$(PY) research/design/flash_cc0.py

buk-motifs:
	$(PY) $(SKILL)/assets/components/_generate_examples.py

buk-package:
	rm -rf dist && mkdir -p dist
	cd skills && zip -rq ../dist/buk.zip buk -x '*/__pycache__/*' '*.pyc' '*/.DS_Store'
	@echo "dist/buk.zip ready"

buk-research-list:
	$(PY) research/scripts/harvest.py list

buk-research-fetch:
	$(PY) research/scripts/harvest.py fetch -n 5

buk-coverage:
	$(PY) research/scripts/coverage.py

buk-clean:
	rm -rf dist
	find . -name __pycache__ -type d -prune -exec rm -rf {} +
