# EP07｜Codex 顺着网线干活

这不是 EP06 的差异补丁。这里有本集完整的合成工位建模源、头部网格、动作、灯光、机位、显示器与电脑配置；不需要拉 EP06 或其他分支。原批准工位模型来源提交 `64f67536323d19ea01a12b3c8f3c1b7f93eba28d` 只用于溯源；原版几何已随本集提交。

## 模型、显屏与实际剪辑
- 基础模型：`project/ep07/scene`。含工件为虚构冲压构形、20 颗示意螺柱（11 颗待检、9 颗干扰），原人物/制服/手套、工具、夹具、台面、顶/侧摄像头和灯光。
- 本集独立灰桌、原监视器移位、主机、笔记本、凳、交换机、四条线缆、坐姿、横放工具：`project/ep07_weak/remote_rig.js`；原工位和动作保持不变。网线走向只是示意。手、松夹具、双手搬件用 `project/ep07/newMotion.js`。
- 笔记本的对话与推理机状态为后期合成，不是 Three.js 中写死的 UI，也不是实录。透视四角、真实深度遮挡和镜头元数据在 `project/ep07_weak/rush`；生成器为 `capture_remote.py`，合成为 `device.py` 与 `project/ep07_vo/vo_lcd.py`。随库提供实际七张源底片、七张遮挡蒙版、七份元数据。
- 剪辑源：实际 `cut_vo.py`、`retime.py`、`frame_bleed.py`、`copy_clear.py`，含一条实际定稿时间线和字幕，片长 87.5 秒。横版 1440×1080、竖版 1080×1440 封面在 `project/covers`，标题/简介/标签见 `发布文案.md`。
- 场景或对话归档不等于发了视频。公开库**没有**工厂录像、真实 CAD、网络地址或凭证、真人原录音或正式成片；三维建模完全独立，复刻带本人原声的定稿需使用受控的私有完整工程。公开分支用示意图和可复现的合成底片渲染脚本，不保留那些可批量从源码再渲的全部缓存帧。私人影像和公司原始资料不在本库。

## 从本提交重做
1. 用 Python 3 和 FFmpeg，按 `project/ep07/requirements.txt` 安装依赖，准备 Noto Sans CJK Regular/Bold（可用环境变量 `NOTO_DIR` 指向已有字体目录），并在 `project/ep07/scene` 执行 `npm ci`。Chromium 可用 `python -m playwright install chromium`，也可设置 `CHROME_BIN` 指向兼容 Chromium。
2. 从 `project/ep07_weak` 启动 `python capture_remote.py releaseWide releaseEst releaseLaptop releaseSend releaseMonitor releaseWire workRelease`。已有底片不会覆盖；重渲时先另存已有目录。在同目录 `python capture_weak.py weakTop weakSide`，重建第七集同一动作的较弱指示灯。
3. 在 `project/ep07_v3` 执行 `python capture_v3.py unclampV3 carryV3`，得到当前片中松夹具/搬件的基础素材；原始 `lift-0000` 底片及生成计划已随库。基于浏览器从源重新渲染时，显卡/软件版本可造成像素差异。
4. 在 `project/ep07_vo2_bleed` 执行 `python frame_bleed.py --section 0` 到 `--section 6` 即可逐段生成 1080×1440、60fps 无声画面。项目保持与实际工作区同层目录布局，不依赖旧项目。原声、最终补录和完整视频不纳入公开制作来源。
5. 如果只想看并编辑最终模型，从 `project` 执行 `python scene_viewer.py`，打开输出的本机预览地址。它调用同一捕获路径来浏览实体工位，点击各镜头可换观察点。
6. 文件校验：在本目录 `sha256sum -c manifest.sha256`。
