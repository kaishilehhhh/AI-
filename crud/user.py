from datetime import datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession
import uuid
from models.news import Category, News
from sqlalchemy import select, func, update

from models.user import User, UserToken
from schemas.user import UserRequest
from utils.security import get_hash_password, verify_password

#由用户名判断是否存在这个用户
async def get_user_by_username(db: AsyncSession, username: str):
    query=select(User).where(User.username==username)
    result=await db.execute(query)
    return result.scalar_one_or_none()#如果存在返回这个用户对象，不存在返回none

#创建新用户
async def create_user(db: AsyncSession, user_data:UserRequest):
#首先的处理是将密码进行加密，使用passlib
    hash_password=get_hash_password(user_data.password)
    user= User(username=user_data.username,password=hash_password)
    db.add(user)
    await db.commit()
    await db.refresh(user)#从数据库读出最新的user返回
    return user

#生成token
async def create_token(db:AsyncSession,user_id:int):
    #用uuid4生成token
    token=str(uuid.uuid4())
    #设置存活时间
    #这个timedalta类是python内置的，可以设置时间间隔，还可以这样设置timedelta(days=7,hours=5,minutes=10,seconds=20)
    expire_time=datetime.now()+timedelta(days=7)
    #查询有没有token现在
    query=select(UserToken).where(UserToken.user_id==user_id)
    result=await db.execute(query)
    user_token=result.scalar_one_or_none()
    #如果现在有token，则更新token，没有token，则创建token
    if user_token:
        user_token.token=token
        user_token.expires_at=expire_time
    else:
        user_token=UserToken(user_id=user_id,token=token,expires_at=expire_time)
        db.add(user_token)
        await db.commit()
    return token

#验证登录
async def Authenticate_login(db:AsyncSession,username:str,password:str):
    #验证用户是否存在
    user=await get_user_by_username(db,username)
    if not user:
        return None
    #验证密码
    result=verify_password(password,user.password)
    if not result:
        return None
    #都合格了就返回这个用户
    return user