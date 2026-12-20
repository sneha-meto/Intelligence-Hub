from src.ingest.chunk import pack, split_sections


def test_sections_split_on_headings():
    text = "# Title\nintro\n\n## Part A\nbody a\n\n## Part B\nbody b"
    titles = [t for t, _ in split_sections(text)]
    assert titles == ["Title", "Part A", "Part B"]


def test_hash_inside_code_is_not_a_heading():
    text = "## Setup\n```bash\n# install\npip install x\n```\n"
    sections = split_sections(text)
    assert len(sections) == 1
    assert "# install" in sections[0][1]


def test_code_block_kept_whole():
    code = "```python\nline1\n\nline2\n```"
    pieces = pack(f"intro\n\n{code}", max_chars=500)
    assert any(code in p for p in pieces)