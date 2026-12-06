#新闻部分的模型类
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Index, ForeignKey, Text
from sqlalchemy.orm import DeclarativeBase, Mapped,mapped_column
from sqlalchemy import Integer,String


#第一个是基类
class Base(DeclarativeBase):
    created_at:Mapped[datetime]=mapped_column(
        DateTime,#这个Datetime是sqlalchemy里面的Datetime
        default=datetime.now,
        comment="创建时间"
    )
    updated_at:Mapped[datetime]=mapped_column(
        DateTime,default=datetime.now,
        onupdate=datetime.now,
        comment="更新时间"
    )
#模型类
class Category(Base):
    __tablename__="news_category"
    id:Mapped[int]=mapped_column(Integer,primary_key=True,autoincrement=True,comment="分类ID")
    name:Mapped[str]=mapped_column(String(50),nullable=False,unique=True,comment="分类名称")
    sort_order:Mapped[int]=mapped_column(Integer,default=0,nullable=False,comment="排序")

    def __repr__(self):
        return f"<Category (id={self.id},name={self.name},sort_order={self.sort_order})>"
    #便于返回输出结果

class News(Base):
    __tablename__ = "news"

    # 创建索引：提高查询速度
    __table_args__ = (
        Index("fk_news_category_idx", "category_id"),  # 分类索引
        Index("idx_publish_time", "publish_time"),     # 发布时间索引
    )

    # 新闻ID
    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
        comment="新闻ID"
    )

    # 新闻标题
    title: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        comment="新闻标题"
    )

    # 新闻简介
    description: Mapped[Optional[str]] = mapped_column(
        String(500),
        comment="新闻简介"
    )

    # 新闻内容
    content: Mapped[str] = mapped_column(
        Text,
        nullable=False,
        comment="新闻内容"
    )

    # 封面图片URL
    image: Mapped[Optional[str]] = mapped_column(
        String(255),
        comment="封面图片URL"
    )

    # 作者
    author: Mapped[Optional[str]] = mapped_column(
        String(50),
        comment="作者"
    )

    # 新闻分类ID（外键）
    category_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("news_category.id"),
        nullable=False
    )

    # 浏览量
    views: Mapped[int] = mapped_column(
        Integer,
        default=0,
        nullable=False,
        comment="浏览量"
    )

    # 发布时间
    publish_time: Mapped[datetime] = mapped_column(
        DateTime,
        default=datetime.now,
        comment="发布时间"
    )

    # 对象字符串表示
    def __repr__(self):
        return f"<News(id={self.id}, title='{self.title}', views={self.views})>"
