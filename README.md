# 🍺 神祕情報商酒館老闆娘 — HD-2D 像素角色實作專案

👉 **[點這裡玩互動展示首頁（GitHub Pages）](https://sean9527-learner.github.io/Game/)**  
🕯️ **[直接進入階段四：PixelCore × WebGL2 動態光影酒館](https://sean9527-learner.github.io/Game/stage4_tavern.html)**

![招牌丟杯飛出動態預覽](assets/characters/innkeeper/out/innkeeper_throw_combo_preview.gif)

## 專案特色

- **《歧路旅人》HD-2D 美術規格**：`64×64`（`studio_64`）2:1 等距斜向正面、暖深色選擇性描邊（Selout）、為 3D 暖燈光保留亮度動態範圍。
- **角色與飛行道具分離（Decoupled Projectile）**：
  - `Row 0 (y=0)`：4 幀待機呼吸（`64×64`）
  - `Row 1 (y=64)`：4 幀招牌丟杯（第 3 格空手釋放，`64×64`）
  - `Row 2 (y=128)`：6 幀獨立旋轉酒杯＋麥酒撞擊飛濺特效（`24×24`）
- **開箱即用遊戲素材**：
  - 整合精靈總表：`assets/characters/innkeeper/out/innkeeper_master_sheet.png`
  - 動畫與發射點設定檔：`assets/characters/innkeeper/out/innkeeper_master_sheet.json`
