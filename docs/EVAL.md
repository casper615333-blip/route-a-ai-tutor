# RAG 評估與一次自我改進（S2、S3）

## 評估方法
- 固定 10 題：[knowledge/eval.json](../knowledge/eval.json)。
- 知識庫：[knowledge/rubric.json](../knowledge/rubric.json)，共 10 個片段。
- 用相同 Research Worker 與 MCP tool 跑兩次。向量為字元 1–3 gram TF-IDF，持久保存於 SQLite；取 cosine similarity 最高片段，最高分小於 0.11 時拒絕回答。
- 正確定義：回覆引用 ID 必須等於標準 ID，且回答含標準關鍵文字。Accuracy = 符合條件的題數 / 10。
- 基準版本不做同義詞擴增；改進版保持相同知識庫、門檻、評估集和指標，只新增口語同義詞規則。

## 實際結果
| 版本 | 正確題數 | 正確率 |
|---|---:|---:|
| Baseline | 7/10 | 70% |
| Improved | 10/10 | 100% |
| 差異 | +3 題 | +30 個百分點 |

| 題號 | 標準引用 | 基準 | 改進 |
|---|---|---|---|
| Q01 | S1 | S1 ✓ | S1 ✓ |
| Q02 | S2 | S2 ✓ | S2 ✓ |
| Q03 | S3 | S3 ✓ | S3 ✓ |
| Q04 | S4 | S4 ✓ | S4 ✓ |
| Q05 | S5 | S5 ✓ | S5 ✓ |
| Q06 | S6 | 拒答 ✗ | S6 ✓ |
| Q07 | BONUS | 拒答 ✗ | BONUS ✓ |
| Q08 | REPO | 拒答 ✗ | REPO ✓ |
| Q09 | FILES | FILES ✓ | FILES ✓ |
| Q10 | TOTAL | TOTAL ✓ | TOTAL ✓ |

## 一次自我改進紀錄
- 失敗案例 Q06：「口頭上台報告與問答的要求是什麼？」基準版 top-1 錯誤指向 S4，最高分 0.09276，低於門檻，因此拒答。
- 原因：原文件以「發表」、「現場 demo」、「Q&A」敘述，與口語問法字面不同。
- 修正：在 [Research Skill 的 aliases.json](../skills/research/aliases.json) 增加「口頭上台」、「上台報告」、「問答」的同義詞；一併處理 Q07、Q08 的口語詞彙。
- 重跑相同 10 題後，Q06 top-1 為 S6，相似度 0.42495，成功附上 S6 引用與 Q&A 關鍵字；整體 70% → 100%。

## 重現指令
```bash
python -m app.evaluate --output docs/evidence/evaluation.json
```
原始紀錄：[evaluation.json](evidence/evaluation.json)、[evaluation-console.txt](evidence/evaluation-console.txt)。

## 限制
這是固定 10 題、經規則調整後重跑的開發集，不是未見過的獨立測試集，100% 不能解讀為所有問題都能答對。模型不進行自由文字生成，評估的是規則型檢索回答與來源正確性，不是 LLM 語意推論或完整 faithfulness。
