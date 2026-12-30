.PHONY: help install install-dev lint typecheck test coverage interop fences validate roadmaps quality catalog stats stale docs sync-readme check-readme consistency clean all ci

help:
	@echo "Claude Skills Library - Makefile"
	@echo "  install       pip install -e . (editable mode)"
	@echo "  install-dev   pip install -e .[dev]"
	@echo "  lint          Run ruff check"
	@echo "  typecheck     Run mypy (strict)"
	@echo "  test          Run pytest suite"
	@echo "  coverage      Run pytest with coverage report"
	@echo "  interop       Cross-agent portability check"
	@echo "  fences        Validate python code fences in skills"
	@echo "  validate      Validate all skills"
	@echo "  roadmaps      Validate roadmap track JSON files"
	@echo "  quality       Quality analysis report"
	@echo "  catalog       Regenerate skills_catalog.json"
	@echo "  stats         Show library statistics"
	@echo "  docs          Build docs site from catalog"
	@echo "  sync-readme   Sync README.md with skills_catalog.json"
	@echo "  check-readme  Fail if README.md is stale"
	@echo "  consistency   Verify built site (links, CSS, index, roadmaps)"
	@echo "  clean         Remove Python cache files"
	@echo "  all           Full chain: lint > catalog > test > validate > docs"
	@echo "  ci            Same as all (CI entrypoint)"

install:
	pip install -e .

install-dev:
	pip install -e ".[dev]"

lint:
	python -m ruff check src tests scripts

typecheck:
	python -m mypy src tests

test: catalog
	python -m pytest tests/ -v --tb=short

coverage: catalog
	python -m pytest --cov=src/claude_skills --cov=scripts --cov-report=term-missing --cov-fail-under=90 tests/

interop:
	python scripts/check_agent_interop.py

fences:
	python scripts/check_python_fences.py

validate:
	python -m claude_skills.cli validate --dir .claude/skills

roadmaps:
	python scripts/validate_roadmaps.py
conveyors:
	python scripts/validate_conveyors.py

quality:
	python -m claude_skills.cli quality --dir .claude/skills --json quality-report.json

catalog:
	python -m claude_skills.cli catalog

stats:
	python -m claude_skills.cli stats --dir .claude/skills

stale:
	python -m claude_skills.cli stale --dir .claude/skills

docs:
	python scripts/build_docs.py --catalog skills_catalog.json --output-dir docs

sync-readme:
	python scripts/sync_readme.py
sync-npm:
	python scripts/sync_npm.py

check-readme:
	python scripts/sync_readme.py --check

consistency:
	python scripts/check_site_consistency.py
audit:
	python -m pip_audit -r requirements.txt

clean:
	python -c "import pathlib, shutil; [shutil.rmtree(p) for p in pathlib.Path('.').rglob('__pycache__') if p.is_dir()]"
	python -c "import pathlib; [p.unlink() for p in pathlib.Path('.').rglob('*.pyc') if p.is_file()]"

all: lint typecheck test interop fences validate roadmaps quality catalog sync-readme check-readme docs consistency
	@echo "All checks passed!"

ci: all