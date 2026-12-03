# 小贴离线 3D & 小组件设计工作台（XiaoTie Studio）

本目录将 **小贴 3D 资产（`xiaotie_space.glb` + 材质贴图 + 独立 WebGL 舞台）**、**统一状态机与 3D 天气道具规范**、以及 **全部 5 款小贴桌面小组件渲染内核** 打包为纯浏览器离线工作台，**无需鸿蒙真机或 DevEco Studio 即可在任意电脑上设计、预览与评审**。

## 快速启动（零鸿蒙设备依赖）

在 `module_design/` 根目录运行：

```bash
python3 -m http.server 8080
# 打开 http://localhost:8080/xiaotie-studio/
```

## 目录内容

- `pet3d/xiaotie_space.glb`：小贴本体（圆球 / 鹅卵石 / 星星）、头饰、眼饰与小屋 3D 建模源文件。
- `pet3d/stage.html`：独立 WebGL / 软渲染 3D 预览舞台，支持拖拽旋转视角、点击跳动互动、实时切换形态/材质/配色/头饰/灯光。
- `pet3d/tex_*.jpg` & `norm_*.jpg`：哑光软陶 / 短绒布 / 柔釉陶瓷贴图与法线贴图。
- `specs/PetStateMachine.ets`：13 态统一行为状态机（`rest / peek / cheer / lookback / sleep / lounge / shelter / shiver / stretch / groove / wave / cloudsun / moon`）与天气映射表。
- `specs/PetWeatherProps3D.ets`：6 套 3D 天气交互道具（太阳、晴云、双云、小雨伞+雨滴、雪云+雪球、月亮+星星）与 Z-buffer 相对坐标定义。
- `specs/PetTemplatePerformance.ets`：小贴各模板立绘姿势与读数映射契约。
- `specs/README.md`：小贴课表设计制作记录。

## 离线设计迭代流程（脱离真机）

1. **改 3D 造型/头饰/天气道具**：在 Blender 中编辑 `pet3d/xiaotie_space.glb` 并重新导出覆盖 → 刷新 `http://localhost:8080/xiaotie-studio/` 即刻在浏览器 3D 舞台查看光照、法线与旋转视角。
2. **改小贴小组件排版/状态机/景深**：在 `FridgeMemo` 修改 `TemplateScene.ets` / `PetStateMachine.ets` → 运行 `node previewer/build.cjs` + `./scripts/sync-from-fridgememo.sh` → 在 `xiaotie-studio/` 切换 7 种天气情景、方形/横向、4 套配色与景深前后层实时验收。
3. **最终上真机**：视觉定稿后再合回 `FridgeMemo` 跑一次 `hvigorw assembleHap` 真机冒烟即可。
