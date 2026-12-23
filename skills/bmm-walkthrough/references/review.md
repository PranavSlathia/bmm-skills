# Review the actual export

Start with the dated cut. Match the frame numbers to that exact picture. Inspect the whole film once muted without a caption, then listen at normal speed. Describe what the viewer saw change before reading the proof claim. Separate a self-review, sampled frames, an independent viewer and an actual phone check.

Keep this inspection separate from [independent comprehension](../evidence-v1/references/blind.md). An editor who knows the answer can diagnose an export. Only the fresh reviewer can supply the blind first reading. Use the destination’s actual dimensions, playback speed and display for final checks.

## Make private inspection sheets

For a quick before, action, result and hold sheet, run the supplied helper on a trusted local movie. Times are seconds. Use an empty destination name and a hold that ends inside the movie. Inspect `sheet.png` and `times.txt`. These are approximate seeks. A wide source at 360 pixels shows whether reframing is necessary.

```sh
bash "$BMM_SKILLS/bmm-walkthrough/scripts/phone-check.sh" review.mp4 1.25 1.75 private/phone-v01 1.50
```

Use the studio Python environment with OpenCV and NumPy, plus FFprobe on PATH. The Studio production environment supplies them. For standalone use, install opencv-python-headless and NumPy in a local Python environment. Set `BMM_SKILLS` to the directory containing this skill. Skip Studio-specific path exports outside the Studio. In a versioned private project, substitute real frame numbers from the current edit. The example is illustrative.

```sh
export BMM_LAB="${BMM_LAB:-$HOME/Library/Application Support/Build Me Maybe/Production}"
export PATH="$BMM_LAB/.venv/bin:$BMM_LAB/bin:$PATH"
python3 -B "$BMM_SKILLS/bmm-walkthrough/scripts/review.py" review.mp4 screen-qc-v01 \
  --mark 24:click --mark 26-42:push --mark 43-74:result --mark 75:cut
```

With no marks, inspect `overview.png` and `review.json` to locate beats, then use a fresh output folder for specific marks. Numbers are zero-based in the decoded clip. Ranges include both endpoints. A point samples the adjacent frames too. A range samples the frame before, entry, midpoint, exit and frame after where available. For a long or complex move, mark additional points. The manifest uses timestamps relative to the first frame, including variable-rate sources.

Open each `event-NN.png` in the order supplied. Tiles fit a 360 × 640 preview with no cropping or platform overlay. Use the manifest to find the matching native PNGs under `frames/`. Check any `possible_flashes` by marking those indices on the next run. The detector looks for a large one-frame brightness excursion that returns to the preceding image. It can flag intentional effects and miss small defects. Neither an empty list nor a sheet certifies the cut.

## Inspect and decide

- **Action.** Check pointer visibility, one click at the real target, selected state, actual outcome and enough still time to read it. Compare with the original take for misleading delays or timing.
- **Motion.** Check each zoom at rest and in flight. Look for clipping, cursor jumps, a second pointer, drift, broken masks and one-frame leaks across cuts. Review transitions in motion as well.
- **Privacy.** Scrub the whole export at native size, especially moving edges, reflected UI, pickers and the first and last frames. Check the audio too. Recapture or mask at the source before camera transforms. Never link these inspection files into the pool.
- **Destination.** Check the actual player, controls, text, captions and surrounding layout at the intended viewing size. For phones also check the app overlay and any profile crop. Label simulations and missing checks explicitly.
- **Delivery.** Record the earliest defect with frame, expected and seen state, fix and retest. Flag missing evidence for revision. After picture changes regenerate sheets and cue times. After a sound-only change confirm identical picture and recheck the mix. Use the project’s existing format checks and retain the [technical receipt](gate.md).

Report only checks actually completed. A review-only request ends with findings and evidence.
