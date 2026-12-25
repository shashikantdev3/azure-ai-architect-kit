"""The link check must find a missing page, picture or heading without the network."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_links

OWN = "https://github.com/shashikantdev3/azure-ai-architect-kit/blob/main/"


@pytest.mark.parametrize(
    ("target", "expected"),
    [
        ("other.md", None),
        ("other.md#c011-a-first-title", None),
        ("other.md#same-1", None),
        ("#top", None),
        (OWN + "docs/other.md#same", None),
        ("https://example.com/missing", None),
        ("missing.md", "file not found"),
        ("missing.png", "file not found"),
        ("other.md#wrong", "heading not found"),
        ("other.md#not-a-heading", "heading not found"),
        (OWN + "docs/missing.md", "file not found"),
        (OWN + "docs/other.md#wrong", "heading not found"),
    ],
)
def test_links_inside_the_repo(tmp_path, monkeypatch, target, expected):
    monkeypatch.setattr(check_links, "ROOT", tmp_path)
    docs = tmp_path / "docs"
    docs.mkdir()
    page = docs / "page.md"
    page.write_text("# Top\n", encoding="utf-8")
    (docs / "other.md").write_text(
        "## C01.1 A `first` title\n\n## Same\n\n## Same\n\n```bash\n# Not a heading\n```\n",
        encoding="utf-8",
    )
    assert check_links.problem(page, target) == expected
