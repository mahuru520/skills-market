# MiniMax H3 三种模式参考

脚本 `scripts/h3_video.py` 按参数自动选模式；首/尾帧参数与 `--ref*` 参数不可混用。

## 模型选择（`--model`）

网关 `/v2/video_generation` 当前开放 4 个 H3 视频模型，三种生成模式都能用。价格取自网关定价接口（`/api/pricing`）按每秒输出折算，**以 `MiniMax-H3` 768P 为 1.00x**，只用于相对比较：

| 模型 | 分辨率 | 相对价格（768P） | 特点 |
|---|---|---|---|
| `MiniMax-H3`（默认） | 768P / 2K | 1.00x（2K 1.60x） | 官方标准款，不确定选哪个时用它 |
| `MiniMax-H3-Turbo` | 768P / 2K | 0.50x（2K 0.80x） | 价格约为标准款一半且支持 2K，适合批量出片、反复迭代 |
| `MiniMax-H3-Highspeed` | 480P / 768P / 2K | 480P 0.52x；768P 与 2K 同价 0.80x | 档位最全，可用 480P 低成本试稿 |
| `MiniMax-H3-Lite` | 480P / 768P | 0.52x（480P 0.32x） | 最便宜，**不支持 2K**，适合草稿/预览 |

- 以上价格与分辨率是网关定价接口和实测结果；"特点"一列中的适用场景是基于价格档位的建议，**各模型的画质差异未做对比评测**。
- 实测任务返回的后端模型名：`Lite` → `MiniMax-H3-Turbo4`，`Turbo` 与 `Highspeed` 都 → `MiniMax-H3-Turbo8`。即 Turbo 与 Highspeed 疑似同一后端，差别主要在计费与可选分辨率，**不要向用户承诺 Highspeed 比 Turbo 更快或更好**。
- 实测（4 秒文生视频）：三个非标准款均能出带音轨的 mp4；Lite 480P、Highspeed 480P 各约 1 分钟，Turbo 768P 约 2.5 分钟（分辨率不同，不能直接比速度）。
- 480P 仅 Lite / Highspeed 支持；2K 不支持 Lite。脚本在提交前校验，组合不合法会直接报错。
- 价格与能力可能随网关更新变化，以 `https://open.ospreyai.cn` 控制台为准。
- `MiniMax-H3-Image` 是出图模型，不能走视频接口。

## 通用规格

| 项 | 取值 |
|---|---|
| 分辨率 `--resolution` | `768P`（默认）/ `2K` / `480P`（仅 Lite、Highspeed），按所选模型而定 |
| 时长 `--duration` | 4–15 秒整数，默认 5 |
| 比例 `--ratio`（别名 `--aspect-ratio`） | `21:9` `16:9` `4:3` `1:1` `3:4` `9:16`；图生/参考生另支持 `adaptive` |
| 提示词 | ≤ 7000 字符，英文效果最佳 |
| 输出 | 带同步音频的 mp4；异步任务通常 3–8 分钟 |
| 网关 | `GW`（默认 `https://open.ospreyai.cn`）、`API_KEY`（`sk-xxx`） |

## 模式 1：文生视频（t2v）

触发：不传任何图片/参考参数。

- 比例默认 `16:9`，**不允许 `adaptive`**。
- 输出默认 `minimax_h3_t2v.mp4`。

```bash
python scripts/h3_video.py --prompt "..." --ratio 9:16 --duration 8
```

## 模式 2：首帧 / 尾帧 / 首尾帧图生视频（i2v）

触发：传 `--image` 和/或 `--last-image`，至少一张。

| 组合 | 效果 |
|---|---|
| 仅 `--image` | 以图为起始画面，提示词驱动后续运动 |
| 仅 `--last-image` | 模型生成"通向尾帧"的过程 |
| 两者 | 两图之间的过渡 |

- 比例默认 `adaptive`（跟随输入图）。输出默认 `minimax_h3_i2v.mp4`。
- 图片格式 JPG/JPEG/PNG/WEBP/HEIC/HEIF，单张 ≤ 30 MB，宽高 256–5760 px（超限由网关拒绝）。

```bash
python scripts/h3_video.py --image first.png --last-image last.png --prompt "..." --duration 8
```

## 模式 3：多模态参考生视频（r2v）

触发：传任一 `--ref0 / --ref1 / --ref-image / --ref-video-url / --ref-audio-url`。

| 参数 | role | 说明 |
|---|---|---|
| `--ref0` `--ref1` | reference_image | **必须**两张，路径或 URL |
| `--ref-image` | reference_image | 额外参考图，可重复 |
| `--ref-video-url` | reference_video | 仅公网 URL / `mm_file://` / `data:`，可重复 |
| `--ref-audio-url` | reference_audio | 同上，可重复 |

- 素材总数 ≤ 12（含 ref0/ref1）；脚本只校验总数，细分限制由网关强制：最多 9 图 / 3 视频 / 3 音频；单视频 ≤ 50 MB、单音频 ≤ 15 MB，各 2–15 秒，总时长 ≤ 15 秒。
- 提示词里要用 `<Picture 1>`、`<Picture 2>` 指代参考图并说明用途，否则参考内容可能不出现。
- 比例默认 `adaptive`。输出默认 `minimax_h3_r2v.mp4`。

```bash
python scripts/h3_video.py --ref0 hero.png --ref1 scene.png \
  --prompt "Use <Picture 1> for the character and <Picture 2> for the setting..." --ratio 16:9
```

## 本地图片

本地路径会被转成 `data:` URI 内嵌提交，请求体膨胀约 33%。大图先上传 `https://pic.ospreyai.cn/` 拿公网 URL 再传入。

## 常见报错

| 现象 | 原因 / 解法 |
|---|---|
| 缺少 API_KEY | 设置 `API_KEY` 或 `--api-key`；没有 key 到 open.ospreyai.cn 申请 |
| 401 | key 无效，换 key |
| 文生传 `adaptive` 报错 | 文生必须明确比例 |
| `不能与参考素材参数混用` | 首尾帧与参考生是两个模式，二选一 |
| 参考生缺图 | 必须同时给 `--ref0` 和 `--ref1` |
| 参考视频/音频报错 | 必须是公网 URL / `mm_file://` / `data:` |
| 任务 failed | 看 `task.error`（多为内容审核/参数非法），改提示词或素材 |
| 轮询超时 | 调大 `--timeout`；task_id 已打印，可后续查询 |
| 下载 404 | `task.content.url` 有时效；只能查询最近 7 天任务，重新查询取新链接 |
