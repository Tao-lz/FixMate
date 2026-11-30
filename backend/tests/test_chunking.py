from app.rag.chunking import (
    count_tokens,
    split_document_content,
)


class CharacterTokenizer:
    def __call__(self, text, **_kwargs):
        return {"input_ids": list(text)}


def test_section_chunks_keep_heading_context():
    tokenizer = CharacterTokenizer()
    content = """
# 故障码手册

## 压力系统

E101 表示压力传感器信号异常。

## 温度系统

E103 表示电机温度过高。环境温度超过 40 摄氏度时降低运行时间。
""".strip()

    chunks = split_document_content(
        content,
        document_title="X200-A 故障码手册",
        tokenizer=tokenizer,
    )

    assert len(chunks) == 2
    assert chunks[0].section_path.endswith("压力系统")
    assert chunks[1].section_path.endswith("温度系统")
    assert all(
        "[文档：X200-A 故障码手册]" in chunk.text
        for chunk in chunks
    )
    assert all(
        "[章节：" in chunk.text
        for chunk in chunks
    )
    assert all(
        count_tokens(tokenizer, chunk.text) <= 400
        for chunk in chunks
    )


def test_plain_text_falls_back_to_document_section():
    chunks = split_document_content(
        "普通技术资料正文。",
        document_title="manual.txt",
        tokenizer=CharacterTokenizer(),
    )

    assert len(chunks) == 1
    assert chunks[0].section_path == "文档说明"
