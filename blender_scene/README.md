# SOP3D｜工位 V2 构建

仓库里已有的 .blend 和预览图仍是旧版。新版需从完整仓库根目录执行，建议用 Blender 4.3.2，确保 blender 在 PATH 中，或用 --blender 指定可执行文件。

```sh
python blender_scene/test_workcell.py
python blender_scene/build_v2.py --out build/qc-v2
```

请选尚不存在的输出目录。脚本生成 station.blend 和 operator.blend，重新打开检查点位反馈，输出布局、几何和动作报告、四机位半尺寸预览和人物第 325 帧。任一步骤失败会停止。人物使用 EP08 的 head-data.js。底场演示 P05，人物演示 P09。绿色表示该镜头中套筒到位并亮灯，保持到镜头结束。位置容差用于演示，不能作为生产标定。未接实时检测数据。

---

# SOP3D｜Blender 场景重构

从 EP08 的虚构工位接着做的一套 **Blender 原生可编辑底场**。第八集剪辑工程照旧；这个目录只做新建模、材质、配件、机位和基础动作。

## 打开、复用

- 打开 **`sop_workcell.blend`**（以 Blender 4.3.2 核验）。无需外连贴图，编辑器左上角工作区域或数字键盘 0 看主机位。`Outliner` 可单独开关工作台、夹具、工件、独立电脑桌、摄像机、走线和三个工具。标记了 10 个资产集合，也可在下一集用 **文件 → 追加 → Collection**，不必把整屋打平。
- 保留 EP08 的空间关系：3 m 绿工作台、右边独立灰桌、桌间 0.382 m 留空、顶置相机和左侧相机、两块显示屏（笔记本与原监控角色）、桌下推理机、PoE 交换机、单凳，四条线各自走工位后方。工件与工具都是示意建模，不是现场 CAD。
- 11 个亮色点位 `P01–P11` 是独立的 Blender Empty 与对应紧固件，暗色 9 个是干扰件；文件内两副可动画夹具。默认展示竖置红灯工具（平放状态）以及黑色水平电动工具。蓝色杠杆工具和替换工件默认隐藏，可在集合里开关。
- 黑色工具原点在套筒轴心，`-Y` 指工人侧，插座轴线 `Z`；60 fps 时间线含靠近、到位、按键、亮灯、复位和抬走，不用手拧。操作者握持/站位是**参考控制点**，本版未移植人物骨骼。生产工具力矩、协议、自动发送等都不在本工程。

## 四个相机与旧剪辑怎样接

| Blender 相机 | 对应素材 | 输出 |
|---|---|---|
| `CAM_HERO` | 工位＋独立电脑区总景。先把两桌空间讲清楚 | 1080×1440 |
| `CAM_OVERHEAD` | 11 个可追踪点的俯拍证据 | 1080×460 |
| `CAM_SIDE` | 工具指示与工作区域侧面 | 1080×460 |
| `CAM_TOOL_BUTTON` | 套筒对准、开关和外壳细节 | 1080×1440 |

用 Blender 的背景模式重新出图（Windows 可将 `blender` 换成安装目录里的 `blender.exe`）：

```sh
blender -b sop_workcell.blend --python render_views.py -- --output-dir renders --frame 69
python compose_ep08.py --renders renders --output layout_test
```

第二条需 Pillow。输出同第八集的主窗 `(0,126,1080,1022)` 与等高双窗 `(0,116,1080,460)` / `(0,612,1080,460)`，下方字幕区留空。剪辑时间线仍在上层的 `ep08/`，按镜头替换，无须改现有原声。点位坐标和俯拍归一化位置在 `scene_spec.json`，只是动画标注坐标，不作现场标定。

## 重建与检查

```sh
blender -b --python-exit-code 5 --python build_scene.py -- --output rebuilt_workcell.blend --qc rebuilt_spec.json
blender -b sop_workcell.blend --python-exit-code 5 --python validate_scene.py -- validation.json
```

原生几何、材质、数据和动画都在 `build_scene.py`，需要改尺寸时可改参数后生成新文件，不覆盖手工修改。低配置/无降噪版本可先加 `--scale 50 --samples 18` 出检查图；官方带降噪的构建可给 `render_views.py` 加 `--denoise`。
源码核验了双桌间隔、顶/侧相机与两桌在总景可见、俯拍 11 点都在画幅内、四根独立线、套筒轴心对准，以及按键与亮灯的帧序。没有外部贴图、私有录音、第三方图库照片或生产现场文件。
