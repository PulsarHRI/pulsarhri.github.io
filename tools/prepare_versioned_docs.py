#!/usr/bin/env python3
"""Build preserved (2.0.4, 3.0.0) and current (3.1.0) documentation versions with mike."""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMIT_2_0_4 = "6e279824fc747ef88628bdf4ee74a322b0db61ed"
COMMIT_3_0_0 = "cd3160654103e2da49b0c7e26f0b8caa27590d08"
CURRENT_VERSION = "3.1.0"


def run(*command: str, cwd: Path = ROOT) -> None:
    subprocess.run(command, cwd=cwd, check=True)


def run_mike(*args: str, cwd: Path = ROOT) -> None:
    run(
        sys.executable,
        "-c",
        "import sys; from mike.driver import main; sys.argv = ['mike', *sys.argv[1:]]; sys.exit(main())",
        *args,
        cwd=cwd,
    )


def patch_2_0_4(worktree: Path) -> None:
    config = worktree / "mkdocs.yml"
    text = config.read_text(encoding="utf-8")
    marker = "\nnav:\n"
    if marker not in text:
        raise RuntimeError("Could not add the version selector to 2.0.4 mkdocs.yml")
    config.write_text(
        text.replace(marker, "\n  version:\n    provider: mike\n\nnav:\n", 1),
        encoding="utf-8",
    )

    examples_doc = worktree / "docs" / "control" / "python_api" / "examples.md"
    if examples_doc.is_file():
        examples_text = examples_doc.read_text(encoding="utf-8")
        examples_text = examples_text.replace(
            "https://github.com/PulsarHRI/pcp_api_python_examples#readme",
            "https://github.com/PulsarHRI/pulsar-sdk-examples/tree/main/legacy#readme",
        ).replace(
            "https://github.com/PulsarHRI/pcp_api_python_examples",
            "https://github.com/PulsarHRI/pulsar-sdk-examples/tree/main/legacy",
        )
        examples_doc.write_text(examples_text, encoding="utf-8")


def patch_3_0_0(worktree: Path) -> None:
    examples_doc = worktree / "docs" / "sdk" / "examples.md"
    if examples_doc.is_file():
        examples_text = examples_doc.read_text(encoding="utf-8")
        examples_text = examples_text.replace(
            "[github.com/PulsarHRI/pulsar-sdk-examples](https://github.com/PulsarHRI/pulsar-sdk-examples)",
            "[github.com/PulsarHRI/pulsar-sdk-examples (python-sdk)](https://github.com/PulsarHRI/pulsar-sdk-examples/tree/main/python-sdk)",
        )
        examples_doc.write_text(examples_text, encoding="utf-8")


def deploy_preserved(version: str, commit: str, patcher) -> None:
    with tempfile.TemporaryDirectory(prefix=f"pulsar-docs-{version}-") as temporary:
        worktree = Path(temporary) / version
        run("git", "worktree", "add", "--detach", str(worktree), commit)
        try:
            patcher(worktree)
            run_mike("deploy", version, cwd=worktree)
        finally:
            run("git", "worktree", "remove", "--force", str(worktree))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--push",
        action="store_true",
        help="Push updated gh-pages branch to origin (used by GitHub Actions).",
    )
    args = parser.parse_args()

    deploy_preserved("2.0.4", COMMIT_2_0_4, patch_2_0_4)
    deploy_preserved("3.0.0", COMMIT_3_0_0, patch_3_0_0)

    deploy_args = ["deploy", CURRENT_VERSION]
    default_args = ["set-default", CURRENT_VERSION]
    if args.push:
        deploy_args.insert(1, "--push")
        default_args.insert(1, "--push")

    run_mike(*deploy_args)
    run_mike(*default_args)
    print(
        f"Prepared versions 2.0.4, 3.0.0, and {CURRENT_VERSION} (default). "
        "Run `mike serve` to preview them."
    )


if __name__ == "__main__":
    main()
