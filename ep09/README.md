# EP09 · 螺柱检测 / 模拟异常
**第十集起点：`python run.py`。** 只保留定稿场景，打开的是已经选定的方形 60 帧画面时间线。浏览器预览需要 Python 3 和支持 WebGL 2 的浏览器；首启会根据锁定的原提交只取已复用的一个人物组件，之后可完全离线。Three.js r187 的最小运行库已按 MIT 许可随包保存，无需 CDN、npm 或账号。若第一遍也须离线，将 EP09_SOURCE_ARCHIVE 指向已交付的第九集最终工程 ZIP，入口会从中只取匹配哈希的人物组件。更改源文件后重启命令并刷新页面。当前阶段的模型是动画示意，不是新工位照片或算法精度证据。

## 场景与时钟
左边是原尺寸绿检测台；右边独立浅灰电脑桌，保留显示器、笔记本、交换机和主机。沿用第七集最终双桌装配，第八集工程也保存了同一原件（源 Git blob `5754da0807fcb9d28991b8d84b75b1cc6488b23d`）。本版编译只取该原件的 buildRemote 建模部分，不带上一集独立镜头。旧的宽挡板/备选工位/未采用支线不在本版。
- 模拟挡条宽0.040m、厚0.006m，与长工件垂直。顶摄初始看完整工件；移动俯/侧摄时，实体、视锥和实际光学画面共用位置和焦距。
- 内容见 layers/，工具和工人资产见 scene/。最终定稿共9,395帧（156.583s），剪点和进出帧见 edit/final-cuts.json。最后一帧是9394，区间右端不含。本人声音、现场数据、标注、模型权重与旧视频**不在本仓库**。重新配音请在本地剪辑软件将自有音轨从0秒开始对齐，音高和速度自行设置。公开画面源可独立渲染全片。
- covers/ 含选择的方/竖/横版、同机位高清无字底图与字色、位置、尺寸。要重新排字：安装 Pillow、NumPy 和 Noto Sans CJK Bold（或用 CJK_BOLD 指定），运行 `python tools/covers.py`。本仓库不分发字体文件。

## 离线浏览 / 高清出片
默认预览仅绑定 127.0.0.1；`python run.py preview --port 8080 --no-open` 可指定端口。离线高清导出需 Linux EGL/GLES（可软渲染）、Node 22+、npm、FFmpeg/ffprobe、Noto Sans CJK。首次 native 导出会按锁文件安装依赖；已装同版依赖的内网机器可将 EP09_NODE_DEPS 指向它的 package.json。软件环境影响每像素精确哈希，参考镜头的几何/镜头参数必须一致。
- `python run.py smoke`：实际绘制并解码7处镜头（9帧），检查1080×1080、60 fps、四厘米、相机和焦距，报告与定稿源帧哈希的比对。
- `python run.py render --start 0 --end 180`：输出3秒无声MP4至 output/shots。整片用 `--end 9395`。逐帧求姿态、全景2160×2160、分屏各1920×1080，以未压缩RGBA传给FFmpeg，Lanczos缩小，H.264 CRF15。无需既有成片或长音频即可出画。
- 第十集复用请看 [NEXT_EPISODE.md](NEXT_EPISODE.md)。Third-party credits: [Three.js](vendor/THREE-LICENSE.txt), [CC0 head mesh](vendor/CREDITS.md).

复核记录：在相同 Linux/EGL 软件渲染环境，用定稿清单核对了七个代表机位的未压缩 RGBA；包含从俯摄切到侧摄的第 3819 帧。侧摄切点重建切换前的传感器状态，不以旧画面或插帧代替。
