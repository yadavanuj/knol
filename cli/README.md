# Markdown CLI Editor

A simple terminal-based rich text editor for interacting with local Markdown files. Built with Python and the Textual framework.

## Features

- **File Explorer**: Browse your local directory structure.
- **Markdown Support**: Syntax highlighting for Markdown files.
- **Command-Driven UI**: Interact with the editor via a dedicated command bar.
- **Local File I/O**: Open, edit, and save changes directly to your filesystem.

## Installation

1. Create a virtual environment and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate  # Or .venv\Scripts\activate on Windows
pip install textual mcp
```

## Usage

Run the application from your terminal:

```bash
python main.py
```

### Commands

Type these into the command bar at the bottom and press `Enter`:

| Command | Action |
| :--- | :--- |
| `explorer` | Toggle the file explorer side panel |
| `save` | Save changes to the currently open file |
| `quit` | Exit the application |

### Key Bindings

- **Ctrl+L**: Focus the file explorer panel.
- **Ctrl+S**: Save current file.
- **Ctrl+Q**: Quit the application.