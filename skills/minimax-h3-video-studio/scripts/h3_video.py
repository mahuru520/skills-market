"""MiniMax H3 V2 unified video generation: text / first-last-frame / multimodal reference.

Mode is inferred from the arguments:
  --image / --last-image            -> first/last-frame image-to-video
  --ref0 / --ref1 / --ref-*         -> multimodal reference-to-video
  none of the above                 -> text-to-video
"""
import argparse
import os
import sys
from h3_client import (DEFAULT_GW, MODEL, MODEL_RESOLUTIONS, download_video, media_url, poll_task,
                       require_api_key, submit_generation, validate_common)

# Windows 控制台默认 GBK，含 emoji/特殊字符的中文输出会 UnicodeEncodeError；强制 UTF-8
if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass

LEGACY_RATIOS = {
    "21:9 (Ultrawide)": "21:9",
    "16:9 (Widescreen)": "16:9",
    "4:3 (Standard)": "4:3",
    "1:1 (Square)": "1:1",
    "3:4 (Portrait)": "3:4",
    "9:16 (Portrait Widescreen)": "9:16",
}
URI_PREFIXES = ("http://", "https://", "mm_file://", "data:")
MODES = {
    "t2v": ("文生视频", "16:9", "minimax_h3_t2v.mp4"),
    "i2v": ("首尾帧图生视频", "adaptive", "minimax_h3_i2v.mp4"),
    "r2v": ("多模态参考生视频", "adaptive", "minimax_h3_r2v.mp4"),
}


def parse_args():
    p = argparse.ArgumentParser(description="MiniMax H3 视频生成（文生 / 首尾帧 / 参考生，按参数自动选模式）")
    p.add_argument("--prompt", required=True, help="视频描述提示词（≤7000 字符）")
    p.add_argument("--image", help="首帧图片路径或公网 URL")
    p.add_argument("--last-image", help="尾帧图片路径或公网 URL")
    p.add_argument("--ref0", help="参考图片 1 路径或公网 URL")
    p.add_argument("--ref1", help="参考图片 2 路径或公网 URL")
    p.add_argument("--ref-image", action="append", default=[], help="额外参考图片，可重复")
    p.add_argument("--ref-video-url", action="append", default=[], help="参考视频公网 URL，可重复")
    p.add_argument("--ref-audio-url", action="append", default=[], help="参考音频公网 URL，可重复")
    p.add_argument("--model", default=MODEL, choices=list(MODEL_RESOLUTIONS),
                   help="H3 模型：MiniMax-H3（默认，最高质量）/ -Turbo / -Lite / -Highspeed")
    p.add_argument("--resolution", default="768P", choices=["480P", "768P", "2K"],
                   help="分辨率（480P 仅 Lite/Highspeed；2K 不支持 Lite）")
    p.add_argument("--ratio", "--aspect-ratio", dest="ratio", default=None,
                   help="画面比例；文生默认 16:9，图生/参考生默认 adaptive")
    p.add_argument("--duration", type=int, default=5, help="视频时长（4-15 秒）")
    p.add_argument("--output", default=None, help="输出 mp4 路径（默认当前目录/minimax_h3_<模式>.mp4）")
    p.add_argument("--timeout", type=int, default=600, help="轮询超时秒数")
    p.add_argument("--gw", default=os.environ.get("GW", DEFAULT_GW), help="网关地址")
    p.add_argument("--api-key", default=os.environ.get("API_KEY", ""), help="网关 API key (sk-xxx)")
    return p.parse_args()


def detect_mode(args):
    is_i2v = bool(args.image or args.last_image)
    is_r2v = bool(args.ref0 or args.ref1 or args.ref_image or args.ref_video_url or args.ref_audio_url)
    if is_i2v and is_r2v:
        sys.exit("ERROR: 首/尾帧参数（--image/--last-image）不能与参考素材参数（--ref*）混用")
    if is_r2v:
        if not (args.ref0 and args.ref1):
            sys.exit("ERROR: 参考生视频至少需要 2 张参考图（--ref0 和 --ref1）")
        return "r2v"
    return "i2v" if is_i2v else "t2v"


def check_uri(value, label):
    if not value.startswith(URI_PREFIXES):
        sys.exit(f"ERROR: {label}必须是公网 URL、mm_file URI 或 data URI: {value}")


def build_content(mode, args):
    content = [{"type": "text", "text": args.prompt}]
    if mode == "i2v":
        for value, role, label in ((args.image, "first_frame", "首帧图片"), (args.last_image, "last_frame", "尾帧图片")):
            if value:
                content.append({"type": "image_url", "image_url": {"url": media_url(value, label)}, "role": role})
    elif mode == "r2v":
        for i, value in enumerate([args.ref0, args.ref1] + args.ref_image, start=1):
            content.append({"type": "image_url", "image_url": {"url": media_url(value, f"参考图片 {i}")},
                            "role": "reference_image"})
        for value in args.ref_video_url:
            check_uri(value, "参考视频")
            content.append({"type": "video_url", "video_url": {"url": value}, "role": "reference_video"})
        for value in args.ref_audio_url:
            check_uri(value, "参考音频")
            content.append({"type": "audio_url", "audio_url": {"url": value}, "role": "reference_audio"})
    return content


def main():
    args = parse_args()
    if not args.prompt.strip() or len(args.prompt) > 7000:
        sys.exit("ERROR: prompt 不能为空且不能超过 7000 个字符")
    if args.timeout <= 0:
        sys.exit("ERROR: timeout 必须大于 0")
    mode = detect_mode(args)
    label, default_ratio, default_name = MODES[mode]
    ratio = LEGACY_RATIOS.get(args.ratio, args.ratio) or default_ratio
    validate_common(args.resolution, args.duration, ratio, allow_adaptive=mode != "t2v", model=args.model)
    if mode == "r2v" and 2 + len(args.ref_image) + len(args.ref_video_url) + len(args.ref_audio_url) > 12:
        sys.exit("ERROR: 参考素材总数不能超过 12 个")
    api_key = require_api_key(args.api_key)
    content = build_content(mode, args)
    output = args.output or os.path.join(os.getcwd(), default_name)
    print(f"模式: {label} | {args.model} | {args.resolution} | {ratio} | {args.duration}s", flush=True)
    print("提交任务...", flush=True)
    task_id, _ = submit_generation(args.gw, api_key, content, args.resolution, args.duration, ratio, args.model)
    print(f"  Task ID: {task_id}")
    print("等待生成...", flush=True)
    video_url, _ = poll_task(args.gw, api_key, task_id, args.timeout)
    print("下载视频...", flush=True)
    target = download_video(video_url, output)
    print(f"已保存: {target}")


if __name__ == "__main__":
    main()
