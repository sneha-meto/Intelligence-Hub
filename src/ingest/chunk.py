import json
import re
from pathlib import Path

from src.config import settings

RAW = Path(settings.data_dir)
OUT = Path(settings.processed_dir)
SKIP_FILES = {"release-notes.md"}  # long and noisy; remove from this set to include it

# Newer FastAPI docs pull code in with lines like {* ../../docs_src/x/tutorial001.py hl[1] *}
INCLUDE = re.compile(r"\{\*\s*(\S+\.py)[^}]*\*\}")


def resolve_includes(text: str, md_path: Path) -> str:
    def repl(m: re.Match) -> str:
        p = (md_path.parent / m.group(1)).resolve()
        if p.exists():
            return "```python\n" + p.read_text(encoding="utf-8") + "\n```"
        return m.group(0)

    return INCLUDE.sub(repl, text)


def split_sections(text: str) -> list[tuple[str, str]]:
    """Split markdown by headings, ignoring '#' lines inside code fences."""
    sections, title, buf, in_code = [], "", [], False
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        if not in_code and re.match(r"^#{1,4}\s", line):
            if "\n".join(buf).strip():
                sections.append((title, "\n".join(buf).strip()))
            title, buf = line.lstrip("#").strip(), []
        else:
            buf.append(line)
    if "\n".join(buf).strip():
        sections.append((title, "\n".join(buf).strip()))
    return sections


def to_blocks(text: str) -> list[str]:
    """Paragraph blocks; a fenced code block is never split at a blank line."""
    blocks, buf, in_code = [], [], False
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
        buf.append(line)
        if not in_code and line.strip() == "":
            if "\n".join(buf).strip():
                blocks.append("\n".join(buf).strip())
            buf = []
    if "\n".join(buf).strip():
        blocks.append("\n".join(buf).strip())
    return blocks


def split_big(block: str, max_chars: int) -> list[str]:
    if len(block) <= max_chars:
        return [block]
    parts, cur = [], ""
    for line in block.splitlines(keepends=True):
        if cur and len(cur) + len(line) > max_chars:
            parts.append(cur)
            cur = ""
        cur += line
    if cur:
        parts.append(cur)
    return parts


def pack(text: str, max_chars: int) -> list[str]:
    pieces, cur = [], ""
    for block in to_blocks(text):
        for b in split_big(block, max_chars):
            if cur and len(cur) + len(b) + 2 > max_chars:
                pieces.append(cur)
                cur = b
            else:
                cur = f"{cur}\n\n{b}" if cur else b
    if cur:
        pieces.append(cur)
    return pieces


def doc_url(md_path: Path, docs_root: Path) -> str:
    parts = list(md_path.relative_to(docs_root).with_suffix("").parts)
    if parts and parts[-1] == "index":
        parts = parts[:-1]
    return "https://fastapi.tiangolo.com/" + "/".join(parts) + ("/" if parts else "")


def doc_chunks(version: str, date: str) -> list[dict]:
    root = Path(settings.docs_path)
    chunks = []
    for md in sorted(root.rglob("*.md")):
        if md.name in SKIP_FILES:
            continue
        text = resolve_includes(md.read_text(encoding="utf-8"), md)
        sections = split_sections(text)
        if not sections:
            continue
        page = next((t for t, _ in sections if t), md.stem)
        for title, body in sections:
            heading = f"{page} > {title}" if title and title != page else page
            for piece in pack(body, settings.chunk_max_chars):
                chunks.append({
                    "text": f"{heading}\n\n{piece}",
                    "source_type": "docs",
                    "title": heading,
                    "url": doc_url(md, root),
                    "version": version,
                    "date": date,
                })
    return chunks


def discussion_chunks(version: str) -> list[dict]:
    path = RAW / "discussions_index.jsonl"  # the index set; hold-out cases are not in here
    if not path.exists():
        return []
    chunks = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        row = json.loads(line)
        full = (
            f"Question: {row['title']}\n{row['body']}\n\n"
            f"Accepted answer:\n{row['answer']['body']}"
        )
        for i, piece in enumerate(pack(full, settings.chunk_max_chars)):
            text = piece if i == 0 else f"Discussion: {row['title']}\n\n{piece}"
            chunks.append({
                "text": text,
                "source_type": "discussion",
                "title": row["title"],
                "url": row["url"],
                "version": version,
                "date": row["createdAt"],
            })
    return chunks


def main() -> None:
    info = json.loads((RAW / "version_info.json").read_text(encoding="utf-8"))
    version, date = info["version"], info["tag_date"]

    docs = doc_chunks(version, date)
    disc = discussion_chunks(version)
    all_chunks = docs + disc 

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "chunks.jsonl").write_text(
        "\n".join(json.dumps(c) for c in all_chunks), encoding="utf-8"
    )
    print(f"docs={len(docs)} discussions={len(disc)} total={len(all_chunks)}")


if __name__ == "__main__":
    main()