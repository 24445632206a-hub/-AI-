# AI 资讯收集器

一个每天抓取主流AI资讯RSS，并输出Markdown日报的小工具（默认将标题与摘要翻译为中文）。

## 安装

1. 安装 Python 3.9+。
2. 在项目目录执行依赖安装：
```bash
python -m pip install -r requirements.txt
```

## 使用

- 立即抓取并生成当日Markdown（默认中文翻译）：
```bash
python -m ai_news --days 1 --max-per-source 10 --output-dir ./outputs
```
- 关闭翻译，保留原文：
```bash
python -m ai_news --days 1 --no-translate --output-dir ./outputs
```
- 可编辑 `ai_news/sources.yaml` 增加/删除RSS源。

生成文件示例：`outputs/ai-news-YYYY-MM-DD.md`

## Windows 定时任务（每天自动生成）

1. 打开“任务计划程序”。
2. 创建基本任务 → 触发器选择“每天”，时间如 08:00。
3. 操作选择“启动程序”，程序或脚本填：
   - 程序/脚本：`powershell`
   - 添加参数：
```powershell
-NoProfile -ExecutionPolicy Bypass -Command "cd '$env:USERPROFILE\\Desktop\\小程序'; python -m pip install -r requirements.txt; python -m ai_news --days 1 --max-per-source 10 --output-dir .\\outputs"
```
4. 完成即可。到点会在 `outputs` 里生成当日Markdown。

## 常见问题

- 默认使用 `deep-translator` 的 Google 翻译。如网络环境限制，可关闭翻译或自备代理。
- Markdown 中摘要来自RSS的 `summary` 字段，简要去除 `<p>`/`<br>` 标签。
- 时区使用 `Asia/Shanghai`，可在 `render_markdown` 内修改。
