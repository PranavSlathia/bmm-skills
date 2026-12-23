# Audition on a 48 kHz clock

Use Python with NumPy and SoundFile from the BMM production environment. Supply local stereo or mono WAVs at 48000 Hz. Decode a chosen source to a new WAV with FFmpeg if necessary. Record its real origin. The cue sheet is JSON. An abbreviated example follows.

```json
{
  "fps": 30, "frames": 96,
  "events": [
    {"bus":"voice","file":"speech.wav","frame":0,"source":"camera take 1","in":1.25,"length":1.6},
    {"bus":"fx","file":"impact.wav","frame":51,"align":"peak","gain_db":-8,"source":"own recording"},
    {"bus":"music","file":"bed.wav","frame":0,"length":1.7,"fade_out":0.04,"source":"local guide"}
  ],
  "duck": [[0.1,1.52,-6]]
}
```

Run `python -B /path/to/bmm-meme-director/scripts/audition.py plan.json fresh-output`. Paths resolve from the plan. Times are seconds except integer timeline frames. Each event has a file, source note, bus and frame. Optional in, length, gain_db, fade_in and fade_out apply to the selected segment. Use align set to peak for a sharp impact or a numeric offset in seconds from the segment start for a deliberate cue. The default aligns the start. A peak can land later than the first audible contact. Compare by ear.

Ducking entries give start, end and non-positive dB on the music only. The helper ramps in over 40 ms and releases over 120 ms. Use a trimmed bed for a hard stop. All buses share any required peak headroom. mix.wav includes everything. clean.wav keeps speech and effects. An effect-only layer may still contain licensed material. receipt.json records alignment, edits, trims, source notes and the longest gap between marked voice segments. It does not infer speech or verify permission.

Check the receipt before using a mix. A long gap can be a successful joke. Any unwanted clipped cue needs a timing fix. The helper does not normalise loudness or encode a movie. Measure the final encode separately.
