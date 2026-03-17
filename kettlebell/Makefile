SHELL := /bin/zsh

ROOT_DIR := $(abspath $(dir $(lastword $(MAKEFILE_LIST))))

.PHONY: help install dev test lint format typecheck build preview clean

help:
	@echo "Available targets:"
	@echo "  make install    Install frontend dependencies"
	@echo "  make dev        Start the Vite development server"
	@echo "  make test       Run Vitest once"
	@echo "  make lint       Run Biome checks"
	@echo "  make format     Format the codebase with Biome"
	@echo "  make typecheck  Run TypeScript checks"
	@echo "  make build      Build the production bundle"
	@echo "  make preview    Serve the production bundle locally"
	@echo "  make clean      Remove dist and transient generated files"

install:
	@cd "$(ROOT_DIR)" && npm install

dev:
	@cd "$(ROOT_DIR)" && npm run dev

test:
	@cd "$(ROOT_DIR)" && npm test

lint:
	@cd "$(ROOT_DIR)" && npm run lint

format:
	@cd "$(ROOT_DIR)" && npm run format

typecheck:
	@cd "$(ROOT_DIR)" && npm run typecheck

build:
	@cd "$(ROOT_DIR)" && npm run build

preview:
	@cd "$(ROOT_DIR)" && npm run preview

clean:
	@rm -rf "$(ROOT_DIR)/dist"
	@find "$(ROOT_DIR)" -maxdepth 1 \( -name "vite.config.js" -o -name "vite.config.d.ts" \) -delete
	@echo "Removed build output and transient generated files"
