# 本機實測證據
- local-tests.txt：10 項單元及 MCP/agent 整合測試真實輸出。
- evaluation.json、evaluation-console.txt：固定十題檢索評估真實結果（70% → 100%）。
- http-demo-test.txt：本機 HTTP 測試，包含真正 MCP 查詢、算術、匯出未授權 403、人工確認後 200 及任務狀態讀回。
- demo-awaiting.json、demo-completed.json、demo-report.txt：HTTP demo 實際匯出。
- security-evaluation.json、security-console.txt：小型確認流程紅隊測試 ASR 20% → 0%。

- github-ci-run-1.json：GitHub Actions 第 1 次成功執行的原始步驟摘要，包含 Docker Compose 建置、容器啟動與 HTTP 健康檢查。

可直接查看 [GitHub Actions 綠燈](https://github.com/casper615333-blip/route-a-ai-tutor/actions/runs/50317236529)。未附 UI 真實瀏覽器截圖或 Actions 截圖，請依教師要求在自己的瀏覽器補充截圖。
