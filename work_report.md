# Work Report — Paper-at-Home Phase 1

## Task
Build an academic paper auto-download tool. Core approach: Playwright CDP + real mouse clicks to bypass publisher anti-bot detection. Start with ACS Publications.

## Context
- User has institutional access (Boston University) on the target PC
- Previous attempts with various crawl tools failed due to anti-bot measures
- User wants stability over speed (5 min/paper is fine)
- Environment: Windows, Python 3.14, Chrome 147

## Workflow

### 1. Planning & Design
- Created `plan.md` with full architecture, module design, risk analysis, phased implementation
- Key design decision: Playwright CDP connect (not launch) to preserve `navigator.webdriver = false`
- pyautogui selected over AHK for single-language simplicity (fallback to AHK if needed)

### 2. Project Skeleton
- Created directory structure, `config.yaml`, `requirements.txt`, `.bat` scripts
- All dependencies installed globally (no venv needed)
- Fixed `start_chrome.bat` quoting bug that prevented CDP port activation

### 3. Core Modules Implemented
| File | Purpose |
|------|---------|
| `chromium_helper.py` | CDP connection to existing Chromium |
| `click_engine.py` | Bezier curve mouse movement + screen coordinate translation |
| `publisher/base.py` | Abstract adapter with `find_download_url()` |
| `publisher/acs.py` | ACS Publications selector logic |
| `download_monitor.py` | PDF download via `page.evaluate(fetch())` |
| `rate_limiter.py` | Slow stable delays (60-180s between papers) |
| `url_parser.py` | DOI resolution + publisher detection |
| `main.py` | CLI entry + full workflow orchestration |

### 4. Critical Debugging — Download Method Iteration

This was the main challenge. Six approaches were tested:

| # | Approach | Result | Why |
|---|----------|--------|-----|
| 1 | pyautogui click PDF link | FAIL | `target="_blank"` blocked by Chrome popup blocker |
| 2 | `requests` + browser cookies | FAIL | Python TLS fingerprint → 403 |
| 3 | `page.goto()` + `response.body()` | FAIL | Chrome PDF viewer hijacks response, returns viewer HTML |
| 4 | `route.fetch()` interception | FAIL | Different TLS fingerprint → 403 |
| 5 | CDP `Network.getResponseBody` | FAIL | Same PDF viewer hijack |
| 6 | **`page.evaluate(fetch())`** | **SUCCESS** | JS fetch in page context = Chrome native TLS/Cookie, PDF viewer doesn't intercept |

**Final working mechanism:**
```
Article page → Playwright DOM query → extract PDF URL from <a> href
    → page.evaluate("fetch(url)") → returns raw PDF bytes via base64
    → Python saves to disk → rename by paper title
```

### 5. Successful Test
- URL: `https://pubs.acs.org/doi/10.1021/jacs.5c20245`
- Paper: "C–H Insertion Functionalization of Polyolefins..."
- Result: 4383.8 KB PDF downloaded and renamed ✓

### 6. Other Fixes
- Removed unused `numpy` and `Pillow` dependencies
- Fixed Windows GBK encoding errors (replaced ✓✗• with ASCII equivalents)
- ACS page `networkidle` timeout: made non-critical (ACS has heavy analytics)
- Screenshot on PDF viewer pages times out (non-critical, documented)

## Outputs
- `plan.md` — detailed project plan
- `AGENTS.md` — project knowledge doc (updated with final architecture)
- `main.py`, `chromium_helper.py`, `click_engine.py`, `download_monitor.py`, `rate_limiter.py`, `url_parser.py` — core modules
- `publisher/base.py`, `publisher/acs.py` — publisher adapter system
- `config.yaml` — centralized configuration
- `setup.bat`, `run.bat`, `start_browser.bat` — launch scripts
- `C:\Users\IvanZhuyf\Downloads\temp\` — downloaded PDF files

## Assessment
- **Completeness**: Phase 1 (ACS MVP) fully working
- **Confidence**: High — tested with real ACS paper, all edge cases documented
- **Key insight**: The `page.evaluate(fetch())` approach is the "secret sauce" — it should work for other publishers too since it uses Chrome's native network stack

## Pending Items
- Phase 2: Add more publishers (Springer, Wiley, IEEE, Elsevier)
- Large PDF files via base64 may have performance concerns (untested)
- Screenshot timeout on certain pages (non-blocking, documented)
- `click_engine.py` (pyautogui) is implemented but unused — kept for publishers that need physical clicks
