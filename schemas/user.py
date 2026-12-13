from pydantic import BaseModel, ConfigDict
from pydantic import Field 
from datetime import datetime
from typing import Optional

from sqlalchemy import DateTime, Index, ForeignKey, Text, Enum
from sqlalchemy.orm import DeclarativeBase, Mapped,mapped_column
from sqlalchemy import Integer,String
#请求体参数先定义一个pydantic类，用来对数据进行校验
class UserRequest(BaseModel):
    username: str
    password: str
    

class UserInformation(BaseModel):
    """
    用户信息基础数据模型
    """
    nickname: Optional[str] = Field(None, max_length=50, description="昵称")
    avatar: Optional[str] = Field(None, max_length=255, description="头像URL")
    gender: Optional[str] = Field(None, max_length=10, description="性别")
    bio: Optional[str] = Field(None, max_length=500, description="个人简介")
    
#userinfo是由基础信息类+info类
class UserInforResponse(UserInformation):
    id:int
    username:str
        #模型的配置
    model_config=ConfigDict(
        from_attributes=True  #允许从orm模型属性获取数据，填充数据
    )

#data数据的组成
#先定义一个pydantic类，用来返回数据
class UserAuthResponse(BaseModel):
    token:str
    user_info:UserInforResponse=Field(...,alias="userInfo")  #别名
    
    #模型的配置
    model_config=ConfigDict(
        populate_by_name=True,  #通过字段名填充数据
        from_attributes=True  #允许从orm模型属性获取数据，填充数据
    )
    
#更新用户信息的数据模型
class UpdateUserInfo(BaseModel):
    nickname: str=None
    avatar: str=None
    gender: str=None
    bio:str=None
    phone:str=None

#更新用户密码
class UpdateUserPassword(BaseModel):
    #接口文档里前端传的是驼峰命名（oldPassword/newPassword），所以用alias别名来接收
    old_password:str=Field(...,alias="oldPassword")
    new_password:str=Field(...,alias="newPassword")
    model_config=ConfigDict(
        populate_by_name=True  #允许用字段名（old_password）或别名（oldPassword）填充
    )