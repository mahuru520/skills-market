---
name: minimax-h3-video-studio
description: "MiniMax H3 视频生成一站式技能（Osprey 官方 V2 接口）：文生视频、首帧/尾帧/首尾帧图生视频、多模态参考生视频，输出带同步音频的 mp4。采用引导式对话：先判断模式、补齐缺失信息、生成英文分镜提示词并确认后再提交。当用户要求文生视频、图生视频、让图片动起来、首尾帧、参考图/参考视频生成视频、MiniMax H3、生成带音频的短视频时使用。"
metadata: { "openclaw": { "emoji": "🎬" } }
---

# MiniMax H3 视频工作室

通过 Osprey 网关 `https://open.ospreyai.cn` 的官方 MiniMax H3 V2 接口生成视频，原生音视频联合生成，mp4 自带同步音轨。异步任务：提交 → 轮询 → 自动下载，通常 3–8 分钟。

单一入口 `scripts/h3_video.py`，按参数自动选模式（细节见 [references/modes.md](references/modes.md)）：

| 用户素材 | 模式 | 关键参数 |
|---|---|---|
| 只有文字 | 文生视频 | `--prompt` |
| 1–2 张图，作为开头/结尾画面 | 首尾帧图生视频 | `--image` `--last-image` |
| ≥2 张参考图（可加参考视频/音频），借用角色/场景/动作/声音 | 参考生视频 | `--ref0` `--ref1` `--ref-image` `--ref-video-url` `--ref-audio-url` |

## 引导对话协议

目标：用最少轮次拿到可执行的完整参数，**用户确认后才提交任务**（一次生成要等数分钟，参数错了就白跑）。

**提问方式**：宿主提供结构化提问工具（如 AskUserQuestion）时用它，每题 2–4 个选项并标注推荐项；没有时用纯文本编号选项（`1. xxx（推荐）  2. xxx`），用户回数字或自由描述均可。**一轮把所有缺失项合并成一次提问，全程最多两轮提问**，不逐条追问。

### 步骤

1. **预检（不打扰用户）**：检查环境变量 `API_KEY`（`GW` 默认即可）。缺失时才提示："需要 Osprey 网关 key，请到 https://open.ospreyai.cn 注册并创建 API key（`sk-xxx`），拿到后发我或设置 `API_KEY`。"

2. **判定模式**：先从用户消息与附件推断（有图 → 看是"开头/结尾画面"还是"参考其角色/风格"；纯文字 → 文生）。**推断明确就不问，直接在确认卡里写明**。无法判断时问一次：
   - 纯文字描述生成
   - 让我的图片动起来（作首帧/尾帧）
   - 参考图/视频/音频生成新视频（保持角色或风格）

   **用户没有明确想法**（如"随便生成一个视频"、"帮我出个视频"）：从 [references/presets.md](references/presets.md) 挑 2–3 个风格差异大的预设作编号选项（一句话画面描述 + 规格），选定后按预设参数直接出确认卡；用户想微调时在预设基础上改写再确认。
   - 纯文字描述生成
   - 让我的图片动起来（作首帧/尾帧）
   - 参考图/视频/音频生成新视频（保持角色或风格）

