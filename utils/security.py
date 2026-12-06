from passlib.context import CryptContext
from sqlalchemy.util import deprecated

#加载密码上下文
pwd_context=CryptContext(schemes=["bcrypt"],deprecated="auto")

#用于密码加密的方法
def get_hash_password(password:str):
    return pwd_context.hash(password)



