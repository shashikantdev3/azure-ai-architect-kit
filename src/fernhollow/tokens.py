"""Check an Entra ID access token before you trust the caller.

A valid signature is not enough. The token must also be made *for this app* (audience), by
*your* tenant (issuer), be still valid (expiry), and carry the permission you need (scope).
Skipping the audience check lets a token for another app work here.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

import jwt

ISSUER = "https://login.microsoftonline.com/{tenant}/v2.0"
KEYS = "https://login.microsoftonline.com/{tenant}/discovery/v2.0/keys"


class TokenError(ValueError):
    """The token is missing or not valid here (HTTP 401)."""


class ScopeError(PermissionError):
    """The token is valid, but it does not carry the permission (HTTP 403)."""


@dataclass(frozen=True)
class Caller:
    id: str
    permissions: frozenset[str]


class EntraTokenChecker:
    def __init__(
        self,
        tenant: str,
        audience: str,
        permission: str,
        key_for: Callable[[str], object] | None = None,
    ) -> None:
        self.issuer = ISSUER.format(tenant=tenant)
        self.audience = audience
        self.permission = permission
        if key_for is None:
            client = jwt.PyJWKClient(KEYS.format(tenant=tenant), timeout=5)

            def key_for(token: str) -> object:
                return client.get_signing_key_from_jwt(token).key

        self._key_for = key_for

    def check(self, authorization: str | None) -> Caller:
        scheme, _, token = (authorization or "").partition(" ")
        if scheme.lower() != "bearer" or not token:
            raise TokenError("Send an access token in the Authorization header.")
        try:
            claims = jwt.decode(
                token,
                self._key_for(token),
                algorithms=["RS256"],  # never read the algorithm from the token
                audience=self.audience,
                issuer=self.issuer,
                leeway=60,
                options={"require": ["exp", "iss", "aud"]},
            )
        except jwt.PyJWTError as err:
            raise TokenError(f"The token is not valid here ({type(err).__name__}).") from err
        # A user's token lists permissions in "scp", an app's token lists them in "roles".
        permissions = frozenset((claims.get("scp") or "").split()) | frozenset(
            claims.get("roles") or []
        )
        if self.permission not in permissions:
            raise ScopeError(f"This needs the permission '{self.permission}'.")
        return Caller(claims.get("oid") or claims.get("azp") or "unknown", permissions)
