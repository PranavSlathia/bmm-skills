# Private stem mixes

Use this for custom music edits. For one continuous Instagram Music trim use the [standard audition](audition.md). Keep permitted source clips, stems and mixes under a new private review version. Preserve the original picture, voice, effects and earlier mixes. A custom mix needs its own usage clearance before posting.

## Choose the handoff

Listen to the last complete phrase and the reply. Mark the first sung syllable separately from any breath. Pin the reply to the visual reveal, then check the next kick. Decide what carries the change.

- For a build, bring the incoming drums under the outgoing vocal. Shorten the gap between hits gradually if needed. Hand over the low end once. Listen for two kicks fighting.
- For a large tempo jump, try a common note, piano or half-time pulse. At 85 and 128 BPM, two slow beats almost equal three fast ones. Keep that overlap short. Let the breath through.
- For a difficult edit, compare the untouched version, a dry transition and one with a restrained tail. Inspect the stereo and small-speaker versions. Listen for separation artefacts, clipped words and effects that mask the reply. Restore the original stereo recording once the overlap ends.

## Optional setup on a new machine

Use the [Python environment](../../bmm-motion/references/setup.md) and resolve `BMM_SKILLS` as in the calling skill. [Spotify Pedalboard](https://github.com/spotify/pedalboard) handles the mix. [Hybrid Demucs](https://github.com/facebookresearch/demucs) runs through [TorchAudio](https://github.com/pytorch/audio/blob/main/src/torchaudio/pipelines/_source_separation_pipeline.py). Only separation needs the model. Keep PyTorch and TorchAudio on matching builds. These versions were tested together on the studio Mac.

```sh
LAB="${BMM_LAB:-$HOME/Library/Application Support/Build Me Maybe/Production}"
PY="$LAB/.venv/bin/python"
M="$BMM_SKILLS/bmm-music/scripts"
S="$BMM_SKILLS/bmm-sync/scripts"
uv pip install --python "$PY" pedalboard==0.9.26
uv pip install --python "$PY" torch==2.11.0 torchaudio==2.11.0
mkdir -p "$LAB/models"
MODEL="$LAB/models/hdemucs_high_trained.pt"
test -e "$MODEL" || curl --fail --location --remove-on-error https://download.pytorch.org/torchaudio/models/hdemucs_high_trained.pt --output "$MODEL"
```

The helper verifies the checkpoint SHA-256 before loading. Reuse a matching existing file with `--model`. No account or network is needed after setup.

## Split only the passage you need

Use a 48 kHz stereo WAV from [clip.py](../scripts/clip.py). These example guides each contain at least 12 seconds. Supply `--basis` for local recordings without a source note. Omit the range to split the entire short guide.

```sh
"$PY" -B "$M/stems.py" first/guide.wav first-parts --start 0 --end 12
"$PY" -B "$M/stems.py" second/guide.wav second-parts --start 0 --end 12
```

Each new directory contains four equal-length float WAVs (`vocals`, `drums`, `bass`, `other`) and `stems.json`. Times on the command line are seconds into the guide. The sidecar adds its original offset. Use the original stereo track for sections that need no separation.

## Mix on the picture clock

Save a plan such as `mix-plan.json` in the private review folder. This example is a ten-second picture with a reply at frame 120. Replace the example times by ear. All paths resolve relative to the plan.

```json
{
  "frames": 300,
  "basis": "Private transition test. Public use unverified.",
  "base": "voice-and-fx.wav",
  "layers": [
    {"file":"first/guide.wav","in":1,"out":4.2,"frame":0,"fade":[0.012,0.8],"db":-6},
    {"file":"first-parts/vocals.wav","in":3.4,"out":5,"frame":72,"tempo":[109,113],"db":-6,
     "fade":[0.8,0.12],"delay":[0.24,0.12],"reverb":0.09,"tail":0.38},
    {"file":"second-parts/other.wav","in":4,"out":5.9,"frame":60,"fade":[0.72,0.35],"db":-8},
    {"file":"second/guide.wav","in":5.55,"out":10.2,"anchor":6,"frame":120,
     "event":"First word on the second deck","fade":[0.35,0.28],"db":-6}
  ]
}
```

- `frames` includes the ending at 30 fps. By default the last 54 frames are silent. Set `music_end` in Reel seconds only for an approved exception. Optional `base` is the full-length 48 kHz stereo effects and voice master. Leave it out for an isolated music test.
- Layer `in`, `out` and `anchor` are seconds into that exact local WAV. Anchor defaults to in. `frame` is the zero-based picture frame for that anchor. The intended start is frame/30 minus (anchor − in) divided by speed. Include the pickup before the anchor. Leave room for the tail.
- Optional `tempo` is [original BPM, target BPM]. Pitch stays fixed. Vocals use smoother transients and formant preservation by filename or `"vocal":true`. Check stretched attacks by ear. For a gradual drum ramp, place separate hits on successively closer frames.
- `db` sets relative gain. `fade` gives [in, out] seconds after retiming. `delay` gives [seconds, wet level]. For half a beat use 30/BPM seconds. `reverb` is another wet level from 0 to 1. `tail` adds room in seconds for effects after the dry recording ends.

```sh
"$PY" -B "$S/mix.py" mix-plan.json take-01
```

Review `take-01/Mix.wav` with the base, `Music.wav` in isolation and `mix.json` for the source and picture times. The mix targets −16 LUFS with peak headroom. Verify loudness and peaks again after encoding. The separate master stays unchanged.

In [compare.py](../scripts/compare.py), use a complete mix with its base already included as `{"name":"Piano pickup","file":"take-01/Mix.wav","basis":"Private custom mix","control":true}`. Keep the old mix as another control. Supply the mix card alongside the comparison so a multi-source edit never gets handed off as one Instagram trim. Check the reply, next beat, payoff and clean ending in the actual encoded preview.
