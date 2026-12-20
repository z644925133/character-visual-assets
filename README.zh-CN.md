<h1 align="center">CastAnchor · 角色定帧</h1>
<p align="center"><strong>换个镜头，还是同一个人。</strong></p>
<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong> ·
  <a href="#快速开始">快速开始</a> · <a href="#试跑示例">试跑示例</a> ·
  <a href="SKILL.md">Skill v1.4</a>
</p>

CastAnchor 是一款用于 **AI 角色一致性制作与检查** 的 Agent Skill。从一张设定板开始，分别对照脸、身形和服装，最后交付独立角色图和带离线画册的 ZIP 包。

| F01 · 正面 | F02 · 转头看镜头 | F03 · 侧面 |
| :---: | :---: | :---: |
| ![穿橙色上衣的正面近照](docs/images/view-front.webp) | ![头转向画面右侧，视线仍回到镜头](docs/images/view-turn.webp) | ![头和视线都转向画面右侧](docs/images/view-profile.webp) |

**先看中间那张。** 头转过去了，眼睛还看着镜头。下一张要画回眸，就从 F02 接着改。要画完整侧脸，就选 F03。本页 12 张图均为 AI 生成的静帧示例。

## 快速开始

1. 在仓库中点 **Code → Download ZIP**。解压后把含有 [SKILL.md](SKILL.md) 的文件夹命名为 `character-visual-assets`，连同子目录一起放进客户端的技能目录。
2. 上传有权使用的参考图。生成和编辑图片需要客户端提供图像工具。已有成图也可以直接按[制作卡](references/production.zh-CN.md)检查。
3. 先试一张。调用名仍是 `$character-visual-assets`。

```text
用 $character-visual-assets 做一张角色设定板。
脸部特写和全身站姿占主要版面。
排版样图只借构图。先给我这一张。
```

## 换了衣服，身形也变了吗？

| W01 · 原造型 | W02 · 针织衫与牛仔裤 | W03 · 运动装 |
| :---: | :---: | :---: |
| ![橙色上衣与深色长裙](docs/images/look-skirt.webp) | ![浅蓝色针织衫与牛仔裤](docs/images/look-denim.webp) | ![拼色短袖与运动短裤](docs/images/look-sport.webp) |

牛仔裤的腰头比长裙低，容易让人觉得上身变长了。**先对齐鞋底，再看肩宽和指尖位置。** 最后分别检查脸、身形和衣服。

> 保留 W01 的站姿和 F01 的脸，只借 W02 的衣服。机位不动，鞋底下留一点地面。

### 站姿用第二版，头发换回第一版

| 你想做什么 | 可以直接这样说 |
| --- | --- |
| 先试一张 | 只改发型，单独给一张脸部特写。 |
| 跨版本取舍 | 保留第二版站姿，恢复第一版的发型和肤色。给我同机位、同尺度的全身对比。 |
| 重新开始 | 只用原始参考。之前的完整包不做参考，旧图的裁图和衍生图也排除。 |
| 制作完整包 | 按选定版本出完整包。单独保留母脸和全身基准，补齐角度、表情、动作、换装，标明推演视角，附离线画册。 |

[完整流程](references/series.zh-CN.md) · [同一套衣服试穿不同体型](references/production.zh-CN.md#多版本复用同一款服装) · [比较可见轮廓](references/production.zh-CN.md#按需量取可见轮廓)

## 试跑示例

用**仓库自带的 12 张样图**就可以试一次交付流程，无需准备照片或调用生图模型。在解压后的仓库根目录运行，使用 Python 3.9 及以上版本和 Pillow。

```sh
python3 -m pip install Pillow
python3 scripts/review_pack.py docs/sample.csv docs/sample.md ../castanchor-demo.zip
python3 scripts/asset_pack.py check ../castanchor-demo.zip
```

解压后打开 **`00_Gallery.html`**。选择 **Wardrobe**，点开 **W02**，再在 **Compare with…** 中固定 **W01**。这时可以逐张切换衣服，右边的原造型保持不动。再次运行时请换一个输出文件名。

| 包内文件 | 用途 |
| --- | --- |
| `images/` | 独立图片，可单张取用 |
| `00_Gallery.html` | 按编号搜索、固定参考图、离线翻页对比 |
| `00_asset_index.csv` | 查询图片来源、状态、像素尺寸和校验值 |
| `00_production_summary.md` | 查看检查重点和使用限制 |

[浏览示例索引](docs/sample.csv) · [查看对照说明](docs/sample.md) · [制作自己的完整包](references/production.zh-CN.md#离线画册)

## 更多对照

<details>
<summary><strong>动作 · 步子收小，哪些地方要跟着变？</strong></summary>

| P01 · 坐姿 | P02 · 大步走 | P03 · 缓步走 |
| :---: | :---: | :---: |
| ![坐在长凳上，手掌扶住凳面](docs/images/motion-seated.webp) | ![迈大步，手臂前后摆动](docs/images/motion-stride.webp) | ![步幅缩小，双臂靠近身体](docs/images/motion-step.webp) |

先看 P01 的手掌有没有贴着凳面。再看 P02 和 P03，步子收小时，摆臂变小，裙摆也更靠近双腿。姿势图只借动作，身形仍看原站姿。

</details>

<details>
<summary><strong>表情 · 想让她微笑，应该从哪一张接着画？</strong></summary>

| E01 · 低头写字 | E02 · 抬眼 | E03 · 浅笑 |
| :---: | :---: | :---: |
| ![低头看向笔记本](docs/images/shot-write.webp) | ![抬眼看镜头，笔仍握在手中](docs/images/shot-pause.webp) | ![在同一张桌前露出浅笑](docs/images/shot-smile.webp) |

从 E02 改起，头部角度和视线已经合适。改完遮住脸，再看握笔的手、纽扣、笔记本和窗框有没有移位。

</details>

## 工具与资料

[基础索引](templates/index.zh-CN.csv) · [完整包索引](templates/series.csv) · [换装索引](templates/wardrobe.zh-CN.csv) · [验收模板](templates/summary.zh-CN.md) · [归档说明](references/production.zh-CN.md#内部归档)

归档工具检查文件、尺寸和校验值。画册工具还能核对已登记的原尺寸裁图。角色是否一致仍需看图判断，静帧效果无法证明视频连续性或口型质量。

请将私人素材放在仓库之外。ZIP 会保留原始图片、元数据和笔记。分享前核对授权范围，并移除私人内容。
