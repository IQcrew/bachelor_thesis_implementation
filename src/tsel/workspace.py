"""Make a new workspace folder from workspace_template."""
import json
import shutil
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[2] / "workspace_template"


def init_workspace(ws: Path, repo: Path) -> None:
    """Copy the template to `ws` and point its workspace.toml at the repository."""
    if (ws / "workspace.toml").exists():
        raise ValueError(f"{ws / 'workspace.toml'} exists already")
    if not repo.is_dir():
        raise ValueError(f"no such folder: {repo}")
    shutil.copytree(TEMPLATE, ws, dirs_exist_ok=True)
    settings = ws / "workspace.toml"
    path = json.dumps(repo.resolve().as_posix(), ensure_ascii=False)
    text = settings.read_text(encoding="utf-8").replace('repo = "CHANGE_ME"', f"repo = {path}", 1)
    settings.write_bytes(text.encode("utf-8"))
