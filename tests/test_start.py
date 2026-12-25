"""The first command a newcomer runs must explain itself when something is wrong."""

import socket
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import start


@pytest.fixture
def folder(tmp_path, monkeypatch):
    monkeypatch.setattr(start, "VENV", tmp_path / ".venv")
    monkeypatch.setattr(start, "MARK", tmp_path / ".venv/kit-packages.sha256")
    monkeypatch.setattr(start, "LOCK", tmp_path / "lock.txt")
    start.LOCK.write_text("httpx==1")
    return tmp_path


def test_another_python_version_is_named_with_the_way_out():
    assert start.wrong_python((3, 12)) is None
    message = start.wrong_python((3, 14))
    assert "Python 3.14" in message
    assert "scripts/start.py" in message


def test_a_busy_port_is_noticed():
    with socket.socket() as other:
        other.bind(("127.0.0.1", 0))
        other.listen()
        port = other.getsockname()[1]
        assert start.port_in_use(port)
    assert not start.port_in_use(port)


def test_packages_are_installed_once_with_hashes(folder, monkeypatch):
    commands = []

    def run(command, check):
        commands.append(command)
        if "venv" in command:
            start.venv_python().parent.mkdir(parents=True)
            start.venv_python().touch()
        return subprocess.CompletedProcess(command, 0)

    monkeypatch.setattr(start.subprocess, "run", run)
    assert start.install()
    assert "venv" in commands[0]
    assert {"--require-hashes", "--only-binary"} <= set(commands[1])
    assert start.install()
    assert len(commands) == 2  # the second start installs nothing
    start.LOCK.write_text("httpx==2")
    assert start.install()
    assert len(commands) == 3  # a new lock file: the packages again, not the folder


def test_a_failed_install_is_tried_again_next_time(folder, monkeypatch):
    start.venv_python().parent.mkdir(parents=True)
    start.venv_python().touch()
    monkeypatch.setattr(start.subprocess, "run", lambda c, check: subprocess.CompletedProcess(c, 1))
    assert not start.install()
    assert not start.MARK.exists()


def test_a_script_without_the_environment_says_what_to_do():
    # -S hides the installed packages, as in a terminal where nobody typed "activate".
    script = str(start.ROOT / "scripts" / "run_agent.py")
    done = subprocess.run(  # noqa: S603
        [sys.executable, "-S", script, "Is T-03 running?"], capture_output=True, text=True
    )
    assert done.returncode == 1
    assert "Is the environment switched on?" in done.stderr
    assert "Traceback" not in done.stderr
