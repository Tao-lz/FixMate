from pydantic import BaseModel
from datetime import datetime

# 创建知识库
class KnowledgeBaseCreate(BaseModel):
    name:str
    description:str = ""# 简介，不传默认为空字符串

# 修改知识库
class KnowledgeBaseUpdate(BaseModel):
    name:str | None= None
    description:str | None= None# 设为None可以选择传不传参数

# 知识库响应模型
class KnowledgeBaseResponse(BaseModel):
    id: int
    name: str
    description: str
    user_id: int
    created_at: datetime
    updated_at: datetime | None

    class Config:
        from_attributes = True