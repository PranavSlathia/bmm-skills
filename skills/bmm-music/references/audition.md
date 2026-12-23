# Hands-on music comparison

Use a fresh private version directory as the working directory. Use local 48 kHz audio where possible. Variables in the commands below refer to the current cut. Never put raw music, research samples or the listening room in shared links.

```sh
LAB="${BMM_LAB:-$HOME/Library/Application Support/Build Me Maybe/Production}"
PY="$LAB/.venv/bin/python"
SK="$BMM_SKILLS"
M="$SK/bmm-music/scripts"
export PATH="$LAB/bin:$PATH"
```

The plan accepts an optional `base_db` trim between −30 and 0 dB for all comparison effects or voice stems. The default is 0. The effects master stays unchanged.

## Prepare the source

```sh
"$PY" -B "$M/clip.py" "$SOURCE" 9 45 guide-01 --basis "$SOURCE_NOTE"
"$PY" -B "$SK/cinetic-studio/scripts/rhythm.py" guide-01/guide.wav --fps 30 --out rhythm-01
"$PY" -B "$SK/bmm-sync/scripts/cues.py" attacks.json --music guide-01/guide.wav --duration 30
```

Use seconds, not frame labels, for excerpt bounds. `SOURCE` is a permitted local take or an authorised single YouTube video URL. The source note describes actual authority and restrictions. Check [YouTube terms](https://www.youtube.com/t/terms) when applicable. Prefer the artist's permitted download if available. Unsupported or unavailable sources stay pending. No account cookies. A remote excerpt can have padding. Confirm against a recognisable source event. If the excerpt begins at 9 s and a transient is 8 s into the WAV, the full recording anchor is 17 s. Confirm edition and offset by ear. Keep alternate mixes distinguishable.

## Save a comparison plan

The JSON below illustrates the fields. Paths resolve relative to the plan. Use `base` for the music-free 48 kHz FX or voice-plus-FX stem of the full picture. The H.264 picture may include audio because only video is copied. A control is already mixed. Duck intervals attenuate only new tracks, with start, end and dB. Keep the underlying picture and voice identical. Duck under narration using verified intervals from `bmm-sync`.

```json
{
  "title":"Private Reel review",
  "picture":"cut.mp4",
  "base":"voice-and-fx.wav",
  "music_end":20.5,
  "fade":0.32,
  "duck":[[2.1,4.4,-8]],
  "points":[{"frame":195,"action":"Real device"},{"frame":506,"action":"Heartbeat"}],
  "takes":[
    {"name":"Artist and exact recording","file":"guide-01/guide.wav","basis":"Source and rights note","anchor":17,"frame":195,"event":"Beat on real device"},
    {"name":"Original studio score","file":"original-mix.wav","basis":"Existing reference","control":true}
  ]
}
```

```sh
"$PY" -B "$M/compare.py" plan.json room
```

Specify `anchor` in full-source seconds and `frame` as a zero-based 30 fps frame. The helper reads `source.json` beside an extracted guide or accepts a numeric `origin` override for other trims. `lufs` is optional and sets the music layer loudness before effects. A complete original `control` needs no overlay. Default bed ends 54 frames before picture end. Change only for a deliberate exception.

The comparison uses [Cinetic Studio](https://github.com/Leonxlnx/cinetic) with the studio’s portrait player. Open `room/index.html`, use A/B buttons or square brackets to switch takes and select Reveal recording for the in/out card. `--speaker` adds a small-speaker approximation. Verify level match, check the rendered movie against the original FX master with the Reel checker, inspect the rendered frames and listen. Keep the actual unaltered upload export. The listening room copies have been level-matched for review.

If Instagram's recording has a different intro, compute its in-point as the audible event in that recording minus the Reel event time. Check again near the end. A drifting second cue indicates another edit or speed. If a continuous selection covers the wink and the editor cannot trim it, disclose the conflict. Keep the clean master and the original-score option.
