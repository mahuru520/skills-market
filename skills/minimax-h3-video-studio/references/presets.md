# 预设提示词库

用户没有明确想法时（如"随便生成一个视频"、"帮我出个视频"），从这里挑 **2–3 个风格差异大的** 作为编号选项（每项：一句话画面描述 + 规格 + 完整提示词），让用户选或继续自述。选定后按预设参数直接出确认卡；用户想微调（换主体/场景）时在预设基础上改写后走正常确认流程。

> 预设默认用 `MiniMax-H3`；用户选了其他模型就把 `--model` 一并带上（Lite 不支持 2K，预设里没有 2K 规格，可直接用）。

## P1 城市夜景 · 电影感（文生 · 16:9 · 8s）

```
Cinematic live-action look, neon-noir city drama.
Scene overview: Rain-slicked downtown street at night, glowing signage reflected in puddles, sparse traffic.
Storyboard:
[0s-4s] Shot 1: Slow push-in along the sidewalk, wet asphalt mirror reflections, cyan and magenta neon glow, shallow depth of field.
[4s-8s] Shot 2: Low-angle static shot as a car passes, headlight streaks flare across frame, drizzle caught in the light.
Audio: distant traffic hum, soft rain patter, muffled city ambience, subtle synth pad.
```

## P2 窗台小猫 · 治愈竖屏（文生 · 9:16 · 5s）

```
Warm 3D animation style, soft pastel palette.
Scene overview: A round orange kitten naps on a windowsill, morning light streaming through gauzy curtains.
Storyboard:
[0s-3s] Shot 1: Gentle top-down shot, the kitten stretches and yawns, dust motes drifting in the sunbeam.
[3s-5s] Shot 2: Close-up as it opens one eye toward the camera, ears twitch, tail curls slowly.
Audio: soft purring, birdsong outside, a light music-box melody.
```

## P3 美食特写 · 商业感（文生 · 1:1 · 5s）

```
High-end commercial food photography look, macro detail.
Scene overview: A cup of hot matcha latte on a wooden counter, steam rising, soft window light.
Storyboard:
[0s-2s] Shot 1: Slow orbit around the cup, steam curling upward, latte art in sharp focus, creamy bokeh background.
[2s-5s] Shot 2: Rack focus to a hand lifting the cup, gentle milk swirl, warm highlights on the ceramic glaze.
Audio: gentle café ambience, a soft ceramic clink, mellow lo-fi beat.
```

## P4 海岸日出 · 航拍大片（文生 · 21:9 · 10s）

```
Documentary aerial cinematography, golden hour.
Scene overview: A vast coastline at sunrise, waves breaking against limestone cliffs, low mist over the water.
Storyboard:
[0s-5s] Shot 1: Wide aerial drift forward over the ocean, waves rolling toward the cliffs, warm rim light on the mist.
[5s-10s] Shot 2: Descend and bank along the cliff edge, seabirds crossing frame, the sun flaring low on the horizon.
Audio: crashing waves, distant seabirds, wind sweep, an orchestral swell.
```

## P5 首帧图唤活 · 通用运动模板（图生 · adaptive · 5s）

用户只给了一张图、没说怎么动时可用。`Scene overview` 里简述图的内容（不要复述细节，重点写运动）：

```
Realistic live-action cinematic look.
Scene overview: The scene in the first frame comes alive with natural, continuous motion.
Storyboard:
[0s-5s] Shot 1: Slow push-in on the subject, subtle ambient motion — leaves stirring, light shifting, hair moving in a gentle breeze. The camera holds steady, letting the scene breathe.
Audio: ambient sound matching the scene, soft wind, a subtle score.
```

## P6 角色一致性 · 通用参考模板（参考生 · adaptive · 10s · 需 ≥2 张参考图）

用户给了角色图 + 场景图、想做角色出演的视频时可用：

```
Realistic live-action cinematic look.
Use <Picture 1> for the character's appearance and outfit, <Picture 2> for the environment and lighting style. Keep the character's face consistent throughout.
Storyboard:
CUT 1: [0s-5s] Medium tracking shot, <Picture 1> walks through the environment defined by <Picture 2>, natural handheld motion, golden hour light.
CUT 2: [5s-10s] Close-up on the character's face, they glance toward the camera and smile faintly, shallow depth of field.
Audio: footsteps, ambient park sounds, gentle strings.
```
