# V7 人物动作

从已生成的 station.blend 追加 MakeHuman 的 operator.blend 资产库。构建方式见[工位说明](../README.md)，资产使用范围见[署名清单](../assets/CREDITS.md)。

人物动作使用 52 根可编辑骨骼，骨架、手指和工具都有原生 Blender 关键帧。打开构建目录中的 operator.blend，按数字键盘 0 进入相机视图。时间线在第 191 帧切换到操作特写。第 192 帧起，工具通过 Child Of 约束跟随右手。P09 确认后，屏幕和台面指示保持绿色至结束。按键的深度与发光强度分别可改。

[validate_cinema.py](validate_cinema.py) 重新打开工程后检查全部 408 帧的工具位置和约束状态，抽查拇指与按键的距离、人物是否在画幅内。摄像机 CAM_OPERATOR 只用于额外的人物中景静帧。

### 走近与操作衔接

[approach.json](../assets/approach.json) 保存 145 个 60 fps 样本，源数据和处理说明见[署名清单](../assets/CREDITS.md)。位置使用米，角度使用弧度。hip 是骨盆参考点，pelvis、chest 和 head 是转角，arm 是相对肩关节的腕部位置，boot 是踝关节位置、脚掌俯仰和偏航。步态末尾逐渐过渡到工作姿势。左手在第 162 帧落到台面，右手张开越过握把，再依次弯曲手指。第 280 帧进入检测容差，第 289 帧套筒准确到位，第 303 帧按键越过判定值，第 314 帧开始亮灯。

校验脚本对前 115 帧计算同侧手腕和脚踝相对肩、髋的前后位移相关系数，对第 126 帧起的站姿计算踝关节移动范围。前臂和手掌方向分别取肘到腕、腕到中指指根的向量。还会抽查变形后手套与台面、握把外径及按键的接触。手套对握把外轮廓允许少量压入。检查限值仅用于本镜头回归测试。

当前目录内旧的 sop_workcell_operator_cinematic.blend 和已归档 JSON 仍与早期人物版本对应。使用 V7 构建输出的 motion.json 和 cinema.json 查看新动作。

## V7 动捕适配

[来源与许可](https://github.com/GGbao8848/sop-3D/blob/codex/workcell-twin-v2/blender_scene/assets/CREDITS.md) 随工程附带。approach.json 记录走近与停步，operation.json 记录 408 帧的控制曲线。15_06 提供前倾和双手伸向目标的轨迹，62_04 提供拿取、转向、施力、拇指弯曲和撤回的运动，四指闭合使用 UJI 手套记录。各段使用不同的时间映射，躯干保留实测姿态变化。按键行程、握把和支撑手以几何接触约束校正。该动画是多段动捕重定向，现场没有直接采集这套工位的完整操作。
