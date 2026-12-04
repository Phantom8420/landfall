# DRAFT - educational analysis, not advice.
PY ?= .venv/Scripts/python

.PHONY: all fetch build coverage test

all: fetch build coverage test

fetch:
	$(PY) -m data.fetch

build:
	$(PY) -m data.build

coverage:
	$(PY) -m data.coverage

test:
	$(PY) -m pytest -q
