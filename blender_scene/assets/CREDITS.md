# SOP 3D 工位 V7 素材署名

分发工程、预览图或视频时请随附本页，或在片尾及发布说明中保留对应作者、素材、链接和许可。以下素材经过比例、材质、姿态或场景适配。各作者未对本项目作背书。

## 人物和防护用品

- Elvaerwyn 制作的 [elvs_male_coveralls_1](https://static.makehumancommunity.org/assets/assetpacks/suits03.html)、[elvs_covid_mask](https://static.makehumancommunity.org/assets/assetpacks/masks02.html)、[elvs_covid_goggles1](https://static.makehumancommunity.org/assets/assetpacks/glasses02.html) 按 [CC BY](https://creativecommons.org/licenses/by/4.0/) 署名。原包标签为 CC-BY，未标注版本。工装调整了袖口、下摆、顶点权重、面料和配色，面罩与护目镜按头型拟合。
- Mindfront (Sweden) 制作的 [Patrol Cap](https://static.makehumancommunity.org/assets/assetpacks/hats03.html) 使用 [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)，调整帽围和色调。
- MakeHuman Community、Data Collection AB、Joel Palmius、Jonas Hauquier 提供的 [MPFB hm08 和标准骨架、权重、形态](https://github.com/makehumancommunity/mpfb2/tree/232321450cb8f1090efb30dd70465c6749dc94d6/src/mpfb/data) 和 [系统素材](https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html) 使用 [CC0](https://www.makehumancommunity.org/about/license.html)。使用 short04、shoes04、high-poly eyes、brown_eye、eyebrow001、young_asian_male。骨架采用 MPFB 的 rig.mixamo.json 与 weights.mixamo.json。仅保留衣物外可见的皮肤网格，重定向至 52 根骨骼。
- [toigo_gloves_short](https://static.makehumancommunity.org/assets/assetpacks/gloves01.html) 由 Toigo 提供，文件作者字段为 MRT，CC0。延长腕口，修正指节和前臂权重。

## 走近与停步

步态来自 [Carnegie Mellon University Graphics Lab Motion Capture Database](http://mocap.cs.cmu.edu/) 的 [16_34 slow walk, stop](http://mocap.cs.cmu.edu/subjects/16/16_34.amc) 和 [16.asf](http://mocap.cs.cmu.edu/subjects/16/16.asf)。使用原始 120 fps 数据第 21 至 309 帧，转换为工位坐标，调整步幅、脚底接触和站姿，保留双腕相对肩膀的轨迹及躯干转动。工程仅附适配后的控制数据。请勿单独转售原始或转换后的动捕数据。

The data used in this project was obtained from mocap.cs.cmu.edu. The database was created with funding from NSF EIA-0196217.

## 设备与标准件

- hasecilu 制作的 [2020 V-slot 铝型材](https://github.com/FreeCAD/FreeCAD-library/commit/96d05f357a2ac1fa4b98d01ed6b05e5e0ce8926c) 和 [2020 角码](https://github.com/FreeCAD/FreeCAD-library/commit/b342740f9b9ecc63dab5855bab3b9fdf3e3e3488)，MrFreez 制作的 [RJ45 Ethernet PCB with LEDs](https://github.com/FreeCAD/FreeCAD-library/commit/696bfd51c0e5a84639346243f1468953d726b93c)，均来自 [FreeCAD-library](https://github.com/FreeCAD/FreeCAD-library)，使用 [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/)。从 STL 导入，调整原点、尺寸和材质。
- [Poly Haven](https://polyhaven.com/license) 及各原作者提供以下 CC0 模型和 PBR 贴图。按工位比例适配，从多部件套装选取所需零件。各链接列出原作者。
  - [金属桌](https://polyhaven.com/a/metal_office_desk)、[圆凳](https://polyhaven.com/a/metal_stool_01)、[摄像机](https://polyhaven.com/a/security_camera_02)、[工具柜](https://polyhaven.com/a/metal_tool_chest)、[周转箱](https://polyhaven.com/a/industrial_pastic_container)
  - [钢架货架](https://polyhaven.com/a/steel_frame_shelves_01)、[工具车](https://polyhaven.com/a/tool_cart)、[配电箱](https://polyhaven.com/a/power_box_01)、[灭火器](https://polyhaven.com/a/korean_fire_extinguisher_01)、[灯具](https://polyhaven.com/a/mounted_fluorescent_lights)、[风管与风口](https://polyhaven.com/a/modular_airduct_rectangular_01)
  - [记录板](https://polyhaven.com/a/clipboard)、[两用扳手](https://polyhaven.com/a/combination_wrench)、[棘轮扳手](https://polyhaven.com/a/ratchet_wrench)
- Kenney 的 [Furniture Kit 2.0](https://kenney.nl/assets/furniture-kit) 包含 laptop、computerScreen、computerMouse、computerKeyboard，使用 [CC0](https://creativecommons.org/publicdomain/zero/1.0/)。重配了材质和屏幕显示。
- Aaron Keith 和 Blender 项目的 [BoltFactory](https://github.com/blender/blender-addons/tree/main/add_mesh_BoltFactory) 生成六角头与内六角螺栓。工程只携带生成的网格。

工作台尺寸、夹具运动、工具按键和灯环、工件及点位来自 SOP 3D 演示工程。全部尺寸用于动画示意，不能用于生产装配或相机标定。

## 工位动作 V7

CMU Graphics Lab [15_06 前倾伸手](http://mocap.cs.cmu.edu/subjects/15/15_06.amc) 与 [62_04 拧紧](http://mocap.cs.cmu.edu/subjects/62/62_04.amc) 提供伸手、躯干、工具转向、加载、拇指及撤回运动。按工位轨迹重定向，按键使用拧紧动作中的拇指弯曲。
四指收握使用 Alba Roda-Sales、Joaquín L. Sancho-Bru、Margarita Vergara 的 [Studying kinematic linkage of finger joints](https://doi.org/10.5281/zenodo.6451661)，[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)。ADL_R 参与者 1、任务 16、阶段 1 的右手关节角已合并、滤波、重定时并适配握把。
