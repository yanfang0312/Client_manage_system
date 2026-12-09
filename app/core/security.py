"""密码哈希与 JWT 令牌工具。

- 密码：PBKDF2-HMAC-SHA256 + 随机盐，输出 50 位紧凑格式，
  可直接写入 MySQL 的 ``user_password varchar(50)``。
- 令牌：PyJWT，HS256。
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone
from typing import Any

import jwt

from app.core.config import settings

_PBKDF2_ITERATIONS = 260_000
_COMPACT_PREFIX = "p1"
_COMPACT_SALT_BYTES = 12  # Base64 后 16 位
_COMPACT_DIGEST_BYTES = 24  # Base64 后 32 位
_COMPACT_LENGTH = 50


def _b64encode(value: bytes) -> str:
    return base64.urlsafe_b64encode(value).decode("ascii").rstrip("=")


def _b64decode(value: str) -> bytes:
    return base64.urlsafe_b64decode(value + "=" * (-len(value) % 4))


def hash_password(password: str) -> str:
    """生成恰好 50 位的密码哈希，可直接写入 ``varchar(50)``。"""
    salt = secrets.token_bytes(_COMPACT_SALT_BYTES)
    digest = hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        _PBKDF2_ITERATIONS,
        dklen=_COMPACT_DIGEST_BYTES,
    )
    hashed = f"{_COMPACT_PREFIX}{_b64encode(salt)}{_b64encode(digest)}"
    if len(hashed) != _COMPACT_LENGTH:
        raise RuntimeError("密码哈希长度异常")
    return hashed


def verify_password(password: str, stored_password: str) -> bool:
    """校验密码，兼容历史明文与 ``pbkdf2_sha256$...`` 旧格式。"""
    if not isinstance(stored_password, str) or not stored_password:
        return False

    if is_compact_hash(stored_password):
        try:
            salt = _b64decode(stored_password[2:18])
            expected = _b64decode(stored_password[18:50])
            actual = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                salt,
                _PBKDF2_ITERATIONS,
                dklen=_COMPACT_DIGEST_BYTES,
            )
            return hmac.compare_digest(actual, expected)
        except (ValueError, TypeError):
            return False

    if stored_password.startswith("pbkdf2_sha256$"):
        try:
            _, iterations, salt_b64, digest_b64 = stored_password.split("$", 3)
            salt = base64.b64decode(salt_b64)
            expected = base64.b64decode(digest_b64)
            actual = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                salt,
                int(iterations),
            )
            return hmac.compare_digest(actual, expected)
        except (ValueError, TypeError):
            return False

    # 历史明文密码：登录成功后由 auth_service 自动升级
    return hmac.compare_digest(password, stored_password)


def is_compact_hash(value: str) -> bool:
    return (
        isinstance(value, str)
        and len(value) == _COMPACT_LENGTH
        and value.startswith(_COMPACT_PREFIX)
    )


def password_needs_rehash(value: str) -> bool:
    """是否需要在下次登录成功后升级密码存储格式。"""
    return not is_compact_hash(value)


def create_access_token(
    subject: str,
    extra: dict[str, Any] | None = None,
    expires_minutes: int | None = None,
) -> tuple[str, int]:
    """签发访问令牌，返回 ``(token, 有效期秒数)``。"""
    expires_in = (expires_minutes or settings.ACCESS_TOKEN_EXPIRE_MINUTES) * 60
    now = datetime.now(timezone.utc)
    payload: dict[str, Any] = {
        "sub": subject,
        "iat": now,
        "exp": now + timedelta(seconds=expires_in),
        "type": "access",
    }
    if extra:
        payload.update(extra)
    token = jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return token, expires_in


def decode_access_token(token: str) -> dict[str, Any] | None:
    """解析并校验令牌；无效或过期时返回 ``None``。"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
    except jwt.InvalidTokenError:
        return None
    if payload.get("type") != "access" or not payload.get("sub"):
        return None
    return payload
