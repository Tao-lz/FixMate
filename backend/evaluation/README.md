# FixMate 售后检索评测

评测使用独立的 Chroma 集合和本地缓存目录，不读取、不修改业务知识库。

## 数据

- 语料：`fixtures/` 下的 8 份 X200-A 售后资料。
- 评测集：`datasets/x200_eval_v1.jsonl`，共 60 条。
- 类别：故障码、故障排查、维护 SOP、备件、安全、保修、多跳问题、无答案问题。
- 划分：根据样本 ID 的 SHA-256 稳定分为 70% 开发集和 30% 测试集。
- 分块：使用 BGE tokenizer，400 tokens、60 tokens 重叠，最多 14 个评测 chunk。

## 运行

从 `backend` 目录执行：

```powershell
.\venv\Scripts\python.exe -m evaluation.run_retrieval_eval
```

首次运行会构建评测向量库并生成：

```text
evaluation/results/dense_baseline.json
```

复用已构建的向量库：

```powershell
.\venv\Scripts\python.exe -m evaluation.run_retrieval_eval --keep-index
```

## 三种检索后端

开发集 Dense 基线：

```powershell
.\venv\Scripts\python.exe -m evaluation.run_retrieval_eval `
  --backend dense `
  --split dev `
  --output .\evaluation\results\dense_dev.json
```

开发集 BM25：

```powershell
.\venv\Scripts\python.exe -m evaluation.run_retrieval_eval `
  --backend bm25 `
  --split dev `
  --output .\evaluation\results\bm25_dev.json
```

开发集混合检索：

```powershell
.\venv\Scripts\python.exe -m evaluation.run_retrieval_eval `
  --backend hybrid `
  --split dev `
  --keep-index `
  --candidate-k 20 `
  --rrf-k 60 `
  --output .\evaluation\results\hybrid_rrf_dev.json
```

全量评测：

```powershell
.\venv\Scripts\python.exe -m evaluation.run_retrieval_eval `
  --backend dense `
  --split all `
  --output .\evaluation\results\dense_baseline.json

.\venv\Scripts\python.exe -m evaluation.run_retrieval_eval `
  --backend bm25 `
  --split all `
  --output .\evaluation\results\bm25_baseline.json

.\venv\Scripts\python.exe -m evaluation.run_retrieval_eval `
  --backend hybrid `
  --split all `
  --keep-index `
  --candidate-k 20 `
  --rrf-k 60 `
  --output .\evaluation\results\hybrid_rrf.json
```

使用开发集校准的 Dense 证据门控：

```powershell
.\venv\Scripts\python.exe -m evaluation.run_retrieval_eval `
  --backend hybrid `
  --split all `
  --keep-index `
  --candidate-k 20 `
  --rrf-k 60 `
  --dense-threshold 1.03 `
  --output .\evaluation\results\hybrid_rrf_gate.json
```

混合检索后接入 CrossEncoder Reranker：

```powershell
.\venv\Scripts\python.exe -m evaluation.run_retrieval_eval `
  --backend hybrid-rerank `
  --split dev `
  --keep-index `
  --candidate-k 20 `
  --rrf-k 60 `
  --rerank-candidate-k 20 `
  --output .\evaluation\results\hybrid_rerank_dev.json
```

如果模型已经手动下载，可以把 `--reranker-model` 设为本地模型目录：

```powershell
--reranker-model D:\models\bge-reranker-base
```

首次在线运行会下载 `BAAI/bge-reranker-base`。开发集确认排序和分数分布后，才使用 `--reranker-threshold` 进行拒答门控。

## 多轮追问评测

```powershell
.\venv\Scripts\python.exe -m evaluation.run_query_rewrite_eval
```

该脚本对比原始追问、历史拼接和 LLM 改写后的检索结果。当前实验显示 LLM 改写降低了排序指标，因此生产配置默认关闭查询改写。

## 端到端答案评测

```powershell
.\venv\Scripts\python.exe -m evaluation.run_answer_eval
```

该脚本使用 Hybrid Top-3 调用正式生成链路，统计关键事实覆盖、引用命中、引用精确率、无答案拒答率和 P95 延迟。

## 指标

- `Hit@1`：Top-1 是否命中任一标注文档。
- `Recall@3/5`：正确文档被召回的比例。
- `MRR@10`：第一个正确文档的倒数排名。
- `nDCG@10`：文档级排序质量。
- `P50/P95`：检索阶段单次查询延迟。
- 无答案问题上下文返回率：当前系统没有相关性阈值，因此任何非空知识库都会返回上下文。

后续混合检索必须使用同一份数据集、相同分块和相同评测脚本，才能进行可比的前后对比。
参数调整只使用开发集，最终效果以测试集和全量结果共同报告。

## Token-aware 重建业务向量库

先预检查：

```powershell
.\venv\Scripts\python.exe .\migrations\004_reindex_token_aware.py
```

确认后实际重建：

```powershell
.\venv\Scripts\python.exe .\migrations\004_reindex_token_aware.py --apply
```
