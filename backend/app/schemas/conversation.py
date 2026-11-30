from pydantic import BaseModel
from datetime import datetime

# 创建对话时校验数据
class ConversationCreate(BaseModel):
    knowledge_base_id: int
    title: str = "新对话" # 默认值

# 更新对话标题时校验数据
class ConversationUpdate(BaseModel):
    title: str

# 对话响应模型，控制后端从数据库查到对话数据后，按照固定格式返回前端
class ConversationResponse(BaseModel):
    id: int
    title: str
    user_id: int
    knowledge_base_id: int
    created_at: datetime
    updated_at: datetime | None

    class Config:
        from_attributes = True
