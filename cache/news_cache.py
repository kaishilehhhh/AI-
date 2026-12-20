#新闻相关的缓存设计方法


#获取新闻分类的方法
from typing import Dict

from config import cache_config
GETCATEGORY_KEY="news:gategories"

async def get_cache_category():
    return await cache_config.get_json_cache(GETCATEGORY_KEY)

#存储新闻分类的方法
#分类，配置 7200；列表：600；详情：1800；验证码：120---数据越稳定，缓存越持久
#为啥不都设置成一样的过期时间呢，因为避免所有key同一时间过期，引发缓存雪崩
async def set_cache_category(data:list[Dict[str,any]],expire:int=7200):
   return await cache_config.set_cache(GETCATEGORY_KEY,data,expire)
    