3. **补齐缺失项**：只问当前模式缺的、且无法默认的内容，合并成一次提问：

   | 模式 | 必须确认 | 直接用默认、列在确认卡里 |
   |---|---|---|
   | 文生 | 画面内容（主体/场景/动作）、画幅（横 16:9 / 竖 9:16 / 方 1:1） | 768P、5 秒 |
   | 首尾帧 | 每张图是首帧还是尾帧、希望的运动/镜头 | ratio=adaptive、5 秒 |
   | 参考生 | 每个素材的用途（角色/场景/风格/动作/声音）、画幅 | ratio=adaptive、5 秒 |

   - **模型选择**：每次都在同一轮提问里带上"用哪个 H3 模型"，并给出下表让用户选（推荐项按需求标注：没特别要求推荐 `MiniMax-H3`；用户说"便宜/批量/试试/草稿"推荐 `Turbo` 或 `Lite`；说"高清/2K"推荐 `MiniMax-H3` 或 `Turbo`）。用户首句已指明模型、或说"随便/默认"时直接用 `MiniMax-H3`，不再追问。

     | 模型 | 分辨率 | 相对价格 | 一句话优势 |
     |---|---|---|---|
     | `MiniMax-H3`（默认） | 768P / 2K | 1.00x | 官方标准款，拿不准就选它 |
     | `MiniMax-H3-Turbo` | 768P / 2K | 0.50x | 价格约一半且支持 2K，批量出片、反复改稿 |
     | `MiniMax-H3-Highspeed` | 480P / 768P / 2K | 0.52x–0.80x | 档位最全，可用 480P 低成本试稿 |
     | `MiniMax-H3-Lite` | 480P / 768P | 0.32x–0.52x | 最便宜，仅草稿预览，**无 2K** |

     价格是相对标准款 768P 的倍数；各模型画质差异未做评测，不要向用户承诺"画质更好/更差"。详见 [references/modes.md](references/modes.md)。
   - 选定模型后，分辨率只能在该模型支持的范围内取（Lite 不能 2K，标准款/Turbo 不能 480P）；用户要的组合不合法时直接换推荐项并说明原因。
   - 时长、分辨率：用户没提就用默认（768P，Lite 也是 768P）；只有用户说"高清/2K/更长"才调整，不主动询问。
   - 参考视频/音频必须是公网 URL；用户给本地文件时说明限制并请其提供 URL。本地大图建议先传 `https://pic.ospreyai.cn/` 转公网 URL。
   - 用户首句已足够完整时，跳过本步直接进入第 4 步。

4. **起草提示词**：把用户需求扩写为英文分镜提示词（风格 + 场景概述 + 逐镜头时间轴 + `Audio:`），格式与示例见 [references/prompt-guide.md](references/prompt-guide.md)。参考生模式必须用 `<Picture N>` 指代参考图。

5. **确认卡**：提交前展示并等待用户回复，格式：

   ```
   模式：首尾帧图生视频
   素材：first.png（首帧）、last.png（尾帧）
   模型：MiniMax-H3
   规格：768P · adaptive · 8 秒 · 带同步音频
   提示词：<完整英文提示词>
   预计耗时：3–8 分钟
   回复"确认"开始；或告诉我要改的地方。
   ```

   用户改动后更新确认卡，同一轮内改完即提交，不再反复确认。

6. **执行**：用 `scripts/h3_video.py` 后台运行（生成慢，不阻塞对话），告知用户已提交及 task_id。示例：

   ```bash
   python scripts/h3_video.py --prompt "<英文提示词>" --ratio 9:16 --duration 8 --output ./out.mp4
   python scripts/h3_video.py --model MiniMax-H3-Turbo --resolution 2K --prompt "..." --ratio 16:9
   python scripts/h3_video.py --image first.png --last-image last.png --prompt "..." --duration 8
   python scripts/h3_video.py --ref0 a.png --ref1 b.png --prompt "Use <Picture 1> ... <Picture 2> ..."
   ```

7. **交付**：汇报成片路径、模式、规格、task_id、使用的完整提示词。失败时按 [references/modes.md](references/modes.md) 的报错表给出原因和调整建议，征得同意后再重新提交，不自动重试。

## 约束速查

- 时长 4–15 秒整数；比例 `21:9 16:9 4:3 1:1 3:4 9:16`，图生/参考生另支持 `adaptive`；文生**不能**用 `adaptive`。
- 模型 `--model`：`MiniMax-H3`（默认）/ `-Turbo` / `-Lite` / `-Highspeed`；分辨率 `768P`（默认）/ `2K` / `480P`，可选值随模型而定（Lite 无 2K，480P 仅 Lite/Highspeed）；提示词 ≤ 7000 字符。
- 参考生：必须 `--ref0` + `--ref1`，素材总数 ≤ 12；首尾帧参数与参考参数不可混用。
- `task.content.url` 为带时效的 OSS 直链，脚本自动下载；仅能查询最近 7 天任务。
- 鉴权：`Authorization: Bearer sk-xxx`，由 `API_KEY` / `--api-key` 提供。
