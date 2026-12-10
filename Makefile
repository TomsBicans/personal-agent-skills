.DEFAULT_GOAL := check
.PHONY: install check

ifeq ($(OS),Windows_NT)
PYTHON ?= python
else
PYTHON ?= python3
endif

DEST_ARG = $(if $(DEST),--dest "$(DEST)")

install:
	"$(PYTHON)" manage_skills.py install $(DEST_ARG)

check:
	"$(PYTHON)" manage_skills.py check $(DEST_ARG)
