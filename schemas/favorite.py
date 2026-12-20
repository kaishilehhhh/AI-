from datetime import datetime

from fastapi import Depends, Query, Request
from pydantic import ConfigDict, Field,BaseModel

from schemas.base import NewsItemBase

class FavoriteResponse(BaseModel):
    is_favorite:bool =Field(...,alias="isFavorite")
    
class FavoriteRequest(BaseModel):
    news_id:int=Field(...,alias="newsId")

class FavoriteInfo(BaseModel):
    id:int
    news_id:int=Field(...,alias="newsId")
    user_id:int=Field(...,alias="userId")
    created_at:datetime=Field(...,alias="createTime")
    model_config=ConfigDict(
        from_attributes=True,  #允许从orm模型属性获取数据，填充数据
        populate_by_name=True
    )
    
#两个Pydantic类，一个新闻类，一个收藏类
class FavoriteItemResponse(NewsItemBase):
    favorite_time:datetime=Field(alias="favoriteTime")
    favorite_id:int=Field(alias="favoriteId")
    model_config=ConfigDict(
        from_attributes=True,
        populate_by_name=True
    )

class FavoriteListResponse(BaseModel):
    list:list[FavoriteItemResponse]
    total:int
    has_more:bool=Field(alias="hasMore")
    model_config=ConfigDict(
        from_attributes=True,
        populate_by_name=True
    )