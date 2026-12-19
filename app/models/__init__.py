"""数据模型统一导出，Tortoise 从 ``app.models`` 发现模型。"""

from app.models.client import Client
from app.models.user import User

# 对外导出两个模型；Tortoise 也会从 app.models 这个包加载它们
__all__ = ["Client", "User"]
