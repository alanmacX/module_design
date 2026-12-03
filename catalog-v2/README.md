# FridgeMemo 2.0 全量生产模版库（58 款）

本目录从主工程 `FridgeMemo` 完整同步了当前线上/2.0 的 **58 款可选模版**（51 款单卡 + 7 款一体式组合）及生产级浏览器渲染内核（`shared-models.js` + `renderer.js`），补齐此前仅停留在 `wave1 / wave2 / wave3 / wave5` 的 14 款精选之外的 **全部 44 款模版**（包含全新 2.0 **小贴天气 `pet-weather`** 与全部 5 款小贴模版）。

## 无需鸿蒙设备，浏览器直接预览与验收

在 `module_design/` 根目录启动任意本地静态服务即可：

```bash
python3 -m http.server 8080
# 打开 http://localhost:8080/catalog-v2/
```

支持实时切换：
- **分类筛选**：全部（58）/ 小贴空间（5）/ 时间与日历 / 日程、天气与记录 / 音乐专辑 / 一体表盘（7）
- **画幅**：`2×2 / 4×4` 方形 vs `2×4` 横向
- **配色**：主打 / 奶油 / 钴蓝 / 墨色
- **数据边界**：日常 / 长文本密集课程 / 空数据 / 边界数据
- **实际尺寸**：`180px`（小卡可读性极限）/ `240px` / `320px`

## 从主工程同步最新模版

主工程修改模版并执行 `node previewer/build.cjs` 后，在 `module_design/` 运行：

```bash
./scripts/sync-from-fridgememo.sh
```
