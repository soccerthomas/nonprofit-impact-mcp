# Nonprofit Impact MCP

A Python-based Model Context Protocol server
and client for nonprofit impact analysis and
responsible AI integration.

## Features

- Cost-per-beneficiary calculations
- Nonprofit program metrics retrieval
- Input validation
- Custom MCP tools, resources, and prompts
- Python client using stdio transport
- MCP Inspector and Claude Code integration

## Installation

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

## Usage

    python client.py

## Testing

    pip install -r requirements-dev.txt
    python -m pytest

Tests live in `tests/`: `test_tools.py` (unit tests for tools,
resources, and prompt) and `test_mcp_integration.py` (end-to-end
checks through the MCP in-memory client). They cover normal inputs,
edge cases, invalid inputs, unknown programs, and rounding accuracy.

Latest result: **70 passed in 0.71s**

## MCP Inspector

    mcp dev server.py

## Responsible AI

Uses synthetic nonprofit data and emphasizes
accuracy, privacy, transparency, and human
oversight.

## Technology Stack

Python, MCP SDK 2.3.0, JSON-RPC, Claude Code.
