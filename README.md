# Module Design

当前只收录五款已确认的 FridgeMemo 网页预览。

| 类别 | 设计 | 画幅 |
| --- | --- | --- |
| 专辑 | [唱片封套](catalog-v2/album/?design=sleeve) | 方形、横版 |
| 专辑 | [对开](catalog-v2/album/?design=ink) | 方形、横版 |
| 专辑 | [纯封面](catalog-v2/album/?design=ambient) | 仅方形 |
| 小贴 | [小贴天气](xiaotie-studio/weather/) | 方形、横版 |
| 小贴 | [小贴课签](xiaotie-studio/course/) | 方形、横版 |

从项目根目录执行：

```bash
python3 -m http.server 8080
```

打开 [模板目录](http://localhost:8080/catalog-v2/) 或 [小贴空间](http://localhost:8080/xiaotie-studio/)。
旧版设计不再展示；已保存的应用数据、上游代码没有修改。此仓库为设计预览，不是鸿蒙 App 打包工程。

验证方法见 [目录说明](catalog-v2/README.md)。
