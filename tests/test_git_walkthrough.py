"""Tests for tools/git_walkthrough.py. They run real git commands in temporary folders."""

import subprocess
import tempfile
from pathlib import Path

import pytest

import git_walkthrough

SUBJECTS = ["Add example.py", "Edit the README", "Initial commit"]


def log_subjects(repository: Path) -> list[str]:
    result = subprocess.run(
        ["git", "log", "--format=%s", "main"],
        cwd=repository,
        env=git_walkthrough.isolated_env(),
        capture_output=True,
        text=True,
        check=True,
    )
    return result.stdout.splitlines()


def test_full_run_pushes_three_commits_to_the_remote(tmp_path: Path) -> None:
    sandbox = tmp_path / "sandbox"

    assert git_walkthrough.main(["--no-pause", "--keep", str(sandbox)]) == 0

    assert log_subjects(sandbox / "remote.git") == SUBJECTS
    assert log_subjects(sandbox / "clone") == SUBJECTS
    cloned = (sandbox / "clone" / "example.py").read_bytes()
    assert cloned == git_walkthrough.EXAMPLE_SCRIPT.read_bytes()


def test_temporary_folder_is_removed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(tempfile, "tempdir", str(tmp_path))

    assert git_walkthrough.main(["--no-pause"]) == 0

    assert list(tmp_path.iterdir()) == []


def test_keep_refuses_a_folder_with_files_in_it(tmp_path: Path) -> None:
    existing = tmp_path / "notes.txt"
    existing.write_text("mine", encoding="utf-8")

    with pytest.raises(SystemExit) as stopped:
        git_walkthrough.main(["--no-pause", "--keep", str(tmp_path)])

    assert stopped.value.code == 2
    assert list(tmp_path.iterdir()) == [existing]


def test_q_quits_before_running_anything(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr("builtins.input", lambda prompt: "q")

    assert git_walkthrough.main(["--keep", str(tmp_path / "sandbox")]) == 0

    assert list((tmp_path / "sandbox").iterdir()) == []


def test_inherited_git_dir_is_ignored(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    elsewhere = tmp_path / "elsewhere"
    monkeypatch.setenv("GIT_DIR", str(elsewhere))

    assert git_walkthrough.main(["--no-pause", "--keep", str(tmp_path / "sandbox")]) == 0

    assert not elsewhere.exists()


def test_missing_input_is_reported(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def no_input(prompt: str) -> str:
        raise EOFError

    monkeypatch.setattr("builtins.input", no_input)

    assert git_walkthrough.main(["--keep", str(tmp_path / "sandbox")]) == 1
