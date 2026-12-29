"""Replay the git exercise behind this repository in a throwaway folder.

The walkthrough makes a working repository and a bare repository that stands in
for GitHub, then commits, pushes and clones between them. Nothing goes over the
network and your git settings are not changed.

Needs Python 3.10 or newer and git 2.32 or newer.
"""

from __future__ import annotations

import argparse
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

EXAMPLE_SCRIPT = Path(__file__).resolve().parents[1] / "examples" / "example.py"


class CommandFailed(Exception):
    """A command in the walkthrough exited with an error."""


def isolated_env() -> dict[str, str]:
    """Return an environment in which git sees only the sandbox.

    Inherited GIT_* variables (GIT_DIR, for one) could point git at a real
    repository, so they are dropped. The user and system config files are
    skipped so that hooks, commit signing or aliases do not change the results.
    """
    env = {key: value for key, value in os.environ.items() if not key.upper().startswith("GIT_")}
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    return env


@dataclass
class Sandbox:
    """The folder the walkthrough works in."""

    root: Path

    @property
    def work(self) -> Path:
        """The repository you commit in."""
        return self.root / "work"

    def run(self, *command: str, cwd: Path | None = None) -> None:
        """Print a command, run it and print what it wrote."""
        print(f"$ {shlex.join(command)}")
        program = sys.executable if command[0] == "python" else command[0]
        result = subprocess.run(
            [program, *command[1:]],
            cwd=cwd or self.work,
            env=isolated_env(),
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            encoding="utf-8",
            errors="replace",
        )
        if result.stdout.strip():
            print(result.stdout.rstrip())
        if result.returncode != 0:
            raise CommandFailed(f"{shlex.join(command)} exited with code {result.returncode}")

    def write(self, name: str, text: str) -> None:
        """Write a file in the working repository."""
        (self.work / name).write_text(text, encoding="utf-8", newline="\n")
        print(f"(wrote {name})")


def create_repositories(box: Sandbox) -> None:
    box.run("git", "init", "--bare", "--initial-branch=main", "remote.git", cwd=box.root)
    box.run("git", "init", "--initial-branch=main", "work", cwd=box.root)
    box.run("git", "config", "user.name", "Practice User")
    box.run("git", "config", "user.email", "practice@example.com")
    box.run("git", "remote", "add", "origin", "../remote.git")


def make_first_commit(box: Sandbox) -> None:
    box.write("README.md", "# coursera\n")
    box.run("git", "status", "--short")
    box.run("git", "add", "README.md")
    box.run("git", "commit", "-m", "Initial commit")


def edit_readme(box: Sandbox) -> None:
    box.write("README.md", "# coursera\nI am editing the README file.\n")
    box.run("git", "diff")
    box.run("git", "commit", "--all", "-m", "Edit the README")


def add_script(box: Sandbox) -> None:
    shutil.copyfile(EXAMPLE_SCRIPT, box.work / "example.py")
    print("(copied examples/example.py)")
    box.run("python", "example.py")
    box.run("git", "status", "--short")
    box.run("git", "add", "example.py")
    box.run("git", "commit", "-m", "Add example.py")


def push(box: Sandbox) -> None:
    box.run("git", "push", "--set-upstream", "origin", "main")


def clone_and_check(box: Sandbox) -> None:
    box.run("git", "clone", "remote.git", "clone", cwd=box.root)
    box.run("git", "log", "--oneline", cwd=box.root / "clone")


@dataclass(frozen=True)
class Step:
    """One stage of the walkthrough."""

    title: str
    explanation: str
    action: Callable[[Sandbox], None]


STEPS = (
    Step(
        "Create the repositories",
        "remote.git has no working files and plays the part of GitHub. You work in 'work'.",
        create_repositories,
    ),
    Step(
        "Make the first commit",
        "A new file is untracked (??) until 'git add' stages it for the commit.",
        make_first_commit,
    ),
    Step(
        "Edit a tracked file",
        "'git diff' shows the change. '--all' stages edits to files git already tracks.",
        edit_readme,
    ),
    Step(
        "Add a script",
        "New files are not picked up by '--all', so this one needs 'git add'.",
        add_script,
    ),
    Step(
        "Push",
        "Send your commits to the remote and remember it as the upstream of main.",
        push,
    ),
    Step(
        "Clone and check",
        "A fresh clone shows what someone else would get from the remote.",
        clone_and_check,
    ),
)


def walk(box: Sandbox, pause: bool) -> None:
    """Run every step, waiting for Enter before each one if pause is set."""
    for number, step in enumerate(STEPS, start=1):
        print(f"\nStep {number} of {len(STEPS)}: {step.title}\n{step.explanation}\n")
        if pause and input("Press Enter to run it, or q to quit: ").strip().lower() == "q":
            print("Stopped.")
            return
        step.action(box)


def main(argv: list[str] | None = None) -> int:
    """Parse arguments, run the walkthrough and return an exit code."""
    parser = argparse.ArgumentParser(description="Practise git add, commit and push in a sandbox.")
    parser.add_argument("--no-pause", action="store_true", help="run every step without waiting")
    parser.add_argument(
        "--keep",
        metavar="DIR",
        type=Path,
        help="work in DIR (new or empty) and leave it there, instead of a temporary folder",
    )
    args = parser.parse_args(argv)

    if shutil.which("git") is None:
        print("git was not found on your PATH.", file=sys.stderr)
        return 1

    temporary = None
    if args.keep is None:
        temporary = tempfile.TemporaryDirectory(prefix="git-walkthrough-")
        root = Path(temporary.name)
    else:
        root = args.keep.resolve()
        if root.exists() and (not root.is_dir() or any(root.iterdir())):
            parser.error(f"--keep needs a new or empty folder, and {root} is not one")
        root.mkdir(parents=True, exist_ok=True)

    print(f"Working in {root}")
    try:
        walk(Sandbox(root), pause=not args.no_pause)
    except CommandFailed as error:
        print(error, file=sys.stderr)
        return 1
    except EOFError:
        print("\nNo input to read. Use --no-pause to run without prompts.", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nStopped.")
        return 130
    finally:
        if temporary is None:
            print(f"\nFiles are in {root}")
        else:
            temporary.cleanup()
            print("\nThe temporary folder has been removed.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
