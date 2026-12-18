# 本機實測證據
- local-tests.txt：10 項單元及 MCP/agent 整合測試真實輸出。
- evaluation.json、evaluation-console.txt：固定十題檢索評估真實結果（70% → 100%）。
- http-demo-test.txt：本機 HTTP 測試，包含真正 MCP 查詢、算術、匯出未授權 403、人工確認後 200 及任務狀態讀回。
- demo-awaiting.json、demo-completed.json、demo-report.txt：HTTP demo 實際匯出。
- security-evaluation.json、security-console.txt：小型確認流程紅隊測試 ASR 20% → 0%。

未包含 UI 真實瀏覽器截圖（建立環境缺少可用瀏覽器執行檔）、Docker Compose 成功截圖（未安裝 Docker）或 GitHub Actions 綠燈截圖（未登入 GitHub）。需在本人電腦及 GitHub 上完成後依課程要求補入。
