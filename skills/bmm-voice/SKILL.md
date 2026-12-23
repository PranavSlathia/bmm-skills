---
name: bmm-voice
description: Polish your own spoken takes and talking-head footage for short videos. Transcribe locally, tidy hesitations, false starts and pauses, keep natural expression, lightly balance the sound and retime captions, camera footage and visual cues. Use on a supplied take or a specified local recording. No voice cloning, publishing or recording the mic.
---

# Voice edit

Resolve this SKILL.md through any symlinks. Set `BMM_SKILLS` to its grandparent directory. Set `BMM_STUDIO` to the folder for this project’s brief, notes and output, `~/BMM-Studio` by default. The [setup guide](../bmm-motion/references/setup.md) covers optional tools. Keep private work under `$BMM_STUDIO/private/`.

Keep the performance recognisably the speaker’s. Aim for a confident first-person account, with conversational pacing, deliberate silence, breaths, laughs, accent and code-switching intact. Never invent something they didn’t say or change their meaning by cutting a qualifier. Prefer a natural alternate take or one suggested pickup over manufacturing words. Treat questions about possible edits as discussion unless they ask for an edit.

Keep the builder’s decision and the reason for it audible. If a cleanup removes the connection between the opening and payoff, restore the phrase. Confirm the same meaning in the on-screen words with sound off. An approved voice take does not authorize showing a face or using private conversations.

This skill edits authorised audio; it does not authorise a script, a new performance or publication of identifying audio.

## Listen and prepare

Read the current brief and its exclusions in `$BMM_STUDIO`. Use only takes the user provided or specified. If none, ask for one raw take. A 20–40 s ordinary speaking sample is enough to start. A little room tone is useful. No special script required. Keep sources unchanged. Use fresh local version directories under `private/`. Never send audio, transcripts, facial footage or raw edit logs to a service or a shared folder. No training or identity model.

If you cannot hear audio, propose the cuts, measure the result and ask the speaker to listen before calling any join good. Listen to the full short recording and check stream selection, language, noise, reverb, clipped peaks, offset, frame rate and any audio tail. The helper expects a single foreground speaker, first audio stream and isolated voice. Extract the correct track separately when necessary. With a music bed, preserve the original music timeline and edit clean speech stems first. Split long takes into smaller sections with time offsets.

```sh
LAB="${BMM_LAB:-$HOME/Library/Application Support/Build Me Maybe/Production}"
VOICE="$BMM_SKILLS/bmm-voice/scripts/voice.py"
"$LAB/.venv/bin/python" "$VOICE" analyse "$TAKE" "$PRIVATE/take-01" --model base.en
```

Use `--model base` for Hindi or mixed English/Hindi. Check language switches, negation, names, dates, product spellings and every claim against the audio. Word times are estimates. Whisper can skip a hesitation, invent a word or misplace a boundary. Never cut on a transcript alone.

## Make the edit

For a story Reel, preserve the words that explain the constraint, the choice and who did the work. Flag any link that exists only in narration for the muted picture check. A voice edit that changes the claim needs a new reading.

1. Review `plan.json`, `transcript.txt` and the original sound. Check the wave and nearby quiet intervals around each hesitation. The helper proposes cuts between words at 30 fps, with roughly 0.39 s left in longer gaps. `--pause` changes the retained pause in seconds. Preserve punchlines and the time needed to see the product. Pause trimming is only a first pass.
2. Make a review copy of the plan in the same folder. Toggle `enabled` on individual edits, trim or add explicit source `start` and `end` seconds, and correct word text and times. Keep the original plan. Select “um”, “uh” or repeated fragments only after hearing the join. A meaningful “ah”, the word “like”, and a considered pause can belong in the story. Listen to low-confidence words, unlabelled sounds and stumbles missed by ASR. For a rapid alternate preview only, `--fillers` enables all isolated candidate fillers. Omit this flag for a plan with individual decisions.
3. Render into a new folder. Add `--video` for a continuous camera take to apply the same cuts to picture. The helper outputs 30 fps review footage. Conform unusual frame rates, HDR, offsets or mismatched tails deliberately and inspect the first and last words. Keep the original video. Hide distracting jumps with relevant screen proof or cutaways.

```sh
"$LAB/.venv/bin/python" "$VOICE" render "$PRIVATE/take-01/review.json" "$PRIVATE/cut-01"
```

4. Compare `original.wav`, `timing-only.wav` and `voice.wav`. The latter applies gentle high-pass filtering, dynamic balancing and bounded gain with no rate or pitch shift. Use the less processed version when better. If needed, audition light FFmpeg afftdn denoising on a copy using actual room noise. Avoid watery consonants, abrupt silence, pumping or over-compression. Listen again on either side of every join. Verify peaks, loudness and meaning. Keep problematic edits out or restore them.
5. Use the **edited** `timeline.json` for estimated words, source ranges and edit frames, plus `voice.srt` for captions. Correct any subtitle punctuation, line breaks or timing after listening. Pass the timeline to `$bmm-sync`. Check lip sync at the first phrase, around every join and the last word. The software checks duration, not lip motion. Never promise exact syllable alignment.

Return the private before/after audition, clean WAV and synced picture when applicable, captions, edit map, seconds saved and specific uncertainties. For the first real take offer a natural and a tighter version if the choice is audible. Remember approved pacing and treatment notes in the private brief, never a biometric profile. Stop at review.
