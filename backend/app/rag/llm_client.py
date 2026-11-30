# deepseek的调用
from langchain_deepseek import ChatDeepSeek

from ..settings import settings


class LLMClient:
    def __init__(self):
        self._llm: ChatDeepSeek | None = None

    def get_client(self) -> ChatDeepSeek:
        if self._llm is None:
            if not settings.DEEPSEEK_API_KEY:
                raise RuntimeError(
                    "未配置 DEEPSEEK_API_KEY"
                )

            self._llm = ChatDeepSeek(
                model="deepseek-chat",
                api_key=settings.DEEPSEEK_API_KEY,
                temperature=0.2,
                max_tokens=2000,
            )

        return self._llm

    def invoke(self, messages):
        return self.get_client().invoke(messages)

    def stream(self, messages):
        yield from self.get_client().stream(messages)


llm_client = LLMClient()
