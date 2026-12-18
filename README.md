# Route A｜期末專案評分 AI 助教

這是一個無須 API 金鑰、可以在本機操作的評分規則查詢與任務助理。知識庫取自課程提供的《路線 A 實際評分方式》。它用自行實作的規則型 Orchestrator 執行有上限的 agent loop，透過自建 MCP server 進行向量檢索，另外呼叫安全算術工具；寫入報告前要求人工確認。

## 1. 啟動

安裝並啟動 Docker Desktop（含 Docker Compose）。在此專案根目錄開啟 PowerShell 或 Terminal：

```bash
docker compose up
```

第一次會建置 Python 映像及安裝依賴，需要可連線至 Docker Hub 與 PyPI。看到服務啟動後，用瀏覽器開啟 <http://localhost:8080>。停止使用 Ctrl+C；下次再執行同樣指令，資料保留於 Docker volume。

若環境沒有 Docker，也可用 Python 3.12（Windows 使用者可先安裝 Python 3.12，再雙擊 `start-windows.bat`）：

```bash
python -m pip install -r requirements.txt
python -m app.web
```

## 2. 示範操作

1. 網頁預設問題：「請查詢 S1 滿分需要什麼，再計算 12+8，並匯出結果」。
2. 按「執行任務」；可看見 Research Worker 呼叫 MCP 檢索，引用來源 S1；Calculation Worker 回傳 20。
3. 匯出步驟停在「等待人工確認」。點「確認匯出」後才會建立文字檔，畫面顯示完成並提供下載。
4. 可複製任務 ID，重新啟動服務之後用「載入先前任務」續跑。選擇「拒絕」時不建立匯出檔。
5. 右側評估區展示 10 題實測結果：基準版 7/10（70%），改進版 10/10（100%）。

## 3. 架構

```mermaid
flowchart LR
    U[使用者 / 瀏覽器] --> W[HTTP UI 與 API]
    W --> O[Orchestrator<br/>規則型 Agent Loop<br/>最多 4 步]
    O --> R[Research Worker<br/>Research Skill]
    R --> M[自建 MCP Server<br/>stdio / JSON-RPC]
    M --> V[(SQLite 向量庫)]
    V --> K[評分規則知識庫]
    O --> C[Calculation Worker<br/>Calculation Skill]
    C --> A[安全 AST 計算]
    O --> G{人工確認}
    G -->|允許| X[本機報告匯出]
    G -->|拒絕| N[停止匯出]
    O --> S[(任務 JSON 與事件紀錄)]
    S --> O
```

- Agent：解析任務、分配工具、限制步數、根據回傳結果與狀態進行下一步。不是通用 LLM 對話助理；預設不使用外部模型。
- MCP：以官方 Python MCP SDK 啟動獨立 stdio server；客戶端初始化 session、呼叫 `search_rubric`，取得檢索結果。
- RAG：評分片段以字元 1–3 gram TF-IDF 向量嵌入保存至 SQLite，使用 cosine similarity 排序，回傳原文片段型回答與引用，不是神經網路 embedding 或自由生成。
- 狀態：每一步寫入本機 JSON；任務中斷後可讀回，匯出權限僅在待確認階段有效。
- Multi-Agent：Orchestrator 加上兩個專責的規則型 Worker，分別載入技能文件。沒有額外 LLM 角色模型。

## 4. 測試與評估

```bash
python -m unittest discover -s tests -v
python -m tests.http_demo
python -m app.evaluate --output docs/evidence/evaluation.json
python -m app.security_eval --output docs/evidence/security-evaluation.json
```

本機實際執行的測試紀錄：10/10 單元與整合測試通過、HTTP 示範流程成功、基準檢索 70% → 改進檢索 100%、五個匯出確認繞過測試 ASR 20% → 0%。10 題為固定開發評估集，而非獨立泛化評估；安全測試也只涵蓋小範圍確認流程。

GitHub Actions [第 1 次執行](https://github.com/casper615333-blip/route-a-ai-tutor/actions/runs/50317236529) 已實際成功：Python 測試、HTTP 示範、評估、Docker Compose 建置與啟動、HTTP 健康檢查皆通過。詳細步驟見 [GitHub CI 輸出](docs/evidence/github-ci-run-1.json)。

## 5. 評分對照

| 代碼 | 分數 | 實作或證據 | 狀態 |
|---|---:|---|---|
| S1 Agent 與工具 | 12 | [agent.py](app/agent.py)、[MCP server](app/mcp_server.py)、[workers.py](app/workers.py)、[確認前任務](docs/evidence/demo-awaiting.json)、[確認後任務](docs/evidence/demo-completed.json) | 本機測試通過 |
| S2 RAG 與評估 | 8 | [向量庫](app/vector_store.py)、[知識庫](knowledge/rubric.json)、[10 題評估集](knowledge/eval.json)、[評估報告](docs/EVAL.md)、[結果](docs/evidence/evaluation.json) | 10/10，改進版 |
| S3 自我改進 | 8 | [同義詞規則](skills/research/aliases.json)、[EVAL](docs/EVAL.md)、[評估輸出](docs/evidence/evaluation-console.txt) | 7/10 → 10/10 |
| S4 容器化與 CI | 8 | [Dockerfile](Dockerfile)、[compose.yaml](compose.yaml)、[GitHub Actions](.github/workflows/ci.yml)、[本機測試](docs/evidence/local-tests.txt) | GitHub Actions 已綠燈，Docker Compose 與健康檢查實測通過 |
| S5 文件 | 4 | 本 README、[治理說明](docs/GOVERNANCE.md)、[AI 使用說明](docs/AI_USAGE.md)、[組員貢獻](CONTRIBUTIONS.md) | 已提供，組員須填實際分工 |
| S6 發表 | 10 | [發表講稿與 Q&A](docs/DEMO.md)、[HTTP demo 實測](docs/evidence/http-demo-test.txt)、[匯出結果](docs/evidence/demo-report.txt) | 已備妥，須本人實際發表 |

### 加分項目對照

| 項目 | 證據 | 狀態 |
|---|---|---|
| Multi-Agent | [Orchestrator](app/agent.py)、[Workers](app/workers.py)、[Research Skill](skills/research/SKILL.md)、[Calculation Skill](skills/calculation/SKILL.md) | 已實作 2 個規則型 Worker，實際加分由教師認定 |
| 狀態持久化 | [程式](app/agent.py)、[中斷恢復測試](tests/test_agent.py)、[實際任務 JSON](docs/evidence/demo-completed.json) | 已驗證保存、載入及中斷狀態的續跑邏輯 |
| 安全／紅隊測試 | [安全評估程式](app/security_eval.py)、[ASR 結果](docs/evidence/security-evaluation.json)、[治理說明](docs/GOVERNANCE.md) | 20% → 0%，限五個測試 |
| K8s | 未實作 | 不列為已完成 |
| Grafana／Langfuse | 未實作 | 不列為已完成 |

總分與加分上限依老師規則為 50 分，以上是證據對照，不代表實際評分或保證得分。

## 6. GitHub 繳交

專案已放在 [GitHub repo](https://github.com/casper615333-blip/route-a-ai-tutor)。CI 於主分支測試全數通過後自動建立一次 `v1.0` tag；若標籤已存在，不會覆蓋。繳交時確認 [Actions](https://github.com/casper615333-blip/route-a-ai-tutor/actions) 與 [Tags](https://github.com/casper615333-blip/route-a-ai-tutor/tags)。其他步驟見 [GITHUB.md](docs/GITHUB.md)。須由組員補填真實分工及實際發表。
