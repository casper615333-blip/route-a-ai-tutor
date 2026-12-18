---
name: research
description: 由自建 MCP 伺服器檢索課程評分知識庫，回答時保留來源。
---
# Research Worker
- 只使用本機 rubric.json 知識庫。
- 使用向量相似度挑選文字片段；分數過低時拒絕猜測。
- 答案引用必須包含知識庫 ID、原始文件段落及相似度。
- 改進版讀取以下同義詞規則；基準版停用同義詞。
