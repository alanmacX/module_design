# 小贴天气 · 3D 图标试稿

[查看两种尺寸](index.html)。晴、多云、小雨、小雪各有方形和横版，沿用小贴空间构图，只展示预览数据。现有小贴工作台、全量目录以及鸿蒙端没有更换渲染器。

天气图标由 Blender 网格建模、布光，网页使用透明 WebP，不依赖 WebGL。小贴角色为同一个项目模型的两帧渲染。用 `python3 -m http.server 8080` 在仓库根目录启动本地预览，打开 `http://localhost:8080/xiaotie-studio/weather/`。

运行 `blender -b -t 6 -P scripts/render-weather-icons.py` 可重建原始 PNG；设置 `WEATHER_GLB_OUTPUT` 可导出 GLB。WebP 预览以 PNG 缩至 360 像素、质量 91 编码。
