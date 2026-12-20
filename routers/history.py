from fastapi import APIRouter, Depends, HTTPException, Path, Query
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_config import get_db
from crud.favorites import add_news_favorite, clear_news_favorite_list, delete_news_favorite, get_news_favorite_list, is_news_favorite
from crud.history import add_news_history, clear_news_history, delete_news_history,get_news_history_list
from models.user import User
from schemas.favorite import FavoriteInfo, FavoriteListResponse, FavoriteRequest, FavoriteResponse
from schemas.history import HistoryRequest,HistoryResponse,HistoryListResponse
from utils.auth import get_current_user
from utils.response import success_response
from starlette import status

router=APIRouter(prefix="/api/history",tags=["history"])

#添加浏览历史功能:接口文档中newsId是放在请求体中的，所以用请求体模型来接收
@router.post("/add")
async def add_history(history_data:HistoryRequest,users:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    new_history=await add_news_history(history_data.news_id,users.id,db)
    data=HistoryResponse.model_validate(new_history).model_dump(by_alias=True)#使用字段别名作为字典的字段名字
    return success_response("添加成功",data=data)

#获取浏览历史列表
@router.get("/list")
async def get_history_list(page:int=Query(1,ge=0),page_size:int=Query(10,ge=1,le=100,alias="pageSize"),users:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    rows,total=await get_news_history_list(page,page_size,users.id,db)
    history_list=[
        {
            **news.__dict__,
            "history_id":history_id,
            "view_time":view_time
        }for news, history_id,view_time in rows
    ]
    has_more=total>page*page_size
    data=HistoryListResponse(list=history_list,total=total,has_more=has_more)
    return success_response(data=data)


#删除单条浏览历史   路径参数版
@router.delete("/delete/{history_id}")
async def delete_history(history_id:int=Path(...,description="历史记录ID"),users:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    resuly=await delete_news_history(history_id,users.id,db)
    if not resuly:raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="历史记录不存在")
    return success_response("删除成功")

#清空浏览历史列表
@router.delete("/clear")
async def clear_history(users:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    result=clear_news_history(users.id,db)
    if not result:raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="没有浏览历史")
    return success_response("清空成功")