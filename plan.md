# Paper-at-Home: 学术论文自动下载工具 — 详细计划

## 1. 核心思路

**Playwright 定位 + 真实鼠标点击**，绕过出版商反爬检测：

```
用户已登录的真实Chromium ← Playwright通过CDP连接(只读DOM，不注入webdriver标记)
        ↓
定位下载按钮 → 获取屏幕坐标
        ↓
pyautogui / AHK 执行真实鼠标移动+点击（绕过所有自动化检测）
        ↓
监控下载完成 → 整理文件
```

### 为什么这个组合有效

| 检测维度 | Playwright标准模式 | 本方案(Playwright+真实点击) |
|---------|-------------------|--------------------------|
| navigator.webdriver | `true` ❌ | `false` ✅ (连接已有Chrome) |
| TLS指纹 | 有特征 | 真实Chrome指纹 ✅ |
| 鼠标轨迹 | 合成事件 | 物理级OS输入 ✅ |
| CDP暴露 | 完全暴露 | 连接已有Chrome，检测难度大 ✅ |
| 行为特征 | 固定间隔 | 可模拟人类随机延迟 ✅ |

---

## 2. 技术选型

### 方案A（推荐）: Python + Playwright CDP + pyautogui

- **单一语言(Python)**，开发维护简单
- `pyautogui` 用Windows API做真实鼠标/键盘操作，效果等同AHK
- Playwright 的 `connect_over_cdp()` 连接用户已打开的Chrome，**不启动新浏览器**
- 无跨进程通信开销

### 方案B（备选）: Python + Playwright CDP + AHK

- Python负责逻辑和DOM解析，调用AHK执行点击
- 通过命令行参数或文件传递坐标
- AHK在Windows鼠标模拟上更成熟（支持更多高级特性）
- 但增加了进程间通信复杂度

### 结论：先用方案A，如果pyautogui遇到兼容性问题再切换到方案B

---

## 3. 系统架构

```
paper_at_home/
├── main.py                    # 入口，CLI interface
├── config.yaml                # 配置文件（延迟参数、路径、出版商选择器等）
├── chromium_helper.py         # Chromium启动/连接管理
├── publisher/                 # 出版商适配器
│   ├── base.py               # 抽象基类
│   ├── elsevier.py           # ScienceDirect
│   ├── springer.py           # Springer / Nature
│   ├── wiley.py              # Wiley Online Library
│   ├── ieee.py               # IEEE Xplore
│   ├── acm.py                # ACM Digital Library
│   └── generic.py            # 通用回退（CSS选择器猜测）
├── click_engine.py           # 真实鼠标点击引擎 (pyautogui)
├── download_monitor.py       # 下载状态监控
├── rate_limiter.py           # 速率控制 + 人类行为模拟
├── file_organizer.py         # 下载文件整理（重命名、分类）
├── url_parser.py             # URL/DOI 解析，出版商自动识别
├── run.bat                   # 一键启动脚本
├── requirements.txt
└── tests/
    ├── test_publisher_detection.py
    └── test_click_engine.py
```

---

## 4. 核心模块设计

### 4.1 Chromium 连接管理 (`chromium_helper.py`)

```python
# 关键：不启动新浏览器，连接用户已有的Chromium
# 用户需要先启动：chrome.exe --remote-debugging-port=9222
# 或者用我们的辅助脚本启动

from playwright.sync_api import sync_playwright

def connect_to_chrome(cdp_url="http://localhost:9222"):
    """连接到已运行的Chromium，不污染navigator.webdriver"""
    pw = sync_playwright().start()
    browser = pw.chromium.connect_over_cdp(cdp_url)
    return pw, browser
```

**前置条件**：用户需手动登录机构账号/VPN，确保Chromium已认证。

### 4.2 出版商适配器 (`publisher/base.py`)

每个出版商一个适配器，核心接口：

