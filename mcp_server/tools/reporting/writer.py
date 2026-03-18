from datetime import datetime
from pathlib import Path
import re


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9._-]+", "-", value.strip())
    slug = slug.strip("-._")
    return slug or "report"


def write_markdown_report(filename: str, content: str, directory: str = "/home/will/report") -> dict:
    target_dir = Path(directory).expanduser()
    target_dir.mkdir(parents=True, exist_ok=True)

    safe_name = slugify(filename)
    if not safe_name.endswith(".md"):
        safe_name = f"{safe_name}.md"

    target_path = target_dir / safe_name
    target_path.write_text(content, encoding="utf-8")

    return {
        "status": "ok",
        "path": str(target_path),
        "bytes": target_path.stat().st_size,
        "timestamp": datetime.utcnow().isoformat(timespec="seconds") + "Z",
    }
