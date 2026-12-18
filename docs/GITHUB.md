# GitHub 上傳與繳交操作

1. 登入自己的 GitHub，在 **New repository** 建立空的 repo（建議名稱 route-a-ai-tutor）。不要初始化 README、license 或 .gitignore，因為專案已包含。
2. 將 ZIP 解壓縮，在 route-a-ai-tutor 資料夾位置開啟 PowerShell。壓縮檔含已初始化並標記 v1.0 的 Git repo。
3. 若補填了真實組員貢獻或新增證據，先執行（替換為自己的姓名和 email）：

```powershell
git config user.name "你的姓名"
git config user.email "你的 GitHub email"
git add .
git commit -m "Complete contribution and evidence"
git tag -f v1.0
```

上述重建 v1.0 tag 僅用於首次上傳前的修訂；tag 上傳後不要直接覆蓋，應依老師的繳交規則處理。

4. 把下方 YOUR_ACCOUNT 換成自己的 GitHub 帳號：

```powershell
git remote add origin https://github.com/YOUR_ACCOUNT/route-a-ai-tutor.git
git push -u origin main
git push origin v1.0
```

如果出現登入視窗，依指示完成登入。不需把帳號密碼或 access token 提供給任何人。若 GitHub repo 設為 private，依教師要求邀請助教或老師。

5. 確認 GitHub 的 **Actions** 頁面出現 Route A CI，等測試與 Docker 驗證為綠燈。若失敗，查看日誌、修正問題，再與老師確認 tag 更新方式。
6. GitHub repo 的 Tags 頁面要能看到 v1.0。繳交老師要求的 repo 網址與 tag。

## 證據補充
在自己電腦完成 Docker 啟動，以及 Actions 綠燈後，保存真實截圖在 docs/evidence/。目前專案已含本機測試、HTTP demo、評估和安全測試的原始輸出；尚無真正的 Docker 與 GitHub Actions 成功截圖。不可使用假截圖。若要求 repo 中的 v1.0 tag 含 CI 截圖，請遵循教師允許的 tag 更新方式。
