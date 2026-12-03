import jwt

from jwt import PyJWKClient
from jwt.exceptions import InvalidTokenError

from app.core.config import settings


jwks_client = PyJWKClient(
    settings.supabase_jwks_url,
    cache_keys=True,
)


def verify_supabase_token(token: str) -> dict:
    try:
        header = jwt.get_unverified_header(token)
        algorithm = header.get("alg")

        if algorithm in {"ES256", "RS256"}:
            signing_key = jwks_client.get_signing_key_from_jwt(
                token
            ).key

            claims = jwt.decode(
                token,
                signing_key,
                algorithms=[algorithm],
                audience="authenticated",
                issuer=settings.supabase_issuer,
            )

        elif algorithm == "HS256" and settings.SUPABASE_JWT_SECRET:
            claims = jwt.decode(
                token,
                settings.SUPABASE_JWT_SECRET,
                algorithms=["HS256"],
                audience="authenticated",
                issuer=settings.supabase_issuer,
            )

        else:
            raise InvalidTokenError("Unsupported JWT signing algorithm")

        if not claims.get("sub"):
            raise InvalidTokenError("Token has no subject")

        return claims

    except Exception as exc:
        raise InvalidTokenError("Invalid or expired access token") from exc