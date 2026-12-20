from datetime import datetime

from sqlalchemy import UniqueConstraint, Index, Integer, ForeignKey, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from models.news import News
from models.user import User


class Base(DeclarativeBase):
    pass
class History(Base):
    """浏览历史的orm模型类"""
    __tablename__ = 'history'
    
    __table_args__ = (
        Index('fk_history_news_idx', 'news_id'),
        Index('fk_history_user_idx', 'user_id'),
        Index('idx_view_time', 'view_time')
    )
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey(User.id), nullable=False)
    news_id: Mapped[int] = mapped_column(Integer, ForeignKey(News.id), nullable=False)
    view_time: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow,nullable=False)

    def __repr__(self):
        return f"<history(id={self.id}, user_id={self.user_id}, news_id={self.news_id})>"