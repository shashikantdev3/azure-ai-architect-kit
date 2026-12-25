"""Task 16.2: two checks between your service and a low-code agent, and one extra.

A tool looks like this, exactly as an MCP server lists it:

    {"name": "find_parts",
     "description": "Find spare parts by number or name.",
     "inputSchema": {"type": "object",
                     "properties": {"query": {"type": "string", "description": "Part name"}},
                     "required": ["query"]}}
"""

import json  # noqa: F401


def all_inputs(schema: dict, prefix: str = "") -> list[tuple[str, dict]]:
    """Given. Every input with its name, also the ones inside other inputs ("outer.inner")."""
    found = []
    for name, part in (schema.get("properties") or {}).items():
        found.append((prefix + name, part))
        found += all_inputs(part, f"{prefix}{name}.")
    return found


def tool_problems(tool: dict) -> list[str]:
    """What would go wrong with this tool in Copilot Studio? Return an empty list if nothing.

    TODO: go through all_inputs(tool["inputSchema"]) and add "<input>: <problem>":
      "no description"   the input has no "description"
      "reference"        the input has a "$ref"               (the whole tool disappears)
      "several types"    its "type" is a list                 (the schema is cut off)
      "number limit"     "exclusiveMinimum" is a number, not True or False  (format error)
      "fixed values"     it has an "enum", and a value is missing in the description
                         (the agent sees only "text", so the values must be in the words;
                         use str(value), because a value can be a number)
    An input can have more than one problem.
    Example: {"type": "string"} for the input x gives ["x: no description"].
    """
    raise NotImplementedError("Task 16.2")


def contract_breaks(old: list[dict], new: list[dict]) -> list[str]:
    """Which changes break an agent that somebody else built on the old list?

    TODO: compare the tools by name and add
      "<tool>: gone"                    the tool is no longer there (a rename looks the same)
      "<tool>.<input>: gone"            an input is no longer there
      "<tool>.<input>: another type"    its "type" changed
      "<tool>.<input>: required now"    it was optional, or it is new and required
    New tools and new optional inputs break nothing. Inputs inside other inputs do not count here.
    """
    raise NotImplementedError("Task 16.2")


# ---- You can stop here. The rest is extra. ----


def page(rows: list[dict], start: int, max_bytes: int) -> dict:
    """Return only as many rows as fit, and say where to continue.

    TODO: return {"rows": [...], "total": len(rows), "next": index or None}
      - Begin with rows[start]. Add rows while the JSON text of the list stays within max_bytes:
        len(json.dumps(chosen, ensure_ascii=False).encode())
        Count bytes, not letters: "ü" needs two.
      - "next" is the index of the first row that did not fit, or None if there is no more.
      - If not even the first row fits, raise ValueError. An empty page with a "next" would
        send the agent round in circles.
    """
    raise NotImplementedError("Task 16.2")
