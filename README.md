# sop-3D

SOP 合规检测项目的 Three.js 数字孪生场景代码。

## 最新交接

[EP06 原声剪辑工程](ep06/voice_cut/) · [EP06 锁定场景](ep06/scene/) · [EP07 继承规范](docs/SOP3D-制作规范.md)

## 目录

| 目录 | 内容 |
|---|---|
| `ep04/` | 第四集《让红灯说话》：双机位 SOP 检测场景（4:3，136 秒） |

## 快速开始

```bash
cd ep04
npm install
node server.mjs
# 浏览器打开 http://127.0.0.1:4173/?play
```

## 说明

- 场景全部由 Three.js 程序化建模，不包含实拍照片；
- 渲染产物（`frames/`、`stills/`、`out/`）不入库；
- 每个分集的运行、渲染和时间轴说明见对应目录的 `README.md`。
