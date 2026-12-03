# 定稿目录

[打开目录](index.html)。方形列出五款；切换横版不出现方形专用的「纯封面」。
底层只保留「小贴课签」使用的 FridgeMemo 共享模型；目录不从旧模型注册表加载模板。

从仓库根目录运行 `python3 -m http.server 8080` 后，访问 `http://localhost:8080/catalog-v2/`。

使用 Chromium 与 Python Playwright 检查：`BROWSER=/path/to/chromium python3 scripts/check-approved.py`。
同时可运行 `scripts/check-album-ambient.py`、`scripts/check-album-ink.py`、`scripts/check-album-workbench.py`、`scripts/check-pet-course.py`。专辑线上示例来自 Apple Music，测试图源准备方式见 [专辑说明](album/README.md)。
