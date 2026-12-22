#新闻相关的缓存设计方法


#获取新闻分类的方法
from typing import Dict, Optional

from config import cache_config
GETCATEGORY_KEY="news:gategories"
NEWS_KEY="news_list"

async def get_cache_category():
    return await cache_config.get_json_cache(GETCATEGORY_KEY)

#存储新闻分类的方法
#分类，配置 7200；列表：600；详情：1800；验证码：120---数据越稳定，缓存越持久
#为啥不都设置成一样的过期时间呢，因为避免所有key同一时间过期，引发缓存雪崩
async def set_cache_category(data:list[Dict[str,any]],expire:int=7200):
   return await cache_config.set_cache(GETCATEGORY_KEY,data,expire)



#获取新闻分类列表
#存储新闻列表
async def set_cache_news_list(category_id:Optional[int],page:int,pagesize:int,value:list[Dict[str,any]],expire:int=1800):
    #首先这个key得是唯一的才可以，设计成：newslist:分类id:页码：页的大小
    #还得判断这个分类id有没有，如果没给的话就认为是all
    if category_id is None:
        category_id="all"
    key=f"NEWS_KEY:{category_id}:{page}:{pagesize}"
    return await cache_config.set_cache(key,value,expire)

#读取新闻列表
async def get_cache_news_list(category_id:Optional[int],page:int,pagesize:int):
    if category_id is None:
        category_id="all"
    key=f"NEWS_KEY:{category_id}:{page}:{pagesize}"
    return await cache_config.get_json_cache(key)#返回的就是字典或者是列表
