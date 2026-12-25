"""认证业务逻辑：校验账号密码，并在需要时升级密码哈希"""

from app.core.security import hash_password, password_needs_rehash, verify_password
from app.db.query import execute, fetch_one
from app.models.user import User


async def authenticate_user(username: str, password: str) -> User | None:
    """校验账号密码，成功返回用户，失败返回 ``None``"""
    row = await fetch_one(
        "SELECT * FROM user_password WHERE user_name = %s LIMIT 1",
        [username],
    )
    if row is None:
        return None

    user = User(**row)

    if not verify_password(password, user.user_password):
        return None

    # 兼容历史明文 / 旧格式哈希：登录成功后自动升级
    if password_needs_rehash(user.user_password):
        new_hash = hash_password(password)
        await execute(
            "UPDATE user_password "
            "SET user_password = %s, modify_time = NOW(6), modify_persom = %s "
            "WHERE id = %s",
            [new_hash, user.user_name, user.id],
        )
        user.user_password = new_hash
        user.modify_persom = user.user_name

    return user
