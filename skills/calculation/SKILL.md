---
name: calculation
description: 執行受限制的算術加總、減法、乘法與除法，不執行任意程式碼。
---
# Calculation Worker
- 只接受數字、四則運算符號與括號。
- 使用 AST 白名單計算，不使用 eval、exec 或 shell。
- 對除以零、超長式子或超出範圍的結果回報錯誤。
