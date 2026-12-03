# Module Design

## 2.0 模版工作台与小贴离线 3D

- **[Catalog v2 · 模版工作台](catalog-v2/README.md)**：其余 47 款沿用共享渲染引擎，音乐专辑已替换为新做的[唱片封套、对开与纯封面](catalog-v2/album/README.md)。
- **[XiaoTie Studio · 小贴离线 3D & 小组件工作台](xiaotie-studio/README.md)**：内含 `xiaotie_space.glb` 3D 建模源文件、PBR 材质/法线贴图、独立 WebGL 3D 舞台（支持拖拽旋转、换装与互动），以及全部 5 款小贴小组件（天气/景深时钟/电量/倒数/课表）与 `PetStateMachine` 7 种天气情景实时模拟。

```bash
python3 -m http.server 8080
# 模版工作台：http://localhost:8080/catalog-v2/
# 小贴 3D 与小组件设计台：http://localhost:8080/xiaotie-studio/
```

---

## 第五批入选：Wave 5 Curated（热敏锯齿小票 · Receipt）

第五批筛选保留的拟物热敏出纸日程小票（`agenda`），支持 `2×2` 方形与 `2×4` 横向双栏版式及三套机身纸张材质。

![Wave 5 三套材质](wave5-curated/previews/palettes-280.jpg)
![Wave 5 2×4 横向宽幅](wave5-curated/previews/wide-2x4.jpg)

[查看第五批入选模版源码与预览说明](wave5-curated/README.md)

---

## 第三批入选：Wave 3 Curated（Vignelli / Curtain / Course Bento）

第三批保留的三款平面色面与模块化便当设计：撕页巨字历（`date`）、昼光推移幕（`dayprogress`）、课表双拼栈（`timetable`），均含 `2×2` 与 `2×4` 双版式。

![Wave 3 色板一](wave3-curated/previews/palette-0-280.jpg)
![Wave 3 2×4 宽幅](wave3-curated/previews/wide-2x4.jpg)

[查看第三批入选模版源码与预览说明](wave3-curated/README.md)

---

## 第一批入选：Wave 1 Curated（Flux / Timeblock / Zine）

首轮筛选保留的三款高对比图形与真实抠像模版：潮汐反色字（`clock`）、时间胶囊栈（`agenda`）、画报景深刊头（`anniversary`）。

![Wave 1 色板一](wave1-curated/previews/palette-0-280.png)
![Wave 1 180px 实际尺寸](wave1-curated/previews/compact-180.png)

[查看三款入选模版源码与预览说明](wave1-curated/README.md)

---

## 原生时钟专项：调校仪 · REGULATOR

原生调校仪式表盘：独立小时读窗、真实分钟刻度与指针、边缘日期。瓷白、奶油、钴蓝、墨黑四套配色，方形与横向分别设计。

![调校仪](regulator/previews/4x4-porcelain-420.png)
![横向](regulator/previews/2x4-porcelain-420.png)

[查看设计、作品包和集成说明](regulator/README.md)

**新版是新增原生模板，需要集成补丁并重建 App；未完成真机验收。** 已通过共享模型编译、全模板回归、11,520 场景的专项检查和实际尺寸视觉审查。详细限制和重建记录均保留。

## 历史归档

[暮线 · Meridian v1](meridian/DELIVERY.md) 保留源码、作品和验证记录。用户已否定其设计质量，作为历史归档保留，不再作为推荐方案。
