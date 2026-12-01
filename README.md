# 《这家店今晚不关门》 open-tonight

竖屏单机叙事 + 轻经营游戏 demo。第一章《十二桌》：接手濒倒的县城饭店，第一晚保住十二桌寿宴。

- `index.html` — 构建产物（图片 base64 内联，单文件可直接部署）
- `src/index.html` — 源模板（含 `{{IMG*}}` 占位符）
- `assets/` — gpt-image-2 生成的三张场景图（原图 + 压缩版）
- `tools/` — 生图 / QC / 构建 / 中转站 chat 调用脚本
- `tests/` — puppeteer 全路径回归
- `docs/` — Sol 方案、Astra 审核与主编裁决

## 开发流程

多模型管线：GPT-6.2-Sol 写方案 → 主会话实现 → gpt-image-2 做图（gemini QC）→ GPT-6.2-Astra 审核 → 主编裁决合并。

```bash
# 重建（改 src 后）
python tools/build_html.py
# 回归（8 路径 + 存档 + reset）
node tests/test_paths.cjs
```

## 数值速查（v0.1.1）

期初 3,000；冷柜 800 / 承诺还 1,000；补货 700 / 招牌菜 400；欠薪 600 / 退款 360；散席：备菜成本 −1,600、收入 +4,800。
全路径期末现金 3,900–4,640，中途最低 900，任何强制付款可付。

## 部署

- 阿里云：`http://120.78.2.102:7880/open-tonight/`（nginx 已配 no-cache，微信可直接开）
- GitHub Pages：`https://qninth.github.io/open-tonight/`
