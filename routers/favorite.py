from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_config import get_db
from crud.favorites import add_news_favorite, clear_news_favorite_list, delete_news_favorite, get_news_favorite_list, is_news_favorite
from models.user import User
from schemas.favorite import FavoriteInfo, FavoriteListResponse, FavoriteRequest, FavoriteResponse
from utils.auth import get_current_user
from utils.response import success_response
from starlette import status


router=APIRouter(prefix="/api/favorite",tags=["favorite"])

#检查新闻的收藏状态:检查用户是否登录-》检查新闻是否收藏true或false-》返回响应结果
@router.get("/check")
async def check_favorite(news_id:int=Query(...,alias="newsId"),users:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    is_favorite=await is_news_favorite(db,news_id,users.id)
    return success_response("查询收藏状态成功",data=FavoriteResponse(isFavorite=is_favorite))#用于响应格式返回的是一个字典，不是真值，所以可以直接用字典来返回也可以用Pydantic类，Pydantic类会序列化为字典也是一样的，但是更规范

#添加收藏功能:检查用户是否登录-》检查新闻是否存在-》检查新闻是否已经收藏-》添加收藏-》返回响应结果
@router.post("/add")
async def add_favorite(favorite_data:FavoriteRequest,users:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    favorite=await add_news_favorite(db,favorite_data.news_id,users.id)
    return success_response("收藏成功",data=FavoriteInfo.model_validate(favorite))

#取消收藏功能：用:检查用户是否登录-》检查新闻是否存在-》检查新闻是否已经收藏-》取消收藏-》返回响应结果
@router.delete("/remove")
async def delete_favorite(news_id:int=Query(...,alias="newsId"),users:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    result=await delete_news_favorite(db,news_id,users.id)
    if result:
        return success_response("取消收藏成功")
    else:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="收藏记录不存在")
    
#获取收藏列表
@router.get("/list")
async def get_favorite_list(page:int=Query(1,ge=0),page_size:int=Query(10,ge=1,le=100,alias="pageSize"),users:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    rows,total=await get_news_favorite_list(db,users.id,page,page_size)
    favorite_list=[
        {
            **news.__dict__,#把orm对象的实例属性全部放在字典中
            "favorite_id":favorite_id,
            "favorite_time":favorite_time
        }for news, favorite_id, favorite_time in rows
    ]
    has_more=total>page*page_size
    return success_response("获取收藏列表成功",data=FavoriteListResponse(list=favorite_list,total=total,hasMore=has_more))

#清空收藏列表功能
@router.delete("/clear")
async def clear_favorite_list(users:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    count=await clear_news_favorite_list(db,users.id)
    return success_response(f"成功删除{count}条收藏记录")