import redis.asyncio as redis
from fastapi import FastAPI
import json
#创建一个redis的连接对象
REDIS_HOST="localhost"
REDIS_PORT=6379
REDIS_DB=0

redis_client=redis.Redis(
    host=REDIS_HOST,#redis服务主机地址
    port=REDIS_PORT,#redis服务端口
    db=REDIS_DB,#redis数据库编号，有0-15编号
    decode_responses=True#获取数据时，将字节数据转换为字符串
)


#redis里面存的是字符串，所以我们如果读取的正好是字符串则不用变
#如果读取出来我们要的是字典或者列表，这需要进行序列换转换

#读取：字符串
async def get_cache(key:str):
    try:
        return await redis_client.get(key)#如果能直接读出来就返回
    except Exception as e:#不能就报错
        print(f"读取缓存失败:{e}")
        return None
    
#读取：字典或列表

async def get_json_cache(key:str):
    try:
        value=await redis_client.get(key)
        if value:
            return json.loads(value)#通过序列化将字符串转换成字典或列表
        else:
            return None
    except Exception as e:
        print(f"读取缓存失败:{e}")
        return None
    
#设置缓存功能 存的时候要求value也得是字符串，所以有必要的话也需要转换一下
async def set_cache(key:str,value:any,expire:int=3600):
    try:
        if isinstance(value,(dict,list)):#判断value是不是字典或者列表
            value=json.dumps(value)#如果是字典或者列表则进行序列化转换
        await redis_client.setex(key,expire,value)
        return True
    except Exception as e:
        print(f"设置缓存失败:{e}")
        return False
