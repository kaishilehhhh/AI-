# 这是一个示例 Python 脚本。

# 按 Ctrl+F5 执行或将其替换为您的代码。
# 按 双击 Shift 在所有地方搜索类、文件、工具窗口、操作和设置。
#终端用：uvicorn main:app --reload 打开
#用ctrl + C结束
#人能看懂的接口调试文档：http://127.0.0.1:8000/docs
from fastapi import FastAPI
from pip._internal.network import auth

from routers import favorite, history, news,user
from fastapi.middleware.cors import CORSMiddleware

from utils.exception_handlers import register_exception_handlers
#前后端不同源是不可以相通的，即前端无法访问后端，然后我们可以借助CORS中间件来解决
#就是允许哪些前端网址可以访问后端，同源的三个要求是：端口，域名，协议相同
app=FastAPI()

#注册异常处理器，以后有异常，都是它来接管
register_exception_handlers(app)

@app.get('/')
def hello_world():
    return 'Hello World!'

origins = [
    'http://localhost:5173',
]
#添加cors中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=['*'],#["*"]是让所有网址都可以访问，我们做测试可以，但是上网公开的时候肯定不行，以后可以换成origins
    allow_credentials=True,#这个是允许携带cookie
    allow_methods=["*"],#允许使用所有方法，get,put等等，
    allow_headers=["*"],#允许所有请求头
)


#路由挂载
app.include_router(news.router)
app.include_router(user.router)
app.include_router(favorite.router)
app.include_router(history.router)



