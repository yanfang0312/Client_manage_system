"""认证业务逻辑。

当前实现为本地 MySQL ``user_password`` 表的账号密码校验。
拿到正式登录接口后，只需修改 :func:`authenticate_user`
（或在此调用远程接口），保持返回 ``User`` 即可，上层路由无需改动。
"""

from app.core.security import hash_password, password_needs_rehash, verify_password
from app.models.user import User


async def authenticate_user(username: str, password: str) -> User | None:
    """校验账号密码，成功返回用户，失败返回 ``None``。"""
    user = await User.get_or_none(user_name=username)
    if user is None:
        return None
    if not verify_password(password, user.user_password):
        return None

    # 兼容历史明文 / 旧格式哈希：登录成功后自动升级
    if password_needs_rehash(user.user_password):
        user.user_password = hash_password(password)
        user.modify_persom = user.user_name
        await user.save()

    return user
