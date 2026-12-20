from sqlalchemy.ext.asyncio import AsyncSession

from cache.news_cache import get_cache_category
from models.news import Category, News
from sqlalchemy import select, func, update


#get方法来获得新闻分类数据，这里的db不是默认值，所以放到默认值的前面
async def get_categories(db:AsyncSession,skip: int = 0, limit: int = 100):
    #旁路缓存策略
    #先查缓存有没有
    cache_category=await get_cache_category()
    if cache_category:
        return cache_category
    stmt=select(Category).offset(skip).limit(limit)#查询语句，select()语句后面不能加all()
    result=await db.execute(stmt)#异步函数，执行必须加await
    #没有要先放到缓存中，再返回
    return result.scalars().all()#返回所有就可以
#获取新闻列表
async def get_news_list(db:AsyncSession,category_id:int,skip: int = 0, limit: int = 100):
    stmt=select(News).where(News.category_id==category_id).offset(skip).limit(limit)#skip是跳过几条，limit是列表有几条一共
    result=await db.execute(stmt)
    return result.scalars().all()

#查询每个分类的总量
async def get_news_count(db:AsyncSession,category_id:int):
    #这里用聚合函数来统计
    stmt=select(func.count(News.id)).where(News.category_id==category_id)
    result=await db.execute(stmt)
    return result.scalar()

#获取新闻详情页
async def get_news_detail(db:AsyncSession,news_id:int):
    stmt=select(News).where(News.id==news_id)
    result=await db.execute(stmt)
    return result.scalar_one_or_none()

#更新新闻浏览量+1
async def get_news_views(db:AsyncSession,news_id:int):
    stmt=update(News).where(News.id==news_id).values(views=News.views+1)#update().where().values()是更新语句
    result=await db.execute(stmt)#每次更新都要记得检查一下是否命中更新
    await db.commit()  #每次更新之后就提交事务，防止忘提交
    #判断是否更新成功
    return result.rowcount>0 #rowcount是看命中的行数，如果命中了为1>0，没命中为0，将这个结果返回给调用这个方法的人来判断

async def get_relatedNews(db:AsyncSession,news_id:int,category_id:int,limit: int = 5):
    stmt=select(News).where(
        News.id!=news_id ,News.category_id==category_id
    ).order_by(#order_by是按什么进行排序
        News.views.desc(),News.publish_time.desc()
    ).limit(limit)
    result=await db.execute(stmt)
    result_news=result.scalars().all()
    #用列表推导式只输出新闻的核心数据
    return [{
        "id": news_detail.id,
        "title": news_detail.title,
        "content": news_detail.content,
        "image": news_detail.image,
        "author": news_detail.author,
        "publishTime": news_detail.publish_time,
        "categoryId": news_detail.category_id,
        "views": news_detail.views
    } for news_detail in result_news]
