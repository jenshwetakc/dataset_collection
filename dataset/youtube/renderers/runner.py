
import argparse
import os
import subprocess
import sys
from pathlib import Path
from tqdm import tqdm

# Directory containing run_all.py
RENDERER_DIR = Path(__file__).resolve().parent

PROJECT_ROOT = RENDERER_DIR.parents[2]

scripts = [
"channel_renderer.py",
"fullscreen_player_renderer.py",
"history_renderer.py",
"home_renderer.py",
"live_chat_renderer.py",
"notifications_renderer.py",
"playlist_renderer.py",
"search_renderer.py",
"settings_renderer.py",
"shorts_camera_renderer.py",
"shorts_renderer.py",
"subscriptions_renderer.py",
"tv_home_renderer.py",
"upload_renderer.py",
"video_editor_renderer.py",
"watch_renderer.py",
"you_renderer.py"
]

# Ensure Python can locate the social_media package
def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run all YouTube renderers using shared sample and viewport settings."
    )
    parser.add_argument(
        "--samples",
        type=int,
        default=None,
        help="Complete sample rounds per renderer (default: shared config).",
    )
    parser.add_argument(
        "--viewports",
        nargs="+",
        default=None,
        help="Viewport names to render (default: shared config).",
    )
    args = parser.parse_args()
    if args.samples is not None and args.samples < 1:
        parser.error("--samples must be at least 1")
    if args.viewports is not None and not args.viewports:
        parser.error("--viewports must contain at least one viewport")
    return args


args = parse_args()
env = os.environ.copy()
if args.samples is not None:
    env["YOUTUBE_RENDER_NUM_SAMPLES"] = str(args.samples)
if args.viewports is not None:
    env["YOUTUBE_RENDER_VIEWPORTS"] = ",".join(args.viewports)
existing_pythonpath = env.get("PYTHONPATH", "")
env["PYTHONPATH"] = (
    str(PROJECT_ROOT)
    + (os.pathsep + existing_pythonpath if existing_pythonpath else "")
)

failed = []
successful = 0

print(f"Project root: {PROJECT_ROOT}")
print(f"Renderer directory: {RENDERER_DIR}")
print(f"Sample override: {args.samples if args.samples is not None else 'shared config'}")
print(f"Viewport override: {args.viewports if args.viewports is not None else 'shared config'}")

for script in tqdm(scripts, desc="Running renderers", unit="file"):
    script_path = RENDERER_DIR / script

    if not script_path.is_file():
        tqdm.write(f"NOT FOUND: {script_path}")
        failed.append(script)
        continue

    tqdm.write(f"Running: {script}")

    result = subprocess.run(
        [sys.executable, str(script_path)],
        cwd=str(PROJECT_ROOT),
        env=env,
        check=False,
    )

    if result.returncode == 0:
        successful += 1
        tqdm.write(f"SUCCESS: {script}")
    else:
        failed.append(script)
        tqdm.write(f"FAILED: {script} (exit code {result.returncode})")

print(f"\nCompleted: {successful}/{len(scripts)}")

if failed:
    print("Failed scripts:", ", ".join(failed))
