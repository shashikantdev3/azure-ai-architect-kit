"""Reference answer for Task 16.2."""

import json


def all_inputs(schema: dict, prefix: str = "") -> list[tuple[str, dict]]:
    """Every input with its name, also the ones inside other inputs ("outer.inner")."""
    found = []
    for name, part in (schema.get("properties") or {}).items():
        found.append((prefix + name, part))
        found += all_inputs(part, f"{prefix}{name}.")
    return found


def tool_problems(tool: dict) -> list[str]:
    found = []
    for name, part in all_inputs(tool.get("inputSchema") or {}):
        words = part.get("description") or ""
        if not words:
            found.append(f"{name}: no description")
        if "$ref" in part:
            found.append(f"{name}: reference")
        if isinstance(part.get("type"), list):
            found.append(f"{name}: several types")
        # In Python, True is also a number. So ask for bool first.
        limit = part.get("exclusiveMinimum")
        if limit is not None and not isinstance(limit, bool):
            found.append(f"{name}: number limit")
        if any(str(value) not in words for value in part.get("enum", [])):
            found.append(f"{name}: fixed values")
    return found


def contract_breaks(old: list[dict], new: list[dict]) -> list[str]:
    found = []
    after = {tool["name"]: tool["inputSchema"] for tool in new}
    for tool in old:
        name, before = tool["name"], tool["inputSchema"]
        if name not in after:
            found.append(f"{name}: gone")
            continue
        now = after[name].get("properties", {})
        for field, part in before.get("properties", {}).items():
            if field not in now:
                found.append(f"{name}.{field}: gone")
            elif now[field].get("type") != part.get("type"):
                found.append(f"{name}.{field}: another type")
        for field in after[name].get("required", []):
            if field not in before.get("required", []):
                found.append(f"{name}.{field}: required now")
    return found


def page(rows: list[dict], start: int, max_bytes: int) -> dict:
    chosen: list[dict] = []
    for row in rows[start:]:
        if len(json.dumps([*chosen, row], ensure_ascii=False).encode()) > max_bytes:
            break
        chosen.append(row)
    end = start + len(chosen)
    more = end < len(rows)
    if more and not chosen:
        raise ValueError(f"Row {start} alone is larger than {max_bytes} bytes.")
    return {"rows": chosen, "total": len(rows), "next": end if more else None}
