import os
import asyncio
from pathlib import Path
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.widgets import Header, Footer, DirectoryTree, TextArea, Static, Label, Input
from textual.binding import Binding
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

class FileExplorer(Vertical):
    """The file system navigation component."""
    def compose(self) -> ComposeResult:
        yield Label(" [Files]", classes="status-bar")
        yield DirectoryTree("./")

class EditorArea(Vertical):
    """The Markdown editing component."""
    def compose(self) -> ComposeResult:
        yield Label(" [No File Open]", id="file-label", classes="status-bar")
        yield TextArea(language="markdown", id="editor")

    def load_file(self, path: Path):
        editor = self.query_one("#editor", TextArea)
        content = path.read_text(encoding="utf-8")
        editor.load_text(content)
        self.query_one("#file-label", Label).update(f" Editing: {path.name}")
        editor.focus()

    def get_text(self) -> str:
        return self.query_one("#editor", TextArea).text

class MarkdownCLIEditor(App):
    """A professional CLI Markdown editor with file system navigation."""

    CSS = """
    Screen {
        background: $surface;
    }

    #tree-container {
        width: 30;
        height: 100%;
        border-right: solid $accent;
        background: $surface;
        display: none;
    }
    
    #tree-container.show-explorer {
        display: block;
    }

    #editor-container {
        width: 1fr;
        height: 100%;
    }

    TextArea {
        border: none;
        height: 1fr;
    }

    .status-bar {
        background: $accent;
        color: $text;
        padding: 0 1;
    }

    #command-bar {
        dock: bottom;
        border: none;
        background: $panel;
    }
    """

    BINDINGS = [
        Binding("ctrl+s", "save", "Save", show=False),
        Binding("ctrl+q", "quit", "Quit", show=False),
        Binding("ctrl+l", "focus_tree", "List Files", show=True),
    ]

    def __init__(self):
        super().__init__()
        self.current_file: Path | None = None

    def compose(self) -> ComposeResult:
        """Create child widgets for the app."""
        yield Header()
        with Horizontal():
            yield FileExplorer(id="tree-container")
            yield EditorArea(id="editor-container")
        yield Input(placeholder="Type command (explorer, save, status, quit)...", id="command-bar")
        yield Footer()

    def on_directory_tree_file_selected(self, event: DirectoryTree.FileSelected) -> None:
        """Handle file selection from the tree."""
        try:
            self.query_one(EditorArea).load_file(event.path)
            self.current_file = event.path
        except Exception as e:
            self.notify(f"Error opening file: {e}", severity="error")

    async def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle commands from the command bar."""
        cmd = event.value.strip().lower()
        
        if cmd == "explorer":
            self.query_one("#tree-container").toggle_class("show-explorer")
            if self.query_one("#tree-container").has_class("show-explorer"):
                self.query_one(DirectoryTree).focus()
        
        elif cmd == "save":
            self.action_save()
            
        elif cmd == "status":
            await self.action_check_gateway_status()
            
        elif cmd == "quit":
            self.exit()
            
        else:
            self.notify(f"Unknown command: {cmd}", severity="warning")
            
        event.input.value = ""

    def action_save(self) -> None:
        """Save the current text to the file."""
        if self.current_file:
            try:
                content = self.query_one(EditorArea).get_text()
                self.current_file.write_text(content, encoding="utf-8")
                self.notify(f"Saved {self.current_file.name}")
            except Exception as e:
                self.notify(f"Save failed: {e}", severity="error")
        else:
            self.notify("No file selected to save!", severity="warning")

    async def action_check_gateway_status(self) -> None:
        """Ping the MCP gateway server for health status."""
        gateway_dir = Path(__file__).parent.parent / "gateway"
        server_script = gateway_dir / "server.py"

        # Determine the python executable path in the gateway venv
        # Supports Windows (Scripts) and Unix (bin) conventions
        python_exe = "python"  # Fallback to system path
        for venv_name in [".venv", "venv"]:
            candidate = gateway_dir / venv_name / ("Scripts" if os.name == "nt" else "bin") / ("python.exe" if os.name == "nt" else "python")
            if candidate.exists():
                python_exe = str(candidate)
                break
        
        server_params = StdioServerParameters(
            command=python_exe,
            args=[str(server_script)],
        )

        try:
            async with stdio_client(server_params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    result = await session.call_tool("health")
                    self.notify(result.content[0].text)
        except Exception as e:
            self.notify(f"Gateway Connection Failed: {e}", severity="error")

    def action_focus_tree(self) -> None:
        """Focus the file explorer."""
        self.query_one(DirectoryTree).focus()

if __name__ == "__main__":
    app = MarkdownCLIEditor()
    app.run()
