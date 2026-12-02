#!/usr/bin/env python3
"""Verify the advisor demonstrations in Chrome against the frozen demonstration manifest.

Two suites share one Studio: the Advisor View (scripts/studio_advisor_browser.mjs) and the
complete Technical View (scripts/studio_demo_browser.mjs). Each writes its report and
screenshots to its own directory.
"""

import argparse
import os
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from run_with_live_studio import ensure_studio, load_project_env  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
DEMOS = ROOT / "outputs" / "parsec_vl" / "demos"
SUITES = {"advisor": ("studio_advisor_browser.mjs", DEMOS / "advisor_flow"),
          "technical": ("studio_demo_browser.mjs", DEMOS / "browser_technical")}


def _make_gifs(out: Path) -> None:
    """Assemble CDP screencast frames (actual browser rendering) into GIFs; frames are removed afterwards."""
    from PIL import Image

    frames_root = out / "frames"
    if not frames_root.is_dir():
        return
    (out / "recordings").mkdir(exist_ok=True)
    for directory in sorted(p for p in frames_root.iterdir() if p.is_dir()):
        files = sorted(directory.glob("*.jpg"))
        if not files:
            continue
        step = max(1, len(files) // 150)  # at most ~150 frames per GIF
        images = []
        for path in files[::step]:
            with Image.open(path) as image:
                frame = image.convert("RGB")
                frame.thumbnail((1100, 1100))
                images.append(frame.quantize(colors=128, method=Image.Quantize.MEDIANCUT))
        target = out / "recordings" / f"{directory.name}.gif"
        # Screencast delivers about 15 frames per second (every second frame); keep real-time playback.
        images[0].save(target, save_all=True, append_images=images[1:], duration=int(67 * step), loop=0, optimize=True)
        print(f"recording: {target.relative_to(ROOT)} ({len(images)} frames)")
        for path in files:
            path.unlink()
        directory.rmdir()


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--port", type=int, default=9251)
    parser.add_argument("--suite", choices=("all", *SUITES), default="all")
    parser.add_argument("--live-fixture", action="store_true", help="Advisor suite: start a paced live FIXTURE run and verify the live view")
    parser.add_argument("--real-live", action="store_true", help="Advisor suite: start one bounded real (Qwen) live run and verify the live view")
    parser.add_argument("--live-compare", action="store_true",
                        help="Advisor suite: run scripts/demos/live_compare.sh (chosen method + original, real Qwen) and verify the live comparison")
    parser.add_argument("--live-compare-only", action="store_true", help="With --live-compare: skip the recorded-replay checks")
    args = parser.parse_args()
    if not (DEMOS / "manifest.json").is_file():
        parser.error("Freeze the demonstration manifest first (scripts/advisor_demo.py --freeze)")
    load_project_env(ROOT)  # dataset references and dataset images resolve through LMUData
    if not os.environ.get("LMUData"):
        parser.error("LMUData is not set; run `source scripts/env.sh` or add it to .env")
    session, process, _ = ensure_studio(DEMOS / "runs", "127.0.0.1", args.port)
    env = {**os.environ, "STUDIO_VIEWER_TOKEN": session.token, "STUDIO_EVALUATOR_TOKEN": session.evaluator_token}
    codes = []
    try:
        for name, (script, out) in SUITES.items():
            if args.suite not in ("all", name):
                continue
            command = ["node", str(ROOT / "scripts" / script), "--base", session.base_url,
                       "--manifest", str(DEMOS / "manifest.json"), "--out", str(out)]
            if name == "advisor":
                command += (["--live-fixture", "1"] if args.live_fixture else []) + (["--real-live", "1"] if args.real_live else [])
                command += (["--live-compare", "1"] if args.live_compare or args.live_compare_only else [])
                command += (["--live-compare-only", "1"] if args.live_compare_only else [])
            codes.append(subprocess.run(command, env=env, timeout=3600, check=False).returncode)
            if name == "advisor" and not args.live_compare_only:  # only the full suite records GIFs
                _make_gifs(out)
        return max(codes) if codes else 0
    finally:
        if process is not None:
            process.terminate()
            try:
                process.wait(timeout=15)
            except subprocess.TimeoutExpired:
                process.kill()


if __name__ == "__main__":
    raise SystemExit(main())
