# Optional setup

The writing, planning and style skills need nothing extra. Install the tools below only when a skill asks for one.

| For | Install |
| --- | --- |
| Any video or audio work | FFmpeg and ffprobe with H.264, AAC and MP3 support |
| The Python helpers | Python 3.11 and [uv](https://docs.astral.sh/uv/) |
| HyperFrames, GSAP and the walkthrough checks | Node 18 or later |
| 3D scenes | [Blender](https://www.blender.org/) or its `bpy` package |

Set up one shared Python environment. The helpers look for it here.

```sh
export BMM_LAB="${BMM_LAB:-$HOME/Library/Application Support/Build Me Maybe/Production}"
mkdir -p "$BMM_LAB"
uv venv --python 3.11 "$BMM_LAB/.venv"
uv pip install --python "$BMM_LAB/.venv/bin/python" numpy==1.26.4 scipy==1.17.0 soundfile==0.13.1 \
  pyloudnorm==0.1.1 librosa==0.11.0 'yt-dlp[default]>=2025.11.12' opencv-python-headless==4.11.0.86 \
  skia-python==144.1 uharfbuzz==0.57.0
```

For browser-based motion, install the renderer in the same place.

```sh
export MOTION="$BMM_LAB/motion"
npm install --prefix "$MOTION" hyperframes@0.10.43 gsap puppeteer-core
```

Voice editing also needs `openai-whisper==20250625`, `webrtcvad-wheels==2.0.14.post1` and a matching PyTorch, with the Whisper weights in `$BMM_LAB/models`.

On Linux or in another folder, set `BMM_LAB` to any path you like before running a helper.
