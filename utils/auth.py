#验证token有效到用户存在，并返回用户
from fastapi import Depends, Header
from sqlalchemy.ext.asyncio import AsyncSession
import starlette
from crud import user
from utils.exception import http_exception_handler, integrity_error_handler, sqlalchemy_error_handler
from  config.db_config import get_db
from fastapi.exceptions import HTTPException
#这个authorization是放token的一个位置,是从前端的请求头中获取的
async def get_current_user(authorization:str=Header(...,alias="Authorization"),db:AsyncSession=Depends(get_db)):
    
    #这个函数调用里面的token还不能直接写authorization,应为从前端中请求头中获取的Authorization:Bearer XXXX
    #我们要的是Bearer后面的token
    #token=authorization.split(" ")[1]#第一种方法就是通过空白来切割成列表，第二个元素是token
    token=authorization.replace("Bearer ","")#第二种方法就是将Bearer(注意要带上后面的空格)替换成空
    token_user=await user.get_user_by_token(db,token)
    if not token_user:
       raise HTTPException(status_code=starlette.status.HTTP_401_UNAUTHORIZED,detail="无效的令牌或者已经过期的令牌或者该用户不存在")
   
    return token_user