---
name: bmm-sync
description: Time a Reel to narration, beats or lyrics. Map HyperFrames cues, align Demucs stems or use Spotify Pedalboard for pitch-preserving tempo changes, delay, reverb and frame-timed song transitions.
---

# Cue timing

Resolve this SKILL.md through any symlinks. Set `BMM_SKILLS` to its grandparent directory. Set `BMM_STUDIO` to the folder for this project’s brief, notes and output, `~/BMM-Studio` by default. The [setup guide](../bmm-motion/references/setup.md) covers optional tools. Keep private work under `$BMM_STUDIO/private/`.

Start from the latest production notes, explicit music choices and the actual cut. Check recently used songs before proposing tracks. Respect the user’s comparison method. If the task is just choosing a direction, discuss it without a render. Keep private guide music out of the effects export, shared archives and synced media.

For a song shortlist or several listening versions follow [bmm-music](../bmm-music/SKILL.md). Use this skill to supply timing analysis for that step, without restarting the shortlist. For trimmed excerpts label file-relative times and add the source offset from the sidecar for whole-track cues.

Carry the marked action, handoff and readable consequence into the cue sheet. Trim competing detail before shortening a proof shot. Move the cue or extend the hold if needed. Recheck the opening, middle and payoff muted at phone size after retiming. Update the proof times. Any picture or timing change needs a fresh independent viewing before handoff. Also repeat [visual review](../bmm-walkthrough/references/review.md) for walkthroughs.

## Choose the clock

- Voice-led stories use the **edited performance** as the clock. Get `timeline.json` from `$bmm-voice`. Place the visual action at the word that changes the meaning. Let a visual setup arrive just ahead of that word, and hold through the response. Use SRT for readable groups and verify their timing by ear. Never stretch speech just to follow a beat.
- Music-led films use an actual supplied recording and one verified transient, drop or vocal entrance. A title or track duration alone cannot establish a cue. With unavailable media give provisional timing and mark the exact check pending. Never claim a track is trending or will improve reach without evidence.
- For comparisons hold the creative goal, duration, playback loudness, phone mix and final signature constant. Adjust each song’s in-point to its best defensible cue. Evaluate opening, emotional fit, vocal conflict, payoff, recognition, novelty and last beat. Show the exact moments behind the recommendation. Render comparable private previews when requested and available.

## Mix a custom transition

When the request involves timing stems, retiming music or adding delay or reverb, follow the [mix plan and examples](../bmm-music/references/transitions.md). Use `scripts/mix.py` with a new output folder. Place the first audible syllable or attack on the chosen frame, leaving space for the pickup. Check the next beat and later phrase against the encoded result. A tempo estimate across two songs cannot establish either cue. Keep speech and single-track Instagram Music selections at their original speed.

## Build a local cue sheet

Run from a new private project folder. Both inputs are optional individually. Specify seconds to the start of the silent sign-off. `--anchor` takes the audible source timestamp and desired Reel timestamp in seconds. Alternatively use `--start` for an already chosen in-point. `--lead` specifies the edited narration’s start in the Reel.

```sh
LAB="${BMM_LAB:-$HOME/Library/Application Support/Build Me Maybe/Production}"
"$LAB/.venv/bin/python" "$BMM_SKILLS/bmm-sync/scripts/cues.py" cues.json --voice "$EDIT/timeline.json" --music "$SONG" --duration 20.5 --anchor 56.7 9.5 --lead 0.25
```

The example numbers are illustrative. Omit music and anchor for speech-only cues. The local helper uses Librosa. It returns estimated beats, onsets, word frames, suggested intervals for lowering music under speech, and music in/out. Use those intervals with short attack and smooth release in the mix. Confirm actual words, half-time or double-time detection and any quiet passage by listening. If you cannot hear audio, say so and ask a person to confirm them. The helper places markers and does not mix audio.

Use exact source and Reel times in the project notes. At 30 fps a frame is about 33 ms. Trim audio sample-accurately and position picture on whole frames. Preserve any silent sign-off and the approved exceptions. Check beginning, midpoint, punchline and end for drift, and compare on mute. Deliver only the requested private cues, previews or handoff to the edit. Check Instagram’s recording separately if authorised. Do not assume it has the same lead-in.
