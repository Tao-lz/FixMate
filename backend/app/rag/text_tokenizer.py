import re

import jieba


jieba.setLogLevel(20)

TOKEN_PATTERN = re.compile(
    r"[A-Za-z][A-Za-z0-9._/-]*"
    r"|\d+(?:\.\d+)?(?:MPa|V|L/min|小时|个月|摄氏度)?"
    r"|[\u4e00-\u9fff]+"
)


def tokenize_for_bm25(text: str) -> list[str]:
    tokens: list[str] = []

    for part in TOKEN_PATTERN.findall(text):
        if re.search(r"[\u4e00-\u9fff]", part):
            words = jieba.lcut(part)
            tokens.extend(
                word.strip().lower()
                for word in words
                if word.strip()
            )
        else:
            tokens.append(part.strip().lower())

    return tokens
