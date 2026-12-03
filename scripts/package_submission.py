"""Create a local review archive from an explicit allowlist; never include runtime secrets."""

from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "artifacts/ai-news-desk-take-home.zip"
DIRECTORIES = [
    ".github",
    "desk",
    "tests",
    "scripts",
    "docs",
    "fixtures",
    "evidence",
    "ai-news-desk/bundle",
    "ai-news-desk/tmp/evaluations",
    "ai-news-desk/tmp/regressions",
]
FILES = [
    "README.md",
    "Makefile",
    "pyproject.toml",
    "requirements-dev.txt",
    ".gitignore",
    ".gitattributes",
    "ai-news-desk/.apollorc",
]
paths = [ROOT / name for name in FILES]
for name in DIRECTORIES:
    paths.extend(path for path in (ROOT / name).rglob("*") if path.is_file())
paths = sorted(
    set(
        path
        for path in paths
        if "__pycache__" not in path.parts and path.name != "secrets.yaml"
    )
)
OUTPUT.parent.mkdir(exist_ok=True)
with ZipFile(OUTPUT, "w", ZIP_DEFLATED) as archive:
    for path in paths:
        archive.write(path, path.relative_to(ROOT))
with ZipFile(OUTPUT) as archive:
    assert archive.testzip() is None
print(f"{OUTPUT}: {len(paths)} files, {OUTPUT.stat().st_size:,} bytes")
