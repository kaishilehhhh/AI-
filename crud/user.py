from datetime import datetime, timedelta

from fastapi.exceptions import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
import uuid
from models.news import Category, News
from sqlalchemy import select, func, update

from models.user import User, UserToken
from schemas.user import UpdateUserInfo, UpdateUserPassword, UserRequest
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

#验证token有效->返回用户
async def get_user_by_token(db:AsyncSession,token:str):
    query=select(UserToken).where(UserToken.token==token)
    result=await db.execute(query)
    db_token=result.scalar_one_or_none()#查询到的数据库中的token类
    if not db_token or db_token.expires_at<datetime.now():#如果没有token或者token已经过期
        return None
    query=select(User).where(User.id==db_token.user_id)#有效就通过id来查询用户
    result=await db.execute(query)
    return result.scalar_one_or_none()

#更新用户信息
async def update_user(db:AsyncSession,username:str,user_data:UpdateUserInfo):
    #model_dump把 Pydantic 模型转成普通字典：{"bio": "这个用户很懒，什么也没留下"}
    data=user_data.model_dump(
        exclude_unset=True,#排除未设置的参数，也就是前端没有填写的参数，才会更新
        exclude_none=True  #排除为None的参数
    )
    #先查出要更新的用户对象
    db_user=await get_user_by_username(db,username)
    if not db_user:
        raise HTTPException(status_code=404,detail="用户不存在")
    #直接修改ORM对象的属性，SQLAlchemy会自动跟踪变更，请求结束时由get_db统一commit
    for key,value in data.items():
        setattr(db_user,key,value)
    return db_user
    
#更新密码
async def update_password(db:AsyncSession,username:str,user_data:UpdateUserPassword):
    #先查出要更新的用户对象
    db_user=await get_user_by_username(db,username)
    if not db_user:
        raise HTTPException(status_code=404,detail="用户不存在")
    #验证旧密码
    result=verify_password(user_data.old_password,db_user.password)
    if result==False:
        raise HTTPException(status_code=400,detail="旧密码错误")
    #这个新密码不能跟旧密码一样
    if user_data.new_password==user_data.old_password:
        raise HTTPException(status_code=400,detail="新密码不能跟旧密码一样")
    newpassword=get_hash_password(user_data.new_password)#将新密码进行加密
    query=update(User).where(User.username==username).values(password=newpassword)
    result=await db.execute(query)
    await db.commit()
    #检查更新是否成功
    if result.rowcount==0:
        raise HTTPException(status_code=400,detail="更新失败")
    return True
    
    
    

    
