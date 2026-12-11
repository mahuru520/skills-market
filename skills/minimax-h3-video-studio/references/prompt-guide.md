# 英文分镜提示词指南

MiniMax H3 文本编码器基于 Qwen3-VL，支持长篇分镜脚本。把用户的中文需求扩写成下面的结构；信息不足的部分按用户风格合理补全，并在确认时让用户过目。

## 结构

```
<整体风格，如 Realistic live-action cinematic look / 3D animation / documentary>
Scene overview: <场景、主体、氛围一两句>
Storyboard:
[0s-2s] Shot 1: <景别 + 运镜 + 主体动作 + 光影质感>
[2s-5s] Shot 2: ...
Audio: <环境音、脚步、配乐、对白，逗号分隔>
```

要点：

- 时间轴总长对齐 `--duration`；5 秒内 1–2 个镜头足够，镜头越多越碎。
- 运镜写具体：slow push-in / tracking shot / handheld / low-angle / rack focus。
- 光影与质感：golden hour, soft rim light, shallow depth of field, film grain。
- 必写 `Audio:`，模型据此生成同步音轨；无声需求写 `Audio: none`。
- 对白用引号写明说话人和语气。

## 按模式补充

- **文生**：主体、场景、动作要完整，没有图可依赖。
- **首/尾帧**：不要重新描述图里已有内容，重点写"如何动"；首帧写后续运动，尾帧写"通向该画面的过程"，首尾帧写过渡方式并要求保持主体一致。
- **参考生**：用 `<Picture 1>`、`<Picture 2>` 逐一指明用途（角色外观 / 场景 / 风格）；有参考视频写"follow the motion/camera of the reference video"，有参考音频写"use the voice/timbre of the reference audio"；分镜用 `CUT 1:`、`CUT 2:`。

## 示例（文生，8 秒）

```
Realistic live-action cinematic look, moody winter drama.
Scene overview: A girl in a red cloak walks along a snow-covered forest path at dusk, faint warm lights far ahead.
Storyboard:
[0s-4s] Shot 1: Medium tracking shot from behind, slow steady pace, cold blue moonlight with warm yellow glow ahead, shallow depth of field.
[4s-8s] Shot 2: Close-up of her face as she turns toward the camera, breath visible, subtle film grain.
Audio: footsteps crunching on snow, gentle winter wind, a distant bell, soft low strings underneath.
```
