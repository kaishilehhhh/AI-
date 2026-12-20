from sqlalchemy import delete, func, select
from sqlalchemy.ext.asyncio import AsyncSession

from models.favorites import Favorite
from models.history import History
from models.news import News

#添加浏览历史
async def add_news_history(news_id:int,use_id:int,db:AsyncSession):
    new_history=History(user_id=use_id,news_id=news_id)
    db.add(new_history)
    await db.commit()
    await db.refresh(new_history)
    return new_history

#获取浏览历史列表:联表查询+分页
async def get_news_history_list(page:int,page_size:int,user_id:int,db:AsyncSession):
    count_query=select(func.count()).where(History.user_id==user_id)
    count=await db.execute(count_query)#执行excute方法返回的count是一个结果的表格，不是数值类型
    total=count.scalar_one()#scalar方法是取第一行的第一列的值，scalar_one()方法是在scalar()的基础上更严格要求结果集必须是一行，没有行或者多行就会报错
        #联表查询+分页
        #select(查询的主题模型类，字段别名).join(联合查询的模型类,与之联接的关系).where(查询的条件).offset(跳过的数量).limit(每页多少数量)
        #联表查询时两个表中有字段名相同时，可以起别名，避免冲突
    offset=(page-1)*page_size
    query=select(News,History.id.label("history_id"),History.view_time).join(History,History.news_id == News.id).where(History.user_id == user_id).order_by(History.view_time.desc()).offset(offset).limit(page_size)
    result=await db.execute(query)#返回的是一个列表[(News, favorite_id, favorite_time),]根据select中的内容返回的
    return result.all(),total

#删除单条历史数据
async def delete_news_history(history_id:int,user_id:int,db:AsyncSession):
    query=delete(History).where(History.id==history_id,History.user_id==user_id)
    result=await db.execute(query)
    await db.commit()
    return result.rowcount > 0#删除成功的话命中一行>0，是true，反之是false

#清空浏览历史
async def clear_news_history(user_id:int,db:AsyncSession):
    query=delete(History).where(History.user_id==user_id)
    result=await db.execute(query)
    await db.commit()
    return result.rowcount > 0