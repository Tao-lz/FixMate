import logging
import re

from langchain_core.messages import HumanMessage, SystemMessage
from langchain_deepseek import ChatDeepSeek

from ..settings import settings


logger = logging.getLogger(__name__)

REWRITE_SYSTEM_PROMPT = """
你负责设备售后问答系统中的查询改写。

根据最近对话，把用户当前追问改写成一条可独立检索的问题。

规则：
1. 只输出改写后的问题，不要回答问题。
2. 保留设备型号、故障码、零件号和数值参数。
3. 不要添加对话中没有出现的事实。
4. 问题已经可以独立理解时，原样返回。
5. 不要输出解释、标题或引号。
""".strip()

REFERENCE_TERMS = (
    "这",
    "那",
    "它",
    "上述",
    "刚才",
    "前面",
    "这个",
    "那个",
    "该设备",
    "这种情况",
    "怎么办",
    "怎么处理",
)


class QueryRewriter:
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
                temperature=0,
                max_tokens=160,
            )

        return self._llm

    @staticmethod
    def should_rewrite(
        query: str,
        history: list[dict] | None,
    ) -> bool:
        if not history:
            return False

        normalized = query.strip()
        if not normalized:
            return False

        if len(normalized) <= 8:
            return True

        return len(normalized) <= 40 and any(
            term in normalized
            for term in REFERENCE_TERMS
        )

    @staticmethod
    def _format_history(
        history: list[dict],
    ) -> str:
        lines: list[str] = []

        for message in history[-6:]:
            role = message.get("role")
            content = message.get("content", "").strip()
            if role not in {"user", "assistant"} or not content:
                continue

            if len(content) > 800:
                content = content[:800] + "..."

            label = "用户" if role == "user" else "助手"
            lines.append(f"{label}：{content}")

        return "\n".join(lines)

    @staticmethod
    def _clean_result(
        content: str,
        original: str,
    ) -> str:
        rewritten = content.strip().strip("\"'“”")
        rewritten = re.sub(r"^改写后[:：]\s*", "", rewritten)
        rewritten = re.sub(
            r"^独立检索问题[:：]\s*",
            "",
            rewritten,
        )

        if not rewritten or len(rewritten) > 400:
            return original
        return rewritten

    def rewrite(
        self,
        query: str,
        history: list[dict] | None,
    ) -> str:
        if not settings.QUERY_REWRITE_ENABLED:
            return query
        if not self.should_rewrite(query, history):
            return query

        history_text = self._format_history(history or [])
        if not history_text:
            return query

        prompt = (
            f"最近对话：\n{history_text}\n\n"
            f"当前追问：{query}\n\n"
            "独立检索问题："
        )

        try:
            response = self.get_client().invoke(
                [
                    SystemMessage(
                        content=REWRITE_SYSTEM_PROMPT
                    ),
                    HumanMessage(content=prompt),
                ]
            )
            content = response.content
            if not isinstance(content, str):
                return query

            rewritten = self._clean_result(
                content,
                query,
            )
            logger.debug(
                "检索问题改写: %r -> %r",
                query,
                rewritten,
            )
            return rewritten
        except Exception:
            logger.warning(
                "查询改写失败，使用原始问题",
                exc_info=True,
            )
            return query


query_rewriter = QueryRewriter()
