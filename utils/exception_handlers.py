#提交所有的异常处理函数

#全局的异常处理器只是搬运和格式化，具体的业务错误还得你自己写清楚message，它只是可以捕捉到你raise的异常，然后给你包装输出出去
from fastapi import HTTPException

from utils.exception import general_exception_handler, http_exception_handler, integrity_error_handler, sqlalchemy_error_handler
from sqlalchemy.exc import IntegrityError, SQLAlchemyError
#注册全局异常处理器：子类在前，父类在后，具体在前面，通用的在后面
def register_exception_handlers(app):
    app.add_exception_handler(HTTPException, http_exception_handler)#业务层异常
    app.add_exception_handler(IntegrityError, integrity_error_handler)#数据库完整性异常
    app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)#数据库异常
    app.add_exception_handler(Exception, general_exception_handler)#兜底