# Paper-at-Home — 开发环境入口

> 本文件供 OpenCode 开发时使用。打包为 skill 后，agent 读 `SKILL.md` 入口。

## 文档导航

| 文件 | 什么时候看 |
|------|-----------|
| `SKILL.md` | 用法、支持的出版商、故障入口 |
| `MAINTAIN.md` | 添加/修复 publisher 时的流程模板 |
| `ARCHITECTURE.md` | 代码架构、核心机制、适配器详解 |

## 快速命令

```bash
# 测试单个 URL
python main.py "URL" --no-warmup --debug

# 批量
python main.py --input urls.txt --debug
```

## 开发约定

- 新建 publisher 适配器后，更新 `ARCHITECTURE.md` 和 `SKILL.md`
- 所有 Python 脚本前缀 `PYTHONIOENCODING=utf-8`（Windows GBK）
- 全局安装依赖，不建 venv
