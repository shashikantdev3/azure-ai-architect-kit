"""The pin check must catch what it promises to catch."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import check_pins

GOOD_ACTION = "actions/checkout@" + "a" * 40


def write(root: Path, name: str, text: str) -> None:
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def test_tags_missing_permissions_and_unsafe_commands_are_reported(tmp_path, monkeypatch):
    monkeypatch.setattr(check_pins, "ROOT", tmp_path)
    write(tmp_path, ".github/workflows/a.yml", "steps:\n  - uses: actions/checkout@v4\n")
    write(
        tmp_path,
        ".github/workflows/b.yml",
        f"permissions: {{}}\nsteps:\n  - uses: {GOOD_ACTION} # v7\n  - run: pip install ruff\n",
    )
    assert len(check_pins.check_workflows()) == 2  # a.yml: the tag, and no permissions
    assert check_pins.check_commands() == [
        ".github/workflows/b.yml:4: pip install without --require-hashes"
    ]


def test_images_need_a_digest_but_build_stages_do_not(tmp_path, monkeypatch):
    monkeypatch.setattr(check_pins, "ROOT", tmp_path)
    digest = "sha256:" + "b" * 64
    write(tmp_path, "Dockerfile", f"FROM python:3.12@{digest} AS base\nFROM base\nFROM alpine:3\n")
    assert check_pins.check_images() == ["Dockerfile: alpine:3 has no digest"]


def test_locks_need_hashes_every_package_and_the_same_versions(tmp_path, monkeypatch):
    monkeypatch.setattr(check_pins, "ROOT", tmp_path)
    monkeypatch.setattr(check_pins, "LOCKS", ("one", "two"))
    write(tmp_path, "one.in", "httpx>=0.29\nruff\n")
    write(tmp_path, "one.txt", "# lock\nhttpx==0.29.0 \\\n    --hash=sha256:aa\n")
    write(tmp_path, "two.in", "httpx\n")
    write(tmp_path, "two.txt", "# lock\nhttpx==0.30.0\n")
    assert check_pins.check_python_locks() == [
        "one.txt: ruff is missing, lock the file again",
        "two.txt: httpx==0.30.0 has no hash",
        "two.txt: httpx 0.30.0, another lock has 0.29.0",
    ]


def test_a_lock_must_fit_its_in_file(tmp_path, monkeypatch):
    monkeypatch.setattr(check_pins, "ROOT", tmp_path)
    monkeypatch.setattr(check_pins, "LOCKS", ("one",))
    write(tmp_path, "one.in", "# ranges\n-r other.in\nuvicorn[standard]>=0.58.0,<1\nruff>=0.17\n")
    lock = "# lock\nruff==0.17.6 \\\n    --hash=sha256:aa\nuvicorn=={} \\\n    --hash=sha256:bb\n"
    write(tmp_path, "one.txt", lock.format("0.55.0"))
    (error,) = check_pins.check_python_locks()
    assert error.startswith("one.txt: uvicorn 0.55.0 does not fit")
    write(tmp_path, "one.txt", lock.format("0.58.0"))
    assert check_pins.check_python_locks() == []
