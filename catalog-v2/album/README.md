# 唱片封套

从仓库根目录启动 `python3 -m http.server 8080`，打开 [专辑页面](index.html) 或 `http://localhost:8080/catalog-v2/?group=album`。设计只有一款，方形采用上方封套、下方标题；横版用左字右封套。展示靠封套轮廓、纸边厚度、透视和地面阴影，不做假唱机；颜色从封面像素采样，原图等比显示。只显示用户提供的专辑名、艺人和封面。网页试稿支持从本地导入、不上传。

参考 [ECM 的封套档案](https://ecmrecords.com/ecm-cover-artwork/) 对照片与字的取舍。演示只用真实唱片：[Madonna《Ray of Light》](https://music.apple.com/us/album/ray-of-light/952887)、[王菲《王菲97》](https://music.apple.com/us/album/%E7%8E%8B%E8%8F%B297/965768005)、[Björk《Homogenic》](https://music.apple.com/us/album/homogenic/20833577)、[ABBA《The Visitors》](https://music.apple.com/us/album/the-visitors-deluxe-edition/1440715246)。示例封面从 Apple Music 的公开图源加载，不随仓库分发，也不作为生产资源。浏览器测试在线示例需要联网；断网时仍可导入本地图片，导入图片不会上传。

旧 Wave 2 网页模板及旧样图已从这条分支删除；模板目录只显示新的专辑外观。保留同步的上游数据和兼容编号，以便已保存文件继续能被共享引擎读取。没有改鸿蒙端、收藏轮换规则或小贴相关实现。

运行 `BROWSER=/path/to/chromium python3 scripts/check-album-workbench.py` 生成一张审阅图并运行浏览器测试。

## 对开

新版只对封面做取色，不改封面本身。图片以原文件、原比例和完整画幅显示，不滤色、不裁。两个有斜边的色面取自图片中的主色和次色，文字独立排版，不压在封面上。拉丁标题用 Newsreader 半粗斜体，中文用系统宋体或 Noto Serif CJK；字体授权见 `fonts/Newsreader-OFL.txt`。

检查脚本：`BROWSER=/path/to/chromium python3 scripts/check-album-ink.py`。以 `/catalog-v2/album/?design=ink` 直接打开对开预览。

## 纯封面

只提供正方形布局。卡片内不显示标题、艺人、按钮或空状态文案，画面中心是完整原图。外框从四条边的不同位置分段取色，贴近封面时沿用本地颜色，往外加宽取样范围并做平滑衰减；只渲染边框，不在原图上叠滤镜、文字或复制模糊图片。透明与非正方形图片保留原比例，用同一边框补齐画幅。直接打开 `/catalog-v2/album/?design=ambient`；`?design=ambient&sheet=1` 不显示任何版头和标题。

离线 CI 可以设置 `ALBUM_ART_FIXTURES`，指向本地的四张示例图片（文件名参见 `sleeve.js`），通过浏览器拦截加载相同图源，不把原图放进代码仓库。
