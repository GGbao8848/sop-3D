# Blender 工位短镜头 · 人物动作精修
一个 6.8 秒的动作短镜头，不是对原成片的替换，不使用用户原声或现场素材。沿用 EP08 重建分支的虚构工位、独立电脑桌、点位工件和角色头模；新增/精修同一个工人就位、握持、对准、按键和指示反馈。两个同侧景别，无文字盖住动作。

## 建议从工程继续
- 打开 `sop_workcell_operator_cinematic.blend`。Blender 4.3.2；原生 60fps 时间线，408 帧。16 根可编辑骨骼，两侧手套的开合/按键形态，工具约束、按钮与指示灯分别可改。角色姿态保存在骨骼关键帧上，IK 求解在构建脚本中完成。
- 工具从台面拾取后走 `Child Of`，抓取时保存世界空间姿态；工具只在手掌内按电动开关，不手摇。镜头 A 走近、落脚、抓取，B 同侧切近交代套筒、按钮和灯。
- 工程可本地渲 24、30 或 60fps；供预览的 24fps 用 Blender 原生子帧求值，未做混帧/补帧。输出本身为 1080×1440。声音是可删的自制动作拟音，无音乐或配音。

## 可重复构建和检查
在仓库根目录运行，复用分支里的静态工位与 hm08 头部数据。不必重复下载资产。

```sh
P=blender_scene/operator_cinematic
H=ep08/stable/assets/ep07/scene/head-data.js
mkdir -p build/operator-cinematic
blender -b blender_scene/sop_workcell.blend --python-exit-code 5 \
  --python "$P/add_cinematic_operator.py" -- --head-data "$H" \
  --output build/operator-cinematic/scene.blend --report build/operator-cinematic/action.json
blender -b build/operator-cinematic/scene.blend --python-exit-code 5 \
  --python "$P/validate_cinema.py" -- build/operator-cinematic/action.json build/operator-cinematic/qa.json
blender -b "$P/sop_workcell_operator_cinematic.blend" --python-exit-code 5 \
  --python "$P/render_cinema.py" -- --fps 24 --scale 100 --samples 3 \
  --output-dir build/operator-cinematic/frames
python3 "$P/export_cinema.py" --frames build/operator-cinematic/frames \
  --output build/operator-cinematic/preview.mp4
```

用 `--worker-count` 和 `--worker-index` 拆分渲染；有较强 GPU 时可用 `--samples 32 --refined` 或提高采样，再按实际渲染帧率调用导出脚本。输出现有 `cinema_qc.json` 对保留场景重开、拾取手腕定位、指示顺序进行逐帧检查。

## 查到并落实的方法
- [Scenario Labs：Blender Animation Skill](https://github.com/scenario-labs/skills/blob/main/skills/dcc/blender/scenario-blender-animation/SKILL.md) 的节拍与镜头检查：先独立做落脚、收重心、握紧、对准、按键，再上材质和切镜；摆臂和胸腰不同拍。
- [Blender Studio：Animation Fundamentals](https://studio.blender.org/training/animation-fundamentals/) 的走路与重心转移：地面脚跟/前掌锁到世界坐标，身体再过支撑脚；停步后先看目标再伸手。
- [Blender Character Skill](https://github.com/JCaraballo113/agent-skills/blob/main/skills/blender-character/SKILL.md) 的构建检查和渲染验收；[Blender Child Of 文档](https://docs.blender.org/manual/en/4.3/animation/constraints/relationship/child_of.html) 的父级逆矩阵用于工具交接。没有安装第三方插件，也没有执行这些仓库的脚本。

见 [资产出处](ASSET_NOTICES.md) 和 [既有 MakeHuman 网格转换说明](../../ep08/stable/assets/ep07/scene/NOTICE.md)。从分支已有的工作台和头部数据重新构建，动作测量逐字节一致，408 帧验证通过。仓库保留工程，不上传成片、原声或现场资料。
