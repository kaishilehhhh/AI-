#提交所有的异常处理函数


from fastapi import HTTPException

from utils.exception import general_exception_handler, http_exception_handler, integrity_error_handler, sqlalchemy_error_handler
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
#注册全局异常处理器：子类在前，父类在后，具体在前面，通用的在后面
def register_exception_handlers(app):
    app.add_exception_handler(HTTPException, http_exception_handler)#业务层异常
    app.add_exception_handler(IntegrityError, integrity_error_handler)#数据库完整性异常
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)#数据库异常
    app.add_exception_handler(Exception, general_exception_handler)#兜底