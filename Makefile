BUMP ?= patch

test:
	uv run pytest

release:
	./release.sh $(BUMP)
