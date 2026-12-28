"""Fail if something the kit downloads is not pinned to exact content.

Checks files only, needs no network:
- GitHub Actions use a full commit hash, and each workflow limits its default permissions
- container images in Dockerfiles, docker-compose.yml and Bicep have a digest
- Python lock files have a hash for every package, fit their .in file and agree with each other
- every .NET project has a packages.lock.json
- workflows and Dockerfiles do not install packages without a lock file

Why and how to update: docs/supply-chain.md
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from packaging.requirements import Requirement

ROOT = Path(__file__).resolve().parents[1]
LOCKS = ("requirements-dev", "src/api/requirements", "scripts/hooks/requirements")
SKIP = {".venv", "node_modules", "site", "bin", "obj", ".git", ".azure"}
UNSAFE = [
    (re.compile(r"\bpip install (?!.*--require-hashes)"), "pip install without --require-hashes"),
    (re.compile(r"\bnpx "), "npx runs a package that no lock file covers"),
    (re.compile(r"(curl|wget)\b.*\|\s*(sudo )?(ba)?sh\b"), "a download goes straight to a shell"),
]


def find(*patterns: str) -> list[Path]:
    found = {path for pattern in patterns for path in ROOT.rglob(pattern)}
    return sorted(p for p in found if not SKIP & set(p.relative_to(ROOT).parts))


def check_workflows() -> list[str]:
    errors = []
    for path in find(".github/workflows/*.yml", ".github/workflows/*.yaml"):
        text = path.read_text(encoding="utf-8")
        for action in re.findall(r"^\s*(?:- )?uses:\s*(\S+)", text, re.M):
            if not action.startswith("./") and not re.search(r"@[0-9a-f]{40}$", action):
                errors.append(f"{path.name}: {action} is not pinned to a commit hash")
        if not re.search(r"^permissions:", text, re.M):
            errors.append(f"{path.name}: no top-level permissions")
    return errors


def check_images() -> list[str]:
    errors = []
    for path in find("Dockerfile*", "docker-compose*.yml", "*.bicep"):
        text = path.read_text(encoding="utf-8")
        stages = {name.lower() for name in re.findall(r"^FROM .* AS (\S+)", text, re.M | re.I)}
        images = re.findall(r"^FROM (\S+)", text, re.M)
        images += re.findall(r"^\s+image: (\S+)", text, re.M)
        images += re.findall(r"'(mcr\.microsoft\.com/[^']+)'", text)
        for image in images:
            if path.suffix == ".bicep" and "mcr.microsoft.com" not in image:
                continue  # a parameter or an expression, not an image name
            if image.lower() in stages or image.startswith("${"):
                continue
            if "@sha256:" not in image:
                errors.append(f"{path.relative_to(ROOT).as_posix()}: {image} has no digest")
    return errors


def locked(path: Path) -> dict[str, str]:
    return dict(re.findall(r"^([a-z0-9_.-]+)==([^\s;\\]+)", path.read_text(encoding="utf-8"), re.M))


def check_python_locks() -> list[str]:
    errors, seen = [], {}
    for name in LOCKS:
        source, lock = ROOT / f"{name}.in", ROOT / f"{name}.txt"
        packages, text = locked(lock), lock.read_text(encoding="utf-8")
        for block in re.split(r"\n(?=[a-z0-9_.-]+==)", text)[1:]:
            if "--hash=sha256:" not in block:
                errors.append(f"{name}.txt: {block.splitlines()[0]} has no hash")
        for line in re.findall(r"^[A-Za-z0-9][^#\n]*", source.read_text(encoding="utf-8"), re.M):
            wanted = Requirement(line.strip())
            version = packages.get(wanted.name.lower())
            if version is None:
                errors.append(f"{name}.txt: {wanted.name} is missing, lock the file again")
            elif not wanted.specifier.contains(version, prereleases=True):
                errors.append(
                    f"{name}.txt: {wanted.name} {version} does not fit {wanted.specifier} "
                    f"in {name}.in, lock the file again"
                )
        for package, version in packages.items():
            if seen.setdefault(package, version) != version:
                errors.append(f"{name}.txt: {package} {version}, another lock has {seen[package]}")
    return errors


def check_dotnet_locks() -> list[str]:
    return [
        f"{path.relative_to(ROOT).as_posix()}: no packages.lock.json"
        for path in find("*.csproj")
        if not path.with_name("packages.lock.json").is_file()
    ]


def check_commands() -> list[str]:
    errors = []
    for path in find(".github/workflows/*.yml", "Dockerfile*", "scripts/**/*.sh"):
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            for rule, reason in UNSAFE:
                if rule.search(line.split(" # ")[0]) and not line.lstrip().startswith("#"):
                    errors.append(f"{path.relative_to(ROOT).as_posix()}:{number}: {reason}")
    return errors


def main() -> int:
    errors = [
        *check_workflows(),
        *check_images(),
        *check_python_locks(),
        *check_dotnet_locks(),
        *check_commands(),
    ]
    for error in errors:
        print(f"ERROR {error}")
    print(f"Pins check: {len(errors)} problems.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