```python
class PublisherAdapter(ABC):
    @abstractmethod
    def detect(self, url: str) -> bool:
        """判断URL是否属于该出版商"""

    @abstractmethod
    def find_download_button(self, page) -> ElementInfo | None:
        """定位下载按钮，返回元素信息（选择器+坐标）"""

    @abstractmethod
    def handle_post_click(self, page) -> bool:
        """处理点击后的弹窗/重定向/预览页"""

    @abstractmethod
    def get_paper_metadata(self, page) -> PaperInfo:
        """提取论文标题、作者、年份等元数据"""
```

**各出版商特殊处理**：

| 出版商 | 下载按钮特征 | 特殊处理 |
|--------|------------|---------|
| Elsevier/ScienceDirect | "Download PDF" button, 可能有多个选项 | 需选择"Download full-issue PDF" vs 单篇 |
| Springer | "Download PDF" link | 直链，相对简单 |
| Wiley | "PDF" button → 可能有弹窗 | 需处理Wiley的下载弹窗 |
| IEEE | "Download" → 多选项(HTML/PDF) | 需选择PDF格式 |
| ACM | "Download" → format选择 | 类似IEEE |
| 通用回退 | 搜索含"PDF"/"Download"的按钮/链接 | 截图+坐标定位兜底 |

### 4.3 真实点击引擎 (`click_engine.py`)

```python
import pyautogui
import random
import time
import numpy as np

class HumanLikeClicker:
    """模拟人类鼠标行为的点击引擎"""

    def human_move_to(self, x: int, y: int):
        """贝塞尔曲线移动鼠标，模拟人类轨迹"""
        # 起点：当前鼠标位置
        # 终点：(x, y) 加随机偏移 (±3px)
        # 控制点：随机生成1-2个
        # 速度：300-800ms，带加速-减速曲线
        # 移动过程中加入微小抖动
        ...

    def click(self, x: int, y: int):
        """完整的人类式点击流程"""
        # 1. 随机延迟 200-500ms
        # 2. 人类轨迹移动到目标坐标
        # 3. 到达后随机暂停 50-150ms
        # 4. 按下鼠标 (随机延迟 30-80ms 后松开)
        # 5. 点击后随机暂停 100-300ms
        ...

    def scroll_like_human(self, amount: int):
        """模拟人类滚动：不均匀、有停顿"""
        ...
```

### 4.4 下载监控 (`download_monitor.py`)

通过CDP的`Browser.downloadProgress`事件监控下载：

```python
def wait_for_download(page, timeout=60):
    """等待下载完成，返回文件路径"""
    # 监听CDP下载事件
    # 处理各种情况：
    #   - 直接下载PDF
    #   - 跳转到PDF预览页（需Ctrl+S保存）
    #   - 打开新标签页显示PDF
    # 超时处理 + 截图保存用于调试
    ...
```

### 4.5 速率控制 (`rate_limiter.py`)

```python
class RateLimiter:
    """模拟人类浏览行为"""

    def wait_between_papers(self):
        """论文间等待：正态分布 N(8s, 3s)，截断到 [3, 20]s"""

    def simulate_reading(self, page):
        """模拟阅读行为：
        - 随机滚动 2-5 次
        - 选中一些文字
        - 偶尔切换标签页再切回
        """

    def check_session_limit(self, count: int) -> bool:
        """单session超过15-20篇后建议重启浏览器"""
```

### 4.6 URL解析 (`url_parser.py`)

```python
def detect_publisher(url: str) -> str:
    """从URL自动识别出版商"""
    patterns = {
        'elsevier': r'sciencedirect\.com',
        'springer': r'springer\.com|link\.springer\.com|nature\.com',
        'wiley': r'onlinelibrary\.wiley\.com',
        'ieee': r'ieeexplore\.ieee\.org',
        'acm': r'dl\.acm\.org',
    }

def resolve_doi(doi: str) -> str:
    """DOI → 实际URL（通过 doi.org 重定向）"""
```

---

## 5. 完整工作流

