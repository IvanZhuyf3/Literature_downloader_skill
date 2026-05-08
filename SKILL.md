---
name: paper-at-home
description: Download academic paper PDFs by URL or DOI. Use when the user wants to download a research paper, fetch a PDF from a publisher site, or batch download papers. Supports 22 publishers including ACS, Nature, Springer, Elsevier, IEEE, Science, Wiley, APS, and more. Triggers include "download this paper", "get PDF", "fetch paper", "download article", or providing a DOI/publisher URL.
allowed-tools: Bash(uv:*), Bash(python:*)
hidden: true
---

# Paper-at-Home

学术论文自动下载工具。通过 Playwright CDP 连接用户已登录的 Chromium 浏览器，自动下载学术论文 PDF。

## 前置条件

- Chromium 浏览器已启动（`--remote-debugging-port=9222`），已登录机构账号
- Foxit Reader（Print to PDF 虚拟打印机）已安装（Elsevier 需要）
- Python 依赖已安装：`playwright`, `pyautogui`, `requests`, `pyyaml`, `rich`

## 使用

```bash
# 下载单篇
python main.py "https://www.sciencedirect.com/science/article/pii/S0092867426003958"

# 用 DOI
python main.py "10.1021/acs.jmedchem.4c01234"

# 批量下载
python main.py --input urls.txt

# 指定输出目录
python main.py "URL" --output ./papers/
```

## 支持的出版商

| 出版商 | URL 模式 | 下载方式 |
|--------|---------|---------|
| ACS Publications | `pubs.acs.org` | fetch() 直链 |
| Optica Publishing | `opg.optica.org` | JS 挑战 + 直链构造 |
| AAAS / Science / SPJ | `science.org` (含 spj.science.org) | fetch() 直链 |
| Nature (NPG) | `nature.com` | fetch() 直链 |
| Springer | `link.springer.com` | fetch() 直链 |
| AIP | `pubs.aip.org` | CDN 跨域 fetch |
| Elsevier / ScienceDirect | `sciencedirect.com` | Ctrl+P 打印 |
| PNAS | `pnas.org` | fetch() 直链 |
| Wiley Online Library | `onlinelibrary.wiley.com` | epdf 页 pdfdirect 直链 |
| APS (Physical Review) | `journals.aps.org` | fetch() 直链 |
| Taylor & Francis | `tandfonline.com` | fetch() 直链 |
| RSC | `pubs.rsc.org` | fetch() 直链 |
| IOP (IOPscience) | `iopscience.iop.org` | fetch() 直链 |
| Annual Reviews | `annualreviews.org` | URL 构造 + fetch() 直链 |
| MDPI | `mdpi.com` | fetch() 直链 |
| Frontiers | `frontiersin.org` | fetch() 直链 |
| eLife | `elifesciences.org` | CDN 直链构造 + fetch() |
| Royal Society | `royalsocietypublishing.org` | Silverchair CDN 跨域 fetch |
| BMJ | `*.bmj.com` | fetch() 直链 |
| IEEE Xplore | `ieeexplore.ieee.org` | getPDF.jsp 构造 + fetch() |
| SPIE | `spiedigitallibrary.org` | citation_pdf_url + fetch() 直链 |

## 故障处理

如果下载失败，按以下层次排查：

1. **运行时错误**（超时、导航失败）→ 检查 Chrome 是否已启动、网络是否正常
2. **出版商页面结构变化**（找不到下载按钮）→ 阅读 `MAINTAIN.md` 中的修复流程
3. **需要添加新出版商** → 阅读 `MAINTAIN.md` 中的添加流程

## 文档层次

| 文件 | 读的时机 | 内容 |
|------|---------|------|
| `SKILL.md`（本文件） | 每次调用 | 用法、支持的出版商、故障入口 |
| `MAINTAIN.md` | 需要添加/修复 publisher 时 | 维护流程模板 |
| `ARCHITECTURE.md` | 需要理解代码结构或深度调试时 | 架构、核心机制、适配器详解 |
| `publisher/*.py` docstring | 某个具体 publisher 出 bug 时 | 选择器、特殊处理、踩坑记录 |

## 配置

编辑 `config.yaml`：
- Chromium 路径、CDP 端口
- 下载临时目录
- 延迟参数（模拟阅读时间、论文间延迟）
- Session 限制（默认 20 篇）
