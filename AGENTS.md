# Paper-at-Home — 开发环境入口

> 本文件供 OpenCode 开发时使用。打包为 skill 后，agent 读 `SKILL.md` 入口。

## 文档导航

| 文件 | 什么时候看 |
|------|-----------|
| `SKILL.md` | 用法、支持的出版商、故障入口 |
| `references/maintain.md` | 添加/修复 publisher 时的流程模板 |
| `references/architecture.md` | 代码架构、核心机制、适配器详解 |

## 快速命令

```bash
# 测试单个 URL
set PYTHONIOENCODING=utf-8 && python main.py "URL" --no-warmup --debug

# 批量
set PYTHONIOENCODING=utf-8 && python main.py --input urls.txt --debug
```

## 开发约定

- 新建 publisher 适配器后，更新 `references/architecture.md` 和 `SKILL.md`
- 所有 Python 脚本前缀 `PYTHONIOENCODING=utf-8`（Windows GBK）
- 全局安装依赖，不建 venv

## Key Gotchas

- `--config` argparse default 必须是 `None`（不是 `"config.yaml"`）。`load_config()` 用 `path or default_path` 做回退，如果 default 是非空字符串会导致永远读 CWD 相对路径的 config 而非 `__file__` 同目录的 config。
- Windows Hyper-V 可能保留端口 9222。本机 config.yaml 使用 `cdp_url: "http://127.0.0.1:19222"`。
- `launch_browser()` 中的调试端口硬编码为 9222（`chromium_helper.py` 第 67 行），与 config 中的 `cdp_url` 独立。auto-launch 后 connect 用的是 config 中的端口。
- Optica 适配器有两种重定向链路（见 `publisher/optica.py` docstring）：链路 A 经过 `view_article.cfm`，链路 B 直接跳到 `directpdfaccess`。适配器两种都处理了。