```
[启动阶段]
1. 用户手动启动Chromium并登录机构账号
2. 用户启动Chromium时带 --remote-debugging-port=9222
3. 运行 paper_at_home，输入论文URL/DOI列表

[单篇论文处理流程]
4. url_parser 解析URL → 识别出版商
5. 匹配对应的 PublisherAdapter
6. Playwright CDP 连接Chrome → 导航到论文页面
7. 等待页面加载完成（networkidle + 特定元素出现）
8. rate_limiter 模拟阅读行为（随机滚动、停顿）
9. PublisherAdapter.find_download_button() 定位下载按钮
   → 返回按钮的屏幕坐标 (x, y)
10. click_engine.human_move_to(x, y) → click()
11. PublisherAdapter.handle_post_click() 处理后续弹窗/重定向
12. download_monitor 等待下载完成
13. file_organizer 重命名并移动文件到目标目录
14. rate_limiter.wait_between_papers() 等待

[循环处理下一篇，直到队列清空]
```

---

## 6. 运行环境配置

### 6.1 Chromium 路径

```
"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
```

启动命令（已内置于 `start_browser.bat`）：
```
chrome.exe --remote-debugging-port=9222 --user-data-dir="%LOCALAPPDATA%\Google\Chrome\User Data"
```

### 6.2 Access 说明

服务运行在有 access 的 PC 上。如果因为无 access 被阻止，正常返回 "Access Denied" 结果即可，不需要特殊处理。

### 6.3 下载目录

```
C:\Users\IvanZhuyf\Downloads\temp
```

### 6.4 速率策略

**稳定性优先**，每 5 分钟完成一篇即可。延迟参数：
- 论文间延迟：60-180 秒（正态分布截断）
- 模拟阅读时间：15-45 秒
- 点击前延迟：5-15 秒
- 单 session 上限：20 篇

### 6.5 暖场页面

启动后先打开 Wikipedia 随机页面，有一定伪装效果。已集成到 `chromium_helper.py`，可通过 `--no-warmup` 跳过。

### 6.6 截图调试

使用 Playwright 内置 `page.screenshot()`，保存到 `debug_screenshots/` 目录。无需额外技术栈。

---

## 7. 实施计划（分阶段）

### Phase 1: MVP — ACS + Optica + AAAS + NPG + Springer + AIP ✅ 已完成并测试

**目标**：能自动下载 ACS、Optica、AAAS、NPG、Springer 和 AIP 的论文

| 任务 | 状态 | 说明 |
|------|------|------|
| 1.1 项目骨架 | ✅ | 目录结构、global install 依赖 |
| 1.2 Chromium连接 | ✅ | `connect_over_cdp` 连接已有Chromium |
| 1.3 URL解析 | ✅ | 识别出版商（6家），DOI解析 |
| 1.4 ACS适配器 | ✅ | 直链 fetch 下载，4383.8 KB 测试通过 |
| 1.5 Optica适配器 | ✅ | JS挑战 + pdfKey构造直链，2635.1 KB 测试通过 |
| 1.6 AAAS适配器 | ✅ | 直链 fetch 下载，6967.2 KB 测试通过 |
| 1.7 NPG适配器 | ✅ | 直链 fetch 下载，4178.7 KB 测试通过 |
| 1.8 Springer适配器 | ✅ | 直链 fetch 下载，3739.9 KB 测试通过 |
| 1.9 AIP适配器 | ✅ | CDN 跨域重定向，10236.0 KB 测试通过 |
| 1.10 下载引擎 | ✅ | `page.evaluate(fetch())` — 唯一可行方案 |
| 1.11 CLI | ✅ | 单篇/批量、DOI支持、debug截图 |
| 1.12 导航容错 | ✅ | 残留标签页失败时自动新开标签页重试 |

**技术方案迭代（6次才找到可行方案）：**

