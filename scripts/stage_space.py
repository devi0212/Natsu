"""Assemble the Hugging Face Space folder: Dockerfile + core/ + api/ + content/.

    python scripts/stage_space.py OUT_DIR

Only what the API needs is copied: no tests, caches, virtualenvs or legacy files.
"""
from __future__ import annotations

import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKIP = shutil.ignore_patterns("__pycache__", "*.pyc", ".pytest_cache", "*.egg-info", "tests", "pytest.ini",
                              ".venv", "src_overrides")


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    out = Path(sys.argv[1]).resolve()
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    for f in ("Dockerfile", "README.md"):
        shutil.copy2(ROOT / "deploy" / "space" / f, out / f)
    shutil.copytree(ROOT / "core", out / "core", ignore=SKIP)
    shutil.copytree(ROOT / "api" / "natsu_api", out / "api" / "natsu_api", ignore=SKIP)
    shutil.copytree(ROOT / "content", out / "content",
                    ignore=shutil.ignore_patterns("src", "overrides"))
    files = [p for p in out.rglob("*") if p.is_file()]
    size = sum(p.stat().st_size for p in files)
    print(f"staged {len(files)} files, {size / 1e6:.1f} MB -> {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
