"""Task 08.2: the heart of an MCP server, without the web part. Fill in the TODOs.

`tools` maps a name to a dict:

    {"description": "...", "schema": {...}, "run": function, "permission": "read"}
"""


class Denied(Exception):
    """Raise this when the caller may not come in."""


def check_claims(claims: dict, audience: str, issuer: str, now: int) -> set[str]:
    """Check the claims of a token whose signature is already verified. Return its permissions.

    TODO: raise Denied unless
      1. claims["aud"] is `audience` (the token was made for THIS server)
      2. claims["iss"] is `issuer`
      3. claims["exp"] is later than `now`
    A missing claim is also a reason to refuse.
    A user's token has "scp": "read write" (one string). An app's token has "roles": ["read"].
    """
    raise NotImplementedError("Task 08.2")


def handle(tools: dict, permissions: set[str], message: dict) -> dict:
    """Answer one JSON-RPC message. Always return {"jsonrpc": "2.0", "id": ..., ...}.

    TODO:
      "tools/list": "result" is {"resultType": "complete", "tools": [...]}. Each tool has a
          name, a description and an inputSchema. Show only tools that the caller may use.
      "tools/call": with params = message["params"], run
          tools[params["name"]]["run"](**params["arguments"]). "result" is
          {"resultType": "complete", "isError": False, "content": [{"type": "text", "text": ...}]}
          and the text is str() of what the tool returned.
          If the tool raises ValueError: isError is True and the text is the message.
          If the tool is unknown, or the caller may not use it: instead of "result", send
          "error": {"code": -32602, "message": "..."}.
          Use the same words for both, so that nobody can find out which tools exist.
      any other method: "error" with code -32601 and a message.
    """
    raise NotImplementedError("Task 08.2")