| 尝试 | 方案 | 失败原因 |
|------|------|---------|
| 1 | pyautogui 物理点击 | `target="_blank"` 弹窗拦截 |
| 2 | requests + cookie | Python TLS 指纹 → 403 |
| 3 | `page.goto()` + response.body() | Chrome PDF 查看器劫持 |
| 4 | `route.fetch()` | TLS 指纹 → 403 |
| 5 | CDP Network.getResponseBody | 同样被 PDF 查看器拦截 |
| **6** | **`page.evaluate(fetch())`** | **✅ 成功** |

### Phase 2: 多出版商 + 鲁棒性 — 预计3-4天

| 任务 | 说明 |
|------|------|
| 2.1 Springer适配器 | Springer / Nature |
| 2.2 Wiley适配器 | Wiley Online Library |
| 2.3 IEEE适配器 | IEEE Xplore |
| 2.4 通用适配器 | 通用CSS选择器 + 按钮文本匹配兜底 |
| 2.5 人类行为模拟 | 贝塞尔曲线、随机滚动、随机延迟 |
| 2.6 错误恢复 | 失败截图、超时重试、跳过并记录 |
| 2.7 文件整理 | 按元数据重命名，按出版商分类存放 |

### Phase 3: 批量处理 + 可靠性 — 预计2-3天

| 任务 | 说明 |
|------|------|
| 3.1 批量输入 | 支持从文件读取URL/DOI列表 |
| 3.2 进度追踪 | 断点续传，记录已下载/失败/跳过 |
| 3.3 速率控制 | 正态分布延迟、session限制、自动提醒 |
| 3.4 配置系统 | YAML配置文件，可调延迟/选择器等参数 |
| 3.5 日志系统 | 详细日志 + 简洁控制台输出 |

### Phase 4: 优化 + 可选特性 — 按需

| 任务 | 说明 |
|------|------|
| 4.1 ACM适配器 | ACM Digital Library |
| 4.2 DOI批量导入 | 从Zotero/Mendeley导出DOI列表 |
| 4.3 GUI界面 | 简单的Tkinter/PySide界面（可选） |
| 4.4 headless回退 | 对于不需要真实点击的出版商，纯CDP下载 |
| 4.5 多机并行 | 如果需要大量下载，支持多台机器分担 |

---

## 8. 风险和应对

| 风险 | 概率 | 影响 | 应对措施 |
|------|------|------|---------|
| pyautogui在4K屏坐标不准 | 中 | 高 | 支持手动校准缩放比例；或切换到AHK方案 |
| 页面结构频繁变动 | 高 | 中 | 选择器配置化，失败时自动截图便于调试更新 |
| Chrome更新导致CDP变化 | 低 | 高 | 锁定Chrome版本，测试后再更新 |
| 机构VPN断开 | 中 | 中 | 下载前检测页面是否仍在认证状态 |
| Cloudflare高级检测 | 低 | 高 | 更长延迟、更少session、必要时手动介入 |
| 下载弹窗类型多样 | 中 | 中 | 逐个出版商测试，按类型分处理器 |

---

## 9. 依赖

```
# requirements.txt
playwright>=1.40.0        # CDP连接 + DOM解析
pyautogui>=0.9.54         # 真实鼠标/键盘操作
pyyaml>=6.0              # 配置文件
numpy>=1.24              # 贝塞尔曲线计算
rich>=13.0               # 控制台美化输出
Pillow>=10.0             # 截图处理
requests>=2.31           # DOI解析
```

Playwright还需单独安装浏览器：`playwright install chromium`（仅用于CDP连接，不需要启动新浏览器）

---

## 10. 使用示例（预期）

```bash
# 启动Chromium（带调试端口）
start_browser.bat

# 下载单篇（ACS）
run.bat "https://pubs.acs.org/doi/10.1021/acs.jmedchem.4c01234"

# 使用DOI
run.bat "10.1021/acs.jmedchem.4c01234"

# 从文件批量下载
run.bat --input papers.txt --output ./downloaded/
```
