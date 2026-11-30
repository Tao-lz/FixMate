from app.rag.query_rewriter import QueryRewriter


class FakeResponse:
    content = "E101 在潮湿环境下应该怎么检查？"


class FakeLLM:
    def invoke(self, _messages):
        return FakeResponse()


def test_only_context_dependent_questions_are_rewritten():
    history = [
        {"role": "user", "content": "E101 怎么检查？"},
        {"role": "assistant", "content": "检查压力传感器。"},
    ]

    assert QueryRewriter.should_rewrite(
        "那潮湿环境呢？",
        history,
    )
    assert not QueryRewriter.should_rewrite(
        "X200-A 的最大工作压力是多少？",
        history,
    )
    assert not QueryRewriter.should_rewrite(
        "那潮湿环境呢？",
        [],
    )


def test_rewrite_returns_clean_standalone_question(monkeypatch):
    from app.settings import settings

    monkeypatch.setattr(
        settings,
        "QUERY_REWRITE_ENABLED",
        True,
    )
    rewriter = QueryRewriter()
    rewriter._llm = FakeLLM()

    result = rewriter.rewrite(
        "那潮湿环境呢？",
        [
            {"role": "user", "content": "E101 怎么检查？"},
            {"role": "assistant", "content": "检查压力传感器。"},
        ],
    )

    assert result == "E101 在潮湿环境下应该怎么检查？"
