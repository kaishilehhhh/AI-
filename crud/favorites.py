from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.favorites import Favorite
from models.news import News
#检查收藏状态
async def is_news_favorite(db:AsyncSession,news_id:int,user_id:int):
    query=select(Favorite).where(Favorite.news_id==news_id,Favorite.user_id==user_id)
    result=await db.execute(query)#如果收藏了就会在这个favorite这个表中查到数据
    return result.scalar_one_or_none() is not None#最后返回是布尔值，如果收藏了不是空返回true，没收藏返回false

#添加收藏
async def add_news_favorite(db:AsyncSession,news_id:int,user_id:int):
    favorite=Favorite(news_id=news_id,user_id=user_id)
    db.add(favorite)
    await db.commit()
    await db.refresh(favorite)
    return favorite

#取消收藏
async def delete_news_favorite(db:AsyncSession,news_id:int,user_id:int):
    #因为Favorite这个ORM模型类中有唯一性约束，所以不用判断是否存在，是否删除了
    query=delete(Favorite).where(Favorite.news_id==news_id,Favorite.user_id==user_id)
    result=await db.execute(query)
    await db.commit()
    return result.rowcount > 0#删除成功的话命中一行>0，是true，反之是false

#获取收藏列表
async def get_news_favorite_list(db:AsyncSession,user_id:int,page:int,page_size:int):
    #统计收藏的总量:某个用户下的收藏总量
    count_query=select(func.count()).where(Favorite.user_id==user_id)
    count=await db.execute(count_query)#执行excute方法返回的count是一个结果的表格，不是数值类型
    total=count.scalar_one()#scalar方法是取第一行的第一列的值，scalar_one()方法是在scalar()的基础上更严格要求结果集必须是一行，没有行或者多行就会报错
    #联表查询+分页
    #select(查询的主题模型类，字段别名).join(联合查询的模型类,与之联接的关系).where(查询的条件).offset(跳过的数量).limit(每页多少数量)
    #联表查询时两个表中有字段名相同时，可以起别名，避免冲突
    offset=(page-1)*page_size
    query=select(News,Favorite.id.label("favorite_id"),Favorite.created_at.label("favorite_time")).join(Favorite,Favorite.news_id == News.id).where(Favorite.user_id == user_id).order_by(Favorite.created_at.desc()).offset(offset).limit(page_size)
    result=await db.execute(query)#返回的是一个列表[(News, favorite_id, favorite_time),]根据select中的内容返回的
    return result.all(),total

#清空收藏列表
async def clear_news_favorite_list(db:AsyncSession,user_id:int):
    query=delete(Favorite).where(Favorite.user_id==user_id)
    result=await db.execute(query)
    await db.commit()
    return result.rowcount or 0
    