from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models
from .database import engine
from .routers.auth import router as auth_router
from .routers.conversations import router as conversations_router
from .routers.messages import router as messages_router
from .routers.knowledge_bases import router as knowledge_bases_router
from .routers.documents import router as documents_router
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FixMate 设备售后知识问答与故障排查平台",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 将登录注册相关路由挂载到主项目中
app.include_router(auth_router,prefix="/api/v1/auth",tags=["auth"])
# 将对话相关路由挂载到主项目中
app.include_router(conversations_router,prefix="/api/v1/conversations",tags=["conversations"])
# 将消息相关路由挂载到主项目中
app.include_router(messages_router,prefix="/api/v1",tags=["messages"])
# 将知识库相关路由挂载到主项目中
app.include_router(knowledge_bases_router,prefix="/api/v1/knowledge-bases",tags=["knowledge-bases"])
# 将文档相关路由挂载到主项目中
app.include_router(documents_router,prefix="/api/v1",tags=["documents"])



@app.get("/")
def root():
    return {
        "message": "FixMate API is running",
        "service": "FixMate",
        "version": "1.0.0",
    }
