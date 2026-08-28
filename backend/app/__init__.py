import os

from .settings import settings


# huggingface_hub 在首次导入时读取此变量，必须在 RAG 模块之前设置。
os.environ.setdefault("HF_ENDPOINT", settings.HF_ENDPOINT)
if settings.HF_HUB_DISABLE_XET:
    os.environ.setdefault("HF_HUB_DISABLE_XET", "1")
