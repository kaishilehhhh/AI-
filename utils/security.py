from passlib.context import CryptContext
from sqlalchemy.util import deprecated

#加载密码上下文
pwd_context=CryptContext(schemes=["bcrypt"],deprecated="auto")

#用于密码加密的方法
def get_hash_password(password:str):
    return pwd_context.hash(password)

#验证密码  plain_password是明文密码，hashed_password是加密后的密码，verify_password返回True/False
def verify_password(plain_password,hashed_password):
    return pwd_context.verify(plain_password,hashed_password)

