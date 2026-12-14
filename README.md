# 彼岸 · 九尾狐手办

[在线 3D 展台](https://higan-kyubi-studio.haru2248772597.chatgpt.site) · [完整工程下载](https://github.com/SJMAHAHA/higan/releases/tag/archive-2026-12-14)

一尊以绯色振袖、彼岸花簪和白色九尾为主题的 Blender 定姿手办。三个工程版本沿用柔和眼型与微笑。展台支持环绕查看、缩放和分件换装，也可以查看 8 张 Cycles 离线渲染图。

<p align="center">
  <img src="Web/gallery/01-higan.webp" width="30%" alt="绯色振袖与九尾正面">
  <img src="Web/gallery/03-moon.webp" width="30%" alt="振袖与九尾侧面">
  <img src="Web/gallery/05-plumes.webp" width="30%" alt="九尾背面">
</p>

> **内容提示**　展台和完整工程含成年动漫手办的换装及素体展示。

## 打开作品

- **在 Blender 里编辑**　在 [Release](https://github.com/SJMAHAHA/higan/releases/tag/archive-2026-12-14) 的 Assets 中选择 `Higan-Backup.zip`，解压后用 Blender 4.3.2 打开 `Higan/Relief/Higan-Relief.blend`。进入「01 换装 · Look」，在「物体属性 → 自定义属性」里切换衣饰。无需启用自动执行脚本。
- **离线观看**　用支持 WebGL 2 的浏览器打开解压后的 `Higan/Higan-Studio.html`。模型和图集都在这个文件里。
- **查看原图**　打开 `Higan/Cycles/`。全身正面为 `01-higan.png`，面部特写为 `02-portrait.png`。

GitHub 自动生成的 Source code 压缩包只包含仓库文件。三份可编辑的 `.blend` 工程和原始 PNG 都在完整备份中。

## 工程版本

| 版本 | 可编辑工程（相对于解压后的 Higan 目录） | 主要改动 | 重建说明 |
| --- | --- | --- | --- |
| Relief · 第三版 | `Relief/Higan-Relief.blend` | 细化交腿站姿下腰胯到大腿内侧的曲面与着色 | [从 Atelier 重建](Blender/Relief/重建说明.md) |
| Atelier · 第二版 | `Atelier/Higan-Atelier.blend` | 增加四个随换装联动的形态键和足部支撑 | [从 Soft 重建](Blender/Atelier/重建说明.md) |
| Soft · 第一版 | `Soft/Higan-Soft.blend` | 确定柔和眼型、分件换装与环绕镜头 | [从头生成](Blender/Soft/重建说明.md) |

[Blender](Blender/) 下是三套已解压的源码、说明和可选面板。重建时进入相应版本的目录操作，原工程请另存副本。只需调整衣饰或相机时，直接使用完整备份中的成品工程。

## 本地运行交互展台

在仓库根目录运行以下命令，然后访问 [本地展台](http://127.0.0.1:8080/)。

```sh
python3 -m http.server 8080 --bind 127.0.0.1 --directory Web
```

左右拖动环绕，滚轮或双指缩放。在「衣装」中选整套造型，或用「分件」搭配。开启 HD 后，拖动时模型会简化，停下后恢复细节。「Cycles 图集」中可双击放大，左右切换图片。

![初版实时画面、第二版 HD 与 Blender Cycles 渲染对比](Archive/Higan-Comparison.png)

[展台源码和资源](Web/) · [第三方许可](Web/licenses.txt)

## 校验完整备份

2026 年 12 月 14 日归档，包含 95 个文件。压缩包大小为 617,109,702 字节。将 `Higan-Backup.zip` 和 [Higan-Backup.sha256](Archive/Higan-Backup.sha256) 放在同一目录，在该目录执行以下命令。

```sh
shasum -a 256 -c Higan-Backup.sha256
```

完整解压后，进入 `Higan` 目录运行 `shasum -a 256 -c SHA256SUMS.txt`，可逐项核对其余 94 个文件。

[打开说明](Archive/00-打开说明.txt) · [备份文件清单](Archive/SHA256SUMS.txt)
