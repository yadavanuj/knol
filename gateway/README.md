# Gateway MCP Server

This directory contains the MCP (Model Context Protocol) server logic. It runs in an isolated environment to manage its own dependencies.

## Setup

It is recommended to use a separate virtual environment for the gateway:

```bash
python -m venv .venv
source .venv/bin/activate  # Or .venv\Scripts\activate on Windows
pip install mcp
```

## Development

The server is launched automatically by the CLI application via the `status` command. To test it independently, you can run:

`python server.py`