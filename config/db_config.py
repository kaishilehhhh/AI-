import os

from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# 加载项目根目录下的 .env 文件（本地开发用；服务器部署时可以直接设置系统环境变量）
load_dotenv()

# 数据库连接信息全部从环境变量读取，密码不再写死在代码里
DB_USER = os.getenv("DB_USER", "root")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "3306")
DB_NAME = os.getenv("DB_NAME", "news_app")

# 没有配置密码时给出明确提示（别人克隆仓库后漏了复制 .env 也能看懂）
if not DB_PASSWORD:
    raise RuntimeError("未找到数据库密码：请将 .env.example 复制为 .env，并填入你的数据库配置")

# 数据库的URL
ASYNC_DATABASE_URL = (
    f"mysql+aiomysql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
)

# 创建异步引擎  管理连接池，连接的复用
async_engine = create_async_engine(
    ASYNC_DATABASE_URL,
    echo=True,  # 可选，输出SQL日志
    pool_size=10,  # 设置连接池中保持的持久连接数
    max_overflow=20  # 设置连接池允许创建的额外连接数
)

# 创建异步会话工厂
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine,
    expire_on_commit=False,
    class_=AsyncSession
)

# 依赖项，用于获取数据库会话
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session            # ← 把 session 交给路由函数
            await session.commit()   # 路由正常结束，提交
        except Exception:
            await session.rollback() # 出异常，回滚
            raise
        finally:
            await session.close()    # 归还连接
