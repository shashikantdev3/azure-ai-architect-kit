"""src/Dockerfile.api (prepared for the API_STACK switch, not wired into azure.yaml yet) must
build what the two real Dockerfiles build."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTINUATION = chr(92)  # a backslash at the end of a Dockerfile line


def instructions(path: Path) -> list[str]:
    """Dockerfile instructions without comments, blank lines or line continuations."""
    lines, current = [], ""
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        current = f"{current} {line.removesuffix(CONTINUATION).strip()}".strip()
        if not line.endswith(CONTINUATION):
            lines.append(" ".join(current.split()))
            current = ""
    return lines


def stages(path: Path) -> dict[str, list[str]]:
    """Split a multi-stage Dockerfile into {stage name: instructions after its FROM}."""
    found: dict[str, list[str]] = {}
    name = ""
    for line in instructions(path):
        if line.startswith("FROM "):
            parts = line.split()
            name = parts[3] if len(parts) > 3 else parts[1]
            found[name] = [" ".join(parts[:2])]
        elif name:
            found[name].append(line)
    return found


def test_python_stage_matches_the_python_dockerfile():
    assert stages(ROOT / "src" / "Dockerfile.api")["python"] == instructions(
        ROOT / "src" / "api" / "Dockerfile"
    )


def test_dotnet_stages_match_the_dotnet_dockerfile():
    selector = stages(ROOT / "src" / "Dockerfile.api")
    dotnet = stages(ROOT / "src" / "dotnet" / "Dockerfile")
    assert selector["dotnet-build"] == dotnet["build"]
    # The selector names the build stage dotnet-build, so its COPY --from says so too.
    runtime = [line.replace("--from=dotnet-build", "--from=build") for line in selector["dotnet"]]
    assert runtime == dotnet["mcr.microsoft.com/dotnet/aspnet:10.0"]


def test_selector_defaults_to_python_and_ends_with_the_switch():
    lines = instructions(ROOT / "src" / "Dockerfile.api")
    assert lines[0] == "ARG API_STACK=python"
    assert lines[-1] == "FROM ${API_STACK}"
