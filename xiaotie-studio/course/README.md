# 小贴课签

把课程表做成贴在同一块底板上的两张课签。小贴是压住前签的立体磁贴，主签显示马上需要看的课名、时间段和教室；确实还有随后一课时，第二张签才从后面露出来。课间主签换成下一节，课程结束后若明天有课就把明日第一节放到前面，小贴闭眼休息。没有进度条、倒计时、换教室提醒或贯穿卡面的分割线。

课表按 `FridgeCore` 同步模型处理单双周、校历和调课；时间滑块只用于网页演示。数据为示例，没有接入鸿蒙真机或用户实际课表。小贴是从项目原模型烘焙的透明贴图，浏览器不需要跑 3D。

从仓库根目录运行 `python3 -m http.server 8080`，访问 `http://localhost:8080/xiaotie-studio/course/`。加 `?sheet=1` 展示三个状态。运行 `BROWSER=/path/to/chromium python3 scripts/check-pet-course.py` 检查。需要重建小贴时，先运行 `blender -b -t 6 -P scripts/render-course-pet.py`，再执行 `python3 scripts/prepare-course-assets.py`；原始 PNG 为中间产物。
