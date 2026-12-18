# Instructions for coding agents
- 專案目標：路線 A 評分助教，離線可運行；勿新增 API key 依賴。
- 保留可重現的自建 MCP stdio server、4 步上限、確認後才匯出。
- 所有可寫資料限制在 TUTOR_DATA_DIR，不允許任意路徑或 shell。
- 向量索引與回答只使用 knowledge/rubric.json；引用須保留 ID 與來源。
- 兩種檢索版本必須重跑完全相同的 knowledge/eval.json；不得修改結果證據以聲稱未執行的測試通過。
- 修改後執行 python -m unittest discover -s tests -v、python -m tests.http_demo 與 python -m app.evaluate。
- 新增工具需明確限定權限與人工確認規則；實際 CI 成功後更新 README 與證據。
