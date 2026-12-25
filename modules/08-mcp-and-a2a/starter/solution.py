"""Reference solution for Task 08.2. Try the starter first."""


class Denied(Exception):
    """This caller may not come in."""


def check_claims(claims: dict, audience: str, issuer: str, now: int) -> set[str]:
    """Read a token like an entry ticket. Return what the caller may do.

    aud = for which app it was issued, iss = who issued it, exp = until when it is valid.
    """
    # A real ticket for another event is still the wrong ticket.
    if claims.get("aud") != audience:
        raise Denied("This token is for another app.")
    if claims.get("iss") != issuer:
        raise Denied("This token comes from another issuer.")
    if claims.get("exp", 0) <= now:
        raise Denied("This token has expired.")
    # A person has permissions in "scp" (one text with spaces), a program has them in "roles".
    return set(claims.get("scp", "").split()) | set(claims.get("roles", []))


def handle(tools: dict, permissions: set[str], message: dict) -> dict:
    """Answer one message. A client can ask "which tools do you have?" or "run this one"."""
    reply = {"jsonrpc": "2.0", "id": message["id"]}
    # From here on, a tool that the caller may not use does not exist for them.
    allowed = {n: tool for n, tool in tools.items() if tool["permission"] in permissions}
    if message["method"] == "tools/list":
        listed = [
            {"name": n, "description": t["description"], "inputSchema": t["schema"]}
            for n, t in allowed.items()
        ]
        return reply | {"result": {"resultType": "complete", "tools": listed}}
    if message["method"] == "tools/call":
        params = message["params"]
        if params["name"] not in allowed:
            return reply | {"error": {"code": -32602, "message": f"Unknown tool: {params['name']}"}}
        # A tool that fails is a normal answer with isError. The model reads it and can react.
        try:
            text, failed = str(allowed[params["name"]]["run"](**params["arguments"])), False
        except ValueError as err:
            text, failed = str(err), True
        content = [{"type": "text", "text": text}]
        return reply | {"result": {"resultType": "complete", "isError": failed, "content": content}}
    return reply | {"error": {"code": -32601, "message": "Method not found"}}
