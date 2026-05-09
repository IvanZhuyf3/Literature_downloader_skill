# Paper-at-Home

学术论文 PDF 自动下载工具。通过 Playwright CDP 连接本地 Chromium 浏览器，利用已有的机构登录状态下载论文全文。

## 支持的出版商（23 家）

| 出版商 | 域名示例 |
|--------|---------|
| AAAS (Science) | science.org |
| ACS Publications | pubs.acs.org |
| AIP (Silverchair) | pubs.aip.org |
| Annual Reviews | annualreviews.org |
| APS (Physical Review) | journals.aps.org |
| BMJ | bmj.com |
| eLife | elifesciences.org |
| Elsevier (ScienceDirect) | sciencedirect.com |
| Frontiers | frontiersin.org |
| IEEE | ieeexplore.ieee.org |
| IOP Publishing | iopscience.iop.org |
| MDPI | mdpi.com |
| Nature Publishing Group | nature.com |
| Optica (OSA) | opg.optica.org |
| PNAS | pnas.org |
| Royal Society | royalsocietypublishing.org |
| RSC (Royal Society of Chemistry) | pubs.rsc.org |
| SPIE | spiedigitallibrary.org |
| Springer / SpringerLink | springer.com, link.springer.com |
| Taylor & Francis | tandfonline.com |
| Wiley | onlinelibrary.wiley.com |

## 原理

1. 通过 CDP 协议连接已运行的 Chromium 浏览器（需要你用机构账号登录过）
2. 导航到论文页面，模拟人类行为（阅读延迟、鼠标移动、真实点击）
3. 提取 PDF 下载链接，用浏览器真实 Cookie 下载文件

因为使用的是你自己的浏览器 session，所以只要你在校园网/VPN 下能下载的论文，这个工具都能下。

## 前置要求

- Windows（目前仅支持 Windows）
- Chromium 内核浏览器（Chrome / Edge / Brave 等）
- Python 3.8+
- Elsevier 论文额外需要 Foxit Reader（Print to PDF 虚拟打印机）

## 安装

```powershell
# 安装 Python 依赖（全局安装，不需要虚拟环境）
pip install -r requirements.txt

# 安装 Playwright 浏览器
playwright install chromium

# 或直接运行 setup.bat（一键安装）
setup.bat
```

## 使用方法

### 1. 启动浏览器（推荐）

先手动启动带调试端口的浏览器，并登录你的机构账号：

```powershell
# 双击运行，或命令行启动
start_browser.bat
```

也可以手动启动：

```powershell
# Edge 示例
"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" --remote-debugging-port=9222
```

### 2. 下载论文

```powershell
# 单篇下载
set PYTHONIOENCODING=utf-8 && python main.py "https://www.nature.com/articles/s41586-024-07386-0"

# 通过 DOI 下载
set PYTHONIOENCODING=utf-8 && python main.py "10.1038/s41586-024-07386-0"

# 批量下载（每行一个 URL 或 DOI）
set PYTHONIOENCODING=utf-8 && python main.py --input urls.txt

# 指定输出目录
set PYTHONIOENCODING=utf-8 && python main.py "URL" --output "D:\Papers"

# 调试模式
set PYTHONIOENCODING=utf-8 && python main.py "URL" --debug

# 让工具自动启动浏览器（临时 profile，无登录状态）
set PYTHONIOENCODING=utf-8 && python main.py "URL" --launch-browser
```

## 配置

编辑 `config.yaml` 可调整：

- **浏览器路径**：`chrome.chrome_path` 和 `chrome.user_data_dir`
- **下载超时**：`download.timeout`
- **速率控制**：论文间延迟、阅读模拟时间、session 下载上限
- **调试选项**：自动截图、截图保存目录

## 项目结构

```
├── main.py              # 入口文件，CLI 接口 + 工作流
├── url_parser.py        # URL/DOI 解析，出版商识别
├── chromium_helper.py   # CDP 连接与浏览器管理
├── click_engine.py      # 模拟人类鼠标/键盘操作
├── download_monitor.py  # 下载进度监控
├── rate_limiter.py      # 速率限制
├── config.yaml          # 运行配置
├── publisher/           # 出版商适配器（每家一个 .py）
│   ├── base.py          # 适配器基类
│   ├── springer.py      # Springer 适配器
│   ├── elsevier.py      # Elsevier 适配器
│   └── ...
├── references/          # 开发文档
│   ├── architecture.md  # 架构详解
│   └── maintain.md      # 维护流程（修复/添加出版商）
├── debug/               # 调试脚本
└── SKILL.md             # OpenCode Skill 入口
```

## 添加新出版商

详见 `references/maintain.md` 流程 B。核心步骤：

1. 用 Playwright CDP 探测页面结构
2. 判断下载类型（简单型 / 多页型 / 跨域 CDN 型 / 打印型）
3. 创建适配器文件 `publisher/<name>.py`
4. 在 `main.py` 注册、`url_parser.py` 添加 URL 模式
5. 测试并更新文档

## 作为 OpenCode Skill 使用

本工具同时是一个 OpenCode Skill，安装后可通过 AI agent 自动调用。详见 `SKILL.md`。

## 许可证

MIT
