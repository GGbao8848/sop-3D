# SOP 3D 工位 V7

使用 MakeHuman 全身骨架的工位动画。工人走近工作台、拿起水平电动工具、对准 P09、按键、等待灯亮，随后抬起工具。动作工程为 408 帧、60 fps、6.8 秒。无人物的底场单独演示 P05。

## 复用模型

三份 Blender 资产库位于 [assets](assets/)，模型和贴图随库保存。构建时追加本地数据块，生成的工程可以单独复制和打开。在 Blender 的「文件 → 追加」中选择库内的 Collection，可按需复用。作者、许可、改动说明见 [CREDITS.md](assets/CREDITS.md)。该清单也写入了成品工程的同名文本块。

| 资产库 | 内容 |
| --- | --- |
| operator.blend | MakeHuman hm08、52 根骨骼、工装、工鞋、手套、帽子、护目镜和口罩 |
| equipment.blend | Poly Haven 设备与厂房道具、Kenney 显示器、笔记本、键盘和鼠标，共 18 种 |
| hardware.blend | FreeCAD 社区的 V 槽型材、角码和 RJ45 网口，以及 BoltFactory 生成的两种螺栓 |

保留了演示专用的工件轮廓、11 个点位及其定位座、夹具运动、带信号的电动工具、检测屏与机位。工作台、相机架、网络交换机按既有安装尺寸组装。推理机外壳、线缆路径和厂房围护结构继续使用工程内的模型。场景尺寸和判断容差用于动画，未接生产数据。

## 人物动作

走近与停步由 CMU Graphics Lab 的 16_34 动捕片段适配而来，[动作数据](assets/approach.json)与模型一起离线加载。动作进入工位后由脚底、支撑手和工具的接触位置约束骨骼。肩、肘、腕随握把移动，工具绕手部转向，套筒对准 P09。该动作属于演示，具体指标见[动作说明](operator_cinematic/README.md)。

## 生成与验证

在仓库根目录运行以下命令。构建入口沿用 build_v2.py 文件名，需要 Python 和 Blender 4.3，生成目录须为新路径。可用 --blender 指定 Blender 可执行文件。直接打开已生成的 .blend 文件无需安装模型插件。

~~~sh
python -m unittest discover -s blender_scene -p "test_*.py"
python blender_scene/build_v2.py --out build/qc-v7
~~~

station.blend 是底场，operator.blend 是可编辑动画。构建同时生成布局、几何、动作及逐帧检查报告，校验两桌间距 0.382 m、俯拍 11 点、屏幕和工件灯环、工具交接、拇指与开关距离、套筒对准及亮灯顺序。

## 局域网渲染

Python 3.9 及以上可直接打包提交。脚本将工程代码和所需资产一起发往指定的 Blender 服务，服务端无需预装模型或插件。默认半尺寸、18 采样。--full-size 使用下表中的原始尺寸。--dry-run 只检查打包。

~~~sh
python blender_scene/render_lan.py --server http://10.10.10.169:8910 --shot portrait --full-size --samples 24 --out build/v7
~~~

| shot | 内容 | 原始尺寸 |
| --- | --- | --- |
| hero | 工位和独立控制桌总景 | 1080 × 1440 |
| side / top | 侧拍与俯拍 | 1080 × 460 |
| button | 按键与套筒 | 1080 × 1440 |
| approach / grip | 就位与取工具 | 1080 × 1440 |
| portrait / operator | P09 人物中景与手部近景 | 1080 × 1440 |
| motion | 完整 408 帧双镜头动画，输出 MP4 | 1080 × 1440 |

视频剪辑仍可沿用 EP08 的主窗和双窗。仓库中名称带 sop_workcell 的旧工程、原预览和旧报告留作历史参考。V7 使用上面的构建入口和本地资产库。

## V7 动捕适配

[来源与许可](https://github.com/GGbao8848/sop-3D/blob/codex/workcell-twin-v2/blender_scene/assets/CREDITS.md) 随工程附带。approach.json 记录走近与停步，operation.json 记录 408 帧的控制曲线。15_06 提供前倾和双手伸向目标的轨迹，62_04 提供拿取、转向、施力、拇指弯曲和撤回的运动，四指闭合使用 UJI 手套记录。各段使用不同的时间映射，躯干保留实测姿态变化。按键行程、握把和支撑手以几何接触约束校正。该动画是多段动捕重定向，现场没有直接采集这套工位的完整操作。
