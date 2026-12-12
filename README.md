# Ezhuthachan vs George Washington — Reel Generator

A free, GitHub Actions-based 9:16 short-video generator. It creates original blocky sandbox-game-inspired visuals, captions, and an energetic English TTS narration. It does not use Roblox footage or imitate a specific creator's voice.

## Create the video
1. Open the **Actions** tab in this repository.
2. Select **Render Ezhuthachan vs Washington Reel**.
3. Press **Run workflow**.
4. When it finishes, open the run and download the `ezhuthachan-vs-washington-reel` artifact.

The MP4 is generated as a workflow artifact. GitHub stores the code; the Actions runner renders the video.

## Local run
Python 3.11 and FFmpeg are required.

```bash
pip install -r requirements.txt
python render.py
```

Output: `output/ezhuthachan-vs-washington.mp4`

## Notes
- Vertical 1080x1920 format.
- Uses Microsoft Edge TTS with an English neural voice; an internet connection is required during rendering.
- Historical comparison, not a real fight: Ezhuthachan is remembered for shaping Malayalam literature; George Washington was a central leader in the American Revolution and the first U.S. president.
