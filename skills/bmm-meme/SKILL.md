---
name: bmm-meme
description: Research recent meme formats, compare public clips or a specified reference collection, and develop original jokes. Use for meme discovery, standalone carousel hooks, reference breakdowns, editing and music analysis. Distinguish collection study from pitching and production.
---

# Meme research

A standalone opener should earn a share even if nobody sees slide 2. If the user wants an independent joke, leave the product, lesson, branding, swipe cue and story connections out unless they improve the joke itself. Preserve the rest of an approved sequence. Follow the latest brief for other formats.

## Pick the requested mode

- **Observe.** When the owner offers a collection, wait for the specified collection before proposing anything if requested. Inspect only those references with the owner's chosen surface. Keep private reference notes local and anonymous. Never send collection URLs, personal identifiers, screenshots, session data or private text to research providers. Keep private observations separate from public trend data.
- **Research.** Establish the audience, date window and what would count as a fresh variation. Find the source moment, then look for independent edits, responses and counterexamples. Search across public sources with available web or connected tools. Confirm current claims against original links. Count identifiable variations separately from repeated uploads. Report inaccessible sources and uncertain dates. A busy search page cannot predict reach.
- **Develop.** Only when asked for concepts, use the format library as a prompt for structure. Start with a specific human observation. Try changing the consequence, point of view or timing while holding the source moment constant. Reject a direction that consists solely of subtitling or re-skinning a familiar clip. Explain the new contribution, what lands muted, where sound changes meaning, and why someone would send it. Avoid inventing quotes, experiences or audience results. For a streamer clip, check what he and his chat were saying at that moment, so the joke works for a stranger and for a daily viewer.
- **Produce.** Route an approved idea to bmm-meme-director when an edit is requested. Carry original source links, timing, privacy boundaries, music and rights status into the private brief. Use bmm-motion and bmm-sync for the shot and sound, and bmm-walkthrough for real demonstrations. Research alone leaves the platform draft alone.

## Run the local helper

Resolve paths relative to this SKILL.md. Use Python 3.10+ and a fresh private output directory in the working kit. Example commands from this folder follow.

```sh
python3 scripts/meme.py formats 'escalation'
python3 scripts/meme.py review --index "$PUBLIC_CSV" --days 30 --out "$NEW_FOLDER"
python3 scripts/meme.py review --youtube "$PUBLIC_TOPIC" --youtube "$PUBLIC_VARIATION" --imgflip --limit 12 --days 30 --out "$ANOTHER_NEW_FOLDER"
```

Use repeated `--index` flags to combine existing public clip indexes with searches. Input is UTF-8 CSV with URL and Title (or Video or post). Optional columns are Source, Channel, Date (YYYY-MM-DD), Topic, Checked and Moment. Use Checked to record the basis for a match, such as title, caption, or playback with a timecode. Assign a shared Moment only when evidence supports that connection. Keep distinct URLs for different edits. Use `--as-of YYYY-MM-DD` only for offline reviews. A date window includes the final UTC day.

The helper reads local files offline by default. Explicit public search flags use the existing yt-dlp for YouTube metadata and system curl for Imgflip Top New. No account, cookies, new dependency or media download is required. YouTube search dates are estimates. Check actual publication dates and footage before claiming recency, a phrase, or timing. X, Reddit, Instagram and TikTok need separately sourced public links or authorised viewing. Imports are historical evidence. Keep any sensitive references out of this CSV.

Review.html has local search, clickable links, possible similar titles and an offline index of 207 formats. references.json records coverage. Exit 2 can signal partial results. Check unavailable, invalid and outside counts. The similarity test suggests pairs for review. It cannot identify a copied video. No scan of private saved posts runs automatically. [Component origins and licenses](references/sources.md).

## Read an edit

For an actual viewing, note the first readable image, precise setup, audience expectation, cut or escalation, payoff, final hold or loop. Listen for a change in music, an interrupted word, silence or a sound timed to contact. Then review muted. Record which details were watched, heard or only captioned. For a collection, report patterns and outliers with examples from the permitted set. Distinguish what the owner likes from what the broader audience is doing. Stop at the requested stage.
