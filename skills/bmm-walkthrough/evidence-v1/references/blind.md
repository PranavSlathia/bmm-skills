# Independent first viewing

**Producer only.** Use one plan, one silent copy and one saved first answer. Keep them in a new private, unsynced case outside the repository. Never pass this guide, the thread or the producer’s screen to the viewer. A draft may be discussed on HOLD.

## 1. Match the brief to the cut

Use the agreed point within the existing seven answers. Reconcile the latest brief with the cut it actually describes. Version numbers are independent. If the premise is uncertain, ask one neutral question. Keep incomplete discussion notes. Never invent observations to fill a form.

| Film | Private plan |
| --- | --- |
| Studio story without software behaviour | Copy [story.json](story.json) to `unbound.json`. Set `mode` to `story` and `softwareDemo` to false. Account for other people and tools, including when the builder worked alone. Omit software fields. |
| Studio Reel demonstrating any software | Fill [plan.json](plan.json) as `unbound.json` in `reel` mode. Include only the nested `story` object from [story.json](story.json) alongside the full software plan. Keep [discovery, rehearsal, safe failure, reset and shot checks](../protocol.md). |
| Standalone software launch, announcement, release or tutorial | Follow the full [product protocol](../protocol.md) in `release` or `tutorial` mode. Use `plan.json` directly. Skip Studio binding and portrait constraints. |

For Studio, name the cut, intended takeaway, plausible wrong reading, opening, payoff and exact scene that rules out the mistake. In `sources` mark each essential beat `observed`, `remembered`, `reconstructed` or `illustrated` and cite its basis privately. For the last two include the exact visible label. Never present a reconstruction as an original exchange. Map visible cause, action, result and readable hold in seconds. Explain a result held under 1.5 s. There is no fixed film length.

Use Node 18+, FFmpeg with `-fps_mode` and ffprobe on PATH. Run in the private producer directory. Set `W` to the absolute resolved evidence-v1 directory. For Studio set `BRIEF` to the latest private `brief-vNN.md`. Use fresh file paths and stop on any error.

```sh
umask 077
# Studio only. Save this preflight plan before revising the rough fields.
(set -C; node "$W/scripts/gate.mjs" bind unbound.json "$BRIEF" > plan.json)
# All modes
node "$W/scripts/gate.mjs" preflight plan.json
```

**Before polish, Studio only.** Watch the rough middle once muted at phone size, without the post caption. Record in `story.roughObservation` where the constraint, action, handoff and consequence become clear. Set `roughMuted` only after that check. Set `roughMatched` true for an accurate reading, false for a mismatch or null if unresolved. Cut distractions, restore missing links and extend the hold if needed. Repeat the rough check after repairs. Keep the agreed humour and sign-off. Update the bound plan with actual times. This producer check never counts as the independent viewing.

## 2. Isolate the viewer

Require permission for the specific viewer and material. Recheck the running build when relevant. Inspect the whole master for faces, private windows, reflections, transitions, on-screen labels and claims. The tool removes audio, extra tracks, chapters, source labels and supplemental H.264 messages. It compares decoded picture and timing. It cannot remove clues or leaks burned into pixels.

Use an approved new viewer with no prior exposure. Prefer a fresh person at the private device. An agent is eligible only in a separately initialised environment with no conversation history, shared memory, workspace or task clues, able to watch real playback. **Never use a fork, delegated thread or role change**, even if history inheritance is disabled. Seeing the brief, a previous cut, the intended answer or these instructions disqualifies the reviewer. If isolation is uncertain, stop on HOLD. Do not send messages or files automatically, upload, tunnel or grant access to the project.

Set `MASTER` to the absolute upright H.264 MP4/MOV and `VIEW` to a new private neutral folder. Use unrelated aliases for maker and viewer. Keep all records outside `VIEW`.

```sh
(set -C; node "$W/scripts/gate.mjs" packet plan.json "$MASTER" "$VIEW" --privacy-checked > receipt.json)
(set -C; node "$W/scripts/gate.mjs" view plan.json "$MASTER" "$VIEW/clip.mp4" receipt.json viewer-b > ids.json)
```

The second command prints a temporary loopback URL on stderr. Open it once in a clean window on the same device at the intended viewing size. Keep the console, other tabs, filenames and brief out of view. The page has no chat integration. It serves just the verified muted movie and the neutral [story](story-viewer.txt) or [product](viewer.txt) question. Decline prior context before playback, or stop on recognition. Watch once at normal speed. No seeking, replay, coaching or follow-up. Interruption, prior context or expiry after 20 minutes yields no accepted response. Use a different eligible viewer if a session is invalid. Never replace a valid but inconvenient answer.

## 3. Compare only after saving

The page records `first.json` once beside `receipt.json` with the entire reply, alias, viewing size and elapsed time. The CLI returns `firstId` in `ids.json`. Use [review.json](review.json) privately. Copy the receipt’s `clip` hash, alias, ID and **entire** verbatim retelling. Record `method` as `playback`. Preserve uncertainty. Compare who did what, the visible consequence and the viewer’s approximate proof time in seconds to the mapped result. Accept equivalent wording. Leave missing proof unresolved. Use `rolesSeen` for personal stories and `humanVsApp` plus `buildRechecked` for demos. For both Studio modes compare `takeawayMatches` and `wrongReadingRuledOut`. Verify visible labels, privacy, destination size and actual playback. The software records observations. It cannot certify independence or decide what the words mean.

Frames alone are diagnostic. For an independent frames record only, use `node "$W/scripts/gate.mjs" record plan.json receipt.json viewer-b < reply.txt` and retain the returned ID, method `frames` and sampling. A correct frames report still needs a different unbriefed viewer. Use `view` as above with `viewer-c --playback` and a fresh output file. Preserve `playback.json`, `playbackId`, reviewer and full retelling. Compare both answers and set `independentPlayback` and `playbackMatches` honestly. A false inference in either requires revision. A pasted response cannot prove Studio playback.

Keep [diagnostics](../../references/review.md) in their own folder. Use the [destination validator receipt](../../references/gate.md#3-bring-the-technical-result-separately). Use the same master.

```sh
node "$W/scripts/gate.mjs" check plan.json "$MASTER" "$VIEW/clip.mp4" receipt.json review.json --technical technical.json
```

## 4. Report both decisions

- **REVISE (1)** for a failed export or a confirmed wrong reading, even on a technical pass. Name the earliest misleading beat. Fix it before another viewing.
- **HOLD (2)** for missing, uncertain, exposed, self-reviewed, stale or frames-only evidence. Keep incomplete demonstration footage diagnostic until the original verification exists.
- **ready_for_final_review (0)** requires both checks and an accurate unaided explanation. This only advances private review. Publication, scheduling and release require separate approval.

A changed brief, intended claim, control, build, edit, crop, picture or timing requires reconciliation and a new case with a new viewer. A newer numbered brief or changed contents invalidate the prior binding. For an audio-only revision with unchanged meaning, picture and timing, keep the original reading, listen again, verify rights, renew the technical receipt and rerun `check` with the new master. Never publish or sync case files.
