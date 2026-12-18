# 組員貢獻與分工

以下為三位組員的**規劃分工**。各組員應依實際完成情況核對、修正並補充執行結果，不將 AI 產出的程式聲稱為本人獨立完成。

| 組員姓名 | 規劃負責工作 | 相關檔案或證據 |
|---|---|---|
| 吳軒葦 | 專案統籌、確認老師評分要求、整理 GitHub 繳交資料與發表流程；本人已協助提供需求、建立 GitHub 儲存庫及確認公開上傳。 | [README.md](README.md)、[GitHub 繳交說明](docs/GITHUB.md)、[發表講稿](docs/DEMO.md) |
| 陳振家 | 負責理解並驗證 Agent、MCP Server 與算術工具運作，安排 Docker 啟動測試及現場 Demo 的操作流程。 | [Agent](app/agent.py)、[MCP Server](app/mcp_server.py)、[Docker Compose](compose.yaml)、[測試](tests/test_agent.py) |
| 陳柏語 | 負責理解並重跑 RAG 評估與自我改進，核對評估數據、治理說明及準備評估與安全部分的發表問答。 | [評估報告](docs/EVAL.md)、[評估集](knowledge/eval.json)、[治理說明](docs/GOVERNANCE.md)、[評估證據](docs/evidence/evaluation.json) |

## 共同工作

- 三位組員共同核對評分標準、閱讀程式、實際操作 Demo 並準備問答。
- 以上規劃不代表陳振家或陳柏語已完成上述實作或驗證；實際完成後應補充真實貢獻紀錄。
- AI 協助範圍與實測紀錄見 [docs/AI_USAGE.md](docs/AI_USAGE.md)。
