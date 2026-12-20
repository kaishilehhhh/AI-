from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_config import get_db
from models.user import User
from schemas.user import UpdateUserInfo, UpdateUserPassword, UserAuthResponse, UserInforResponse, UserInformation, UserRequest
from crud import user
import starlette.status

from utils import response
from utils.auth import get_current_user

#用户路由
router = APIRouter(prefix="/api/user", tags=["user"])

#用户注册功能
@router.post("/register")
#用了一个请求体参数，请求体参数是进行提交数据修改数据采用的
#思路：检查用户是否已经存在-》不存在的话创建用户-》生成token-》响应结果
async def register(user_data:UserRequest,db:AsyncSession=Depends(get_db)):
    exiting_user=await user.get_user_by_username(db,user_data.username)
    if exiting_user:
        raise HTTPException(status_code=starlette.status.HTTP_400_BAD_REQUEST,detail="用户已经存在")
    new_user=await user.create_user(db,user_data)
    new_token=await user.create_token(db,new_user.id)
    #return {
    #        "code": 200,
    #       "message": "注册成功",
    #        "data": {
    #           "token": new_token,
    #            "userInfo": {
    #               "id": new_user.id,
    #                "username": new_user.username,
    #                "bio": new_user.bio,
    #                "avatar":new_user.avatar
    #                }
    #            }
    #    }
    response_data=UserAuthResponse(token=new_token,user_info=UserInforResponse.model_validate(new_user))#model_validate()方法将orm模型提取出所需要表达的数据来
    return response.success_response("注册成功",data=response_data)

#用户登录功能
@router.post("/login")
async def login(login_user:UserRequest,db:AsyncSession=Depends(get_db)):
    loginuser=await user.Authenticate_login(db,login_user.username,login_user.password)
    if not loginuser:
        raise HTTPException(status_code=starlette.status.HTTP_401_UNAUTHORIZED,detail="用户名或密码错误")
    #登录成功的话就更新token
    new_token=await user.create_token(db,loginuser.id)
    response_data=UserAuthResponse(token=new_token,user_info=UserInforResponse.model_validate(loginuser))
    return response.success_response("登录成功",data=response_data)

@router.get("/info")
#获取用户的具体信息做法：封装crud方法-》功能整合成一个工具函数-》路由导入使用：依赖注入
async def get_user_info(user:User=Depends(get_current_user)):
    return response.success_response("获取用户信息成功",data=UserInforResponse.model_validate(user))

#修改用户信息
@router.put("/update")
#验证token有效-》更新用户信息（用户提交的信息put-》用Pydantic来接受参数更新数据库）-》展示用户信息
async def update_user_info(update_user:UpdateUserInfo,users:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    new_user=await user.update_user(db,users.username,update_user)
    return response.success_response("更新用户信息成功",data=UserInforResponse.model_validate(new_user))

#修改密码:先验证token有效-》验证旧密码-》修改密码-》返回结果
@router.put("/password")
async def update_userpassword(user_data:UpdateUserPassword,users:User=Depends(get_current_user),db:AsyncSession=Depends(get_db)):
    result=await user.update_password(db,users.username,user_data)
    if result:
        return response.success_response("密码修改成功",data=None)
    else:
        raise HTTPException(status_code=starlette.status.HTTP_400_BAD_REQUEST,detail="修改密码失败")