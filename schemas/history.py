from datetime import datetime

from fastapi import Depends, Query, Request
from pydantic import ConfigDict, Field,BaseModel

from schemas.base import NewsItemBase


#添加浏览历史的请求体：接口文档里newsId是放在请求体中的
class HistoryRequest(BaseModel):
    news_id:int=Field(...,alias="newsId")

class HistoryResponse(BaseModel):
    id:int
    news_id:int=Field(alias="newsId")
    user_id:int=Field(alias="userId")
    view_time:datetime=Field(alias="viewTime")
    model_config=ConfigDict(
        from_attributes=True,
        populate_by_name=True
    )
    
class HistoryItemResponse(NewsItemBase):
    history_id:int
    view_time:datetime=Field(alias="viewTime")
    model_config=ConfigDict(
        from_attributes=True,
        populate_by_name=True
    )
class HistoryListResponse(BaseModel):
    has_more:bool=Field(alias="hasMore")
    total:int
    list:list[HistoryItemResponse]
    model_config=ConfigDict(
        from_attributes=True,
        populate_by_name=True
    )
    