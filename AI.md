# AI Disclosure

This project was created with the assistance of **Claude** — an AI assistant made by [Anthropic](https://www.anthropic.com).

## What Claude helped with

The entire project was designed and implemented in collaboration with Claude:

- Architecture: Jinja2 → YAML → Pydantic → lxml pipeline that is driven by the OPNsense model definitions
- All Python source files, tests and maintenance scripts
- Checking the output against the OPNsense 26.7.11 sources
- Docker support and CI
- Documentation and examples in `docs/`, `README.md`

## About Claude

Claude is a large language model trained by Anthropic to be helpful, harmless, and honest.
It can reason about code, architecture, and trade-offs — and holds a conversation while doing it.

Models used: **Claude Opus 4** and **Claude Sonnet 4.6** for the 1.x versions, **Claude Opus 5.6** for the 2.0 rewrite.

More at: [anthropic.com/claude](https://www.anthropic.com/claude)
