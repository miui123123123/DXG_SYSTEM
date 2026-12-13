"""
Auto Docs - Generate documentation automatically
"""
import inspect
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class AutoDocs:
    """Auto-generate documentation"""

    def __init__(self, dxg_instance=None):
        self.dxg = dxg_instance

    def generate_command_docs(self):
        """Document all cmd_* methods"""
        if not self.dxg:
            return {}

        commands = {}
        for name in dir(self.dxg):
            if name.startswith("cmd_"):
                cmd_name = name[4:]
                method = getattr(self.dxg, name)
                doc = inspect.getdoc(method) or "No description"
                commands[cmd_name] = {
                    "name": name,
                    "doc": doc,
                    "signature": str(inspect.signature(method)),
                }
        return commands

    def generate_markdown(self, output_file=None):
        """Generate Markdown docs"""
        commands = self.generate_command_docs()

        lines = [
            "# GameReaper DXG — Command Reference",
            "",
            f"Total commands: **{len(commands)}**",
            "",
            "---",
            "",
        ]

        for name in sorted(commands.keys()):
            info = commands[name]
            lines.append(f"## `{name}`")
            lines.append("")
            lines.append(info["doc"])
            lines.append("")

        output_file = output_file or DXG_ROOT / "reports" / "COMMANDS.md"
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)
        Path(output_file).write_text("\n".join(lines), encoding="utf-8")
        return output_file

    def generate_html(self, output_file=None):
        """Generate HTML docs"""
        commands = self.generate_command_docs()

        html = [
            "<!DOCTYPE html>",
            "<html><head><title>DXG Docs</title>",
            "<style>",
            "body { font-family: Arial; max-width: 900px; margin: 20px auto; background: #1e1e1e; color: #d4d4d4; }",
            "h1 { color: #4ec9b0; }",
            "h2 { color: #569cd6; border-bottom: 1px solid #3e3e42; }",
            "code { background: #2d2d30; padding: 2px 5px; border-radius: 3px; }",
            "</style></head><body>",
            "<h1>GameReaper DXG - Commands</h1>",
            f"<p>Total: <b>{len(commands)}</b></p>",
        ]

        for name in sorted(commands.keys()):
            info = commands[name]
            html.append(f"<h2><code>{name}</code></h2>")
            html.append(f"<p>{info['doc']}</p>")

        html.append("</body></html>")

        output_file = output_file or DXG_ROOT / "reports" / "COMMANDS.html"
        Path(output_file).parent.mkdir(parents=True, exist_ok=True)
        Path(output_file).write_text("\n".join(html), encoding="utf-8")
        return output_file
