from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Index, ForeignKey, Text, Enum
from sqlalchemy.orm import DeclarativeBase, Mapped,mapped_column
from sqlalchemy import Integer,String

class Base(DeclarativeBase):
    pass

class User(Base):
    """
    用户信息表ORM模型
    """

    __tablename__ = "user"

    # 创建索引
    __table_args__ = (
        Index("username_UNIQUE", "username"),#这里索引的名字是跟数据库表中的索引名字是一样的
        Index("phone_UNIQUE", "phone"),
    )

    # 用户ID
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="用户ID"
    )

    # 用户名
    username: Mapped[str] = mapped_column(
        String(50),
        unique=True,
        nullable=False,
        comment="用户名"
    )

    # 密码（加密存储）
    password: Mapped[str] = mapped_column(
        String(255),
        nullable=False,#不允许为空
        comment="密码（加密存储）"
    )

    # 昵称
    nickname: Mapped[Optional[str]] = mapped_column(
        String(50),
        comment="昵称"
    )

    # 头像URL
    avatar: Mapped[Optional[str]] = mapped_column(
        String(255),
        comment="头像URL",
        default="https://fastly.jsdelivr.net/npm/@vant/assets/cat.jpeg"
    )

    # 性别
    gender: Mapped[Optional[str]] = mapped_column(
        Enum("male", "female", "unknown"),#Enum就是只能用枚举的这些来填写
        comment="性别",
        default="unknown"
    )

    # 个人简介
    bio: Mapped[Optional[str]] = mapped_column(
        String(500),
        comment="个人简介",
        default="这个人很懒，什么都没留下"
    )

    # 手机号
    phone: Mapped[Optional[str]] = mapped_column(
        String(20),
        unique=True,
        comment="手机号"
    )

    # 创建时间
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        comment="创建时间"
    )

    # 更新时间
    updated_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )

class UserToken(Base):
    __tablename__ = "user_token"
    __table_args__ = (
        Index("token_UNIQUE", "token"),
        Index("fk_user_token_user_idx","user_id")
    )
    id:Mapped[int]=mapped_column(
        Integer,
        autoincrement=True,
        primary_key=True,
        nullable=False,
        comment="令牌ID"
    )
    user_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("user.id"),
        nullable=False,
        comment="用户ID"
    )
    token: Mapped[str] = mapped_column(
        String(255),
        unique=True,
        nullable=False,
        comment="令牌值"
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        comment="创建时间"
    )
    #过期时间
    expires_at: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        comment="过期时间"
    )

    def __repr__(self):
        return f"<UserToken(id={self.id}, user_id={self.user_id}, token='{self.token}')>"

