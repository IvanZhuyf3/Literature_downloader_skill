---
name: paper-at-home
description: Download academic paper PDFs by URL or DOI. Use when the user wants to download a research paper, fetch a PDF from a publisher site, or batch download papers. Triggers include "download this paper", "get PDF", "fetch paper", "download article", or providing a DOI/publisher URL. 下载论文、获取PDF、抓取论文、批量下载论文时也应触发。
allowed-tools: Bash(uv:*), Bash(python:*)
hidden: true
---

# 规则

- 把当前 `SKILL.md` 所在目录视为 `<skill-base>`。所有本地资源（`references/`、`publisher/`、`config.yaml`）从这里解析，不依赖调用方工作目录。
- **Chromium 启动有两种方式**（main.py 会自动处理）：
  - **已手动启动**（推荐，有机构登录状态）：用户用 `start_browser.bat` 或手动加 `--remote-debugging-port=9222` 启动，已登录机构账号。main.py 直接 CDP 连接。
  - **自动启动**（fallback）：如果 main.py 连接失败，会自动调用 `launch_browser()` 启动 Chromium。但自动启动使用独立临时 profile，**没有机构登录状态**，访问需要订阅的论文会失败。
  - 实际行为：main.py 先尝试 connect()，失败则自动 launch + 轮询重连（最多 15 秒）。加 `--launch-browser` 参数可显式要求启动（但若浏览器已在运行会拒绝）。
- Elsevier 论文额外依赖 Foxit Reader（Print to PDF 虚拟打印机），下载 Elsevier 前确认已安装。
- Python 依赖：`playwright`, `pyautogui`, `requests`, `pyyaml`, `rich`。首次使用运行 `<skill-base>/setup.bat`。
- 所有下载命令都通过 `python "<skill-base>/main.py"` 执行。Windows 环境下用 `py -3` 或 `python`。
- 执行下载命令时，设置 `PYTHONIOENCODING=utf-8` 避免 Windows GBK 编码问题。
- 支持的出版商由 `<skill-base>/url_parser.py` 的 `PUBLISHER_PATTERNS` 自动匹配。如果 URL 匹配不到任何出版商，提示用户该出版商尚未支持，并询问是否需要添加（走 Step 2c）。
- 下载失败时，不要盲目重试。先根据错误信息判断是运行时问题还是出版商适配器问题，再决定走排查路径还是添加路径。

# 工作流程

## Step 1：判定任务类型

根据用户请求判断走哪条路径：

| 用户意图 | 路径 |
|---------|------|
| 下载论文（提供 URL/DOI）、批量下载 | Step 2a：执行下载 |
| 下载失败、报错、找不到按钮 | Step 2b：排查修复 |
| 支持新出版商、URL 不认识 | Step 2c：添加出版商 |

如果意图不明确（如"这个怎么下载不了"），优先走排查路径，不要直接重跑下载。

## Step 2a：执行下载

1. **单篇下载**：
   ```bash
   set PYTHONIOENCODING=utf-8 && python "<skill-base>/main.py" "URL或DOI"
   ```
   如果需要自动启动 Chromium：加 `--launch-browser`（注意：临时 profile 无登录状态）。
2. **批量下载**：先准备 URL 列表文件（每行一个 URL 或 DOI），然后：
   ```bash
   set PYTHONIOENCODING=utf-8 && python "<skill-base>/main.py" --input urls.txt
   ```
3. **指定输出目录**：加 `--output <目录>`。
4. **调试模式**：加 `--debug` 查看详细日志。
5. 下载完成后确认：文件存在、大小 > 100KB、是有效 PDF（`%PDF` 头）。

## Step 2b：排查修复

1. 先用 `--debug` 重跑一次，确认失败阶段：
   ```bash
   set PYTHONIOENCODING=utf-8 && python "<skill-base>/main.py" "<失败URL>" --no-warmup --debug
   ```
2. 根据错误阶段判断：
   - 运行时错误（超时、导航失败）→ 检查 Chrome 是否启动、网络是否正常
   - 出版商页面结构变化（找不到下载按钮、fetch 返回 HTML）→ 读 `<skill-base>/references/maintain.md` 流程 A
3. 深度调试需要理解代码机制时，读 `<skill-base>/references/architecture.md`。
4. 某个具体 publisher 出 bug 时，读 `<skill-base>/publisher/<name>.py` 顶部 docstring。

## Step 2c：添加新出版商

1. 读 `<skill-base>/references/maintain.md` **流程 B**，按完整流程执行。
2. 核心原则：**必须用 Playwright CDP 探测页面**，不能只靠手动 DevTools，因为 bot detection 会改变 DOM。
3. 探测结果判断下载类型（简单型 / 多页型 / 跨域 CDN 型 / 打印型），选对应适配器模板。
4. 创建适配器后，在 `<skill-base>/main.py` 注册、在 `<skill-base>/url_parser.py` 添加 URL 模式。
5. 用真实 Chrome 测试：出版商识别、页面加载、metadata 提取、PDF 下载成功。
6. 更新文档：`publisher/<name>.py` docstring、`references/architecture.md` 出版商详解。

# 索引

- 上下文恢复时先确认当前在哪个 Step（2a / 2b / 2c），再读对应材料。
- 维护流程（修复 + 添加出版商）：`<skill-base>/references/maintain.md`
- 架构、核心机制、适配器详解：`<skill-base>/references/architecture.md`
- 某个出版商的选择器和踩坑记录：`<skill-base>/publisher/<name>.py` 顶部 docstring
- 可调参数（Chromium 路径、端口、延迟、session 限制）：`<skill-base>/config.yaml`
