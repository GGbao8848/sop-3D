# V5 人物动作

从已生成的 station.blend 追加 MakeHuman 的 operator.blend 资产库。构建方式见[工位说明](../README.md)，资产使用范围见[署名清单](../assets/CREDITS.md)。

人物动作使用 52 根可编辑骨骼，骨架、手指和工具都有原生 Blender 关键帧。打开构建目录中的 operator.blend，按数字键盘 0 进入相机视图。时间线在第 191 帧切换到操作特写。第 192 帧起，工具通过 Child Of 约束跟随右手。P09 确认后，屏幕和台面指示保持绿色至结束。按键的深度与发光强度分别可改。

[validate_cinema.py](validate_cinema.py) 重新打开工程后检查全部 408 帧的工具位置和约束状态，抽查拇指与按键的距离、人物是否在画幅内。摄像机 CAM_OPERATOR 只用于额外的人物中景静帧。

当前目录内旧的 sop_workcell_operator_cinematic.blend 和已归档 JSON 仍与早期人物版本对应。使用 V5 构建输出的 motion.json 和 cinema.json 查看新动作。
