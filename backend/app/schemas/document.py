from pydantic import BaseModel
from datetime import datetime

# 文档响应模型，控制后端从数据库查到文档数据后，按照固定格式返回前端
class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_path: str
    file_type: str
    knowledge_base_id: int
    status: str
    created_at: datetime
    updated_at: datetime | None

    class Config:
        from_attributes = True
