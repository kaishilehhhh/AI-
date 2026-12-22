#模块化路由
from fastapi import APIRouter, Query, HTTPException
from fastapi.params import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from crud import news_cache
from config.db_config import get_db
from crud.news import get_categories, get_news_list, get_news_count, get_news_detail, get_news_views, get_relatedNews

#创建APIRouter实例
#prefix:路由前缀（由API接口文档可知）
#tags是标签，可以在docs上清晰分组
router=APIRouter(prefix="/api/news",tags=["news"])

#写接口的流程：
#1.模块化路由-》API接口文档
#2.定义模型类：因为是对数据库中的对象操作，所以要根据数据库中的对象来写模型类-》数据库说明文档
#3.在crud文件夹中写封装操作数据的方法
#4.在路由中调用操作数据的方法，实现前端返回

#Depends依赖注入用于处理全局多次会用到的重复的事情
@router.get("/categories")
async def categories(skip: int =0,limit: int=100,db:AsyncSession=Depends(get_db)):
    categories= await news_cache.get_categories(db,skip,limit)#参数传递的顺序问题注意
    return {
        "code":200,
        "message":"success",
        "data":categories#再更换上数据，新闻分类就做好了
    }
#写完实例之后还得在main.py上就行挂载才可以有功能

#获取新闻列表路由
@router.get("/list")
async def get_newslist(
        #后端中的参数全部都是小写的，前端是驼峰标准，所以查询参数中加了alias别名来与前端对应
        categoryid: int =Query(...,alias="categoryId"),
        page_size: int =Query(10,alias="pageSize",le=100),
        page:int =1,
        db:AsyncSession=Depends(get_db)
):
    #思路：首先是处理分页的规则-》获取新闻列表-》计算总量-》比较是否还有剩余
    offset=(page-1)*page_size#这是跳过的条数
    news_list=await news_cache.get_news_list(db,categoryid,offset,page_size)
    news_count=await get_news_count(db,categoryid)
    has_more=(offset+len(news_list))<news_count
    return {
        "code":200,
        "message":"success",
        "data":{
            "list":news_list,
            "total":news_count,
            "hasMore":has_more#hasmore意思就说是否后面还有内容
        }
    }

#获取新闻详情页
@router.get("/detail")
async def get_newsdetail(news_id:int=Query(...,alias="id"),db:AsyncSession=Depends(get_db)):
    news_detail = await get_news_detail(db,news_id)
    if not(news_detail):
        raise HTTPException(status_code=404,detail="新闻不存在")
    views_re=await get_news_views(db,news_detail.id)
    if not(views_re):
        raise HTTPException(status_code=404,detail="新闻不存在")
    relatednews=await get_relatedNews(db,news_detail.id,news_detail.category_id,5)
    return {
        "code": 200,
        "message": "success",
        "data": {
            "id": news_detail.id,
            "title": news_detail.title,
            "content": news_detail.content,
            "image": news_detail.image,
            "author": news_detail.author,
            "publishTime": news_detail.publish_time,
            "categoryId": news_detail.category_id,
            "views": news_detail.views,
            "relatedNews": relatednews
        }
    }