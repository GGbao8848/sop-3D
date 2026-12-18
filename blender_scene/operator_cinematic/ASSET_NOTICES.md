V6 模型的来源与协议见 [CREDITS.md](../assets/CREDITS.md)。以下记录仅适用于本目录中原有的历史工程。

# 资产出处与范围

- 工位、工件和工具是本系列既有虚构资产，继承分支中的 `blender_scene/sop_workcell.blend`。无工厂照片、现场画面或真实工件图纸。
- 角色头部仅复用仓库已有 [hm08 头部网格转换](../../ep08/stable/assets/ep07/scene/NOTICE.md)。[MakeHuman 官方许可](https://github.com/makehumancommunity/makehuman/blob/master/LICENSE.md#c-the-license-for-the-bundled-assets) 明确基础网格为 CC0 1.0；[固定版本上游 OBJ](https://raw.githubusercontent.com/makehumancommunity/makehuman/3c701a8e52f09e69922e8b598d23be2d7dfc49e3/makehuman/data/3dobjs/base.obj)。本次的角色动作、手套、工装和约束为自建，未提交 MakeHuman 程序或外部插件。
- Blender 4.3.2 实际打开精修文件检查：无外链库、外部文件路径、图片、录音、视频或缓存引用；字体为 Blender 自带 Bfont。
- 渲染与编码脚本使用 Blender、Python 标准库和 FFmpeg。拟音由导出脚本合成，不含第三方录音。
- 分支既有头部数据 SHA-256: `6d5fb000e5cc280e02d785b0da57341984801395223b08f1ad467d538e071f3a`
- 分支既有静态工位 SHA-256: `6fc3678509c35a1b19da8a7f16e4d8b05ed846a7538b1d6089a40fbafe5ac43d`
- 可编辑精修工程 SHA-256: `c5abe113f5154acc2f857a667eebb40ad403aef13eca095d8a9e07d1eeb580da`
