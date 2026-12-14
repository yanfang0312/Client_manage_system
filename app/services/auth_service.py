"""认证业务逻辑。

当前实现为本地 MySQL ``user_password`` 表的账号密码校验。
拿到正式登录接口后，只需修改 :func:`authenticate_user`
（或在此调用远程接口），保持返回 ``User`` 即可，上层路由无需改动。

【数据访问方式】
这里不再使用 Tortoise ORM 的查询 API，
而是直接写 SELECT / UPDATE 原生 SQL，通过 app/db/query.py 执行。
返回的 User 对象只是用查询结果构造出来的数据载体，不会再触发 ORM 查询。
"""

from app.core.security import hash_password, password_needs_rehash, verify_password
from app.db.query import execute, fetch_one
from app.models.user import User


async def authenticate_user(username: str, password: str) -> User | None:
    """校验账号密码，成功返回用户，失败返回 ``None``。"""
    # SQL：SELECT * FROM user_password WHERE user_name = %s LIMIT 1
    # %s 的值由第二个参数传入，驱动会安全转义。
    row = await fetch_one(
        "SELECT * FROM user_password WHERE user_name = %s LIMIT 1",
        [username],
    )
    if row is None:
        return None

    # 用查询结果构造 User 对象，方便上层继续用 user.id / user.username。
    # 这里只是普通对象构造，不会访问数据库。
    user = User(**row)

    if not verify_password(password, user.user_password):
        return None

    # 兼容历史明文 / 旧格式哈希：登录成功后自动升级
    if password_needs_rehash(user.user_password):
        new_hash = hash_password(password)
        # SQL：UPDATE user_password
        #      SET user_password = %s, modify_time = NOW(6), modify_persom = %s
        #      WHERE id = %s
        await execute(
            "UPDATE user_password "
            "SET user_password = %s, modify_time = NOW(6), modify_persom = %s "
            "WHERE id = %s",
            [new_hash, user.user_name, user.id],
        )
        user.user_password = new_hash
        user.modify_persom = user.user_name

    return user
