---
name: "bmm-style"
description: "Pick and follow a studied video style for a Reel, or study a reference Reel and add its style to the library. Use when the user asks for a video template, a named look such as the low-poly cutscene sitcom or the blocky workplace skit, or says to study how a Reel is made. Each style is measured from a reference and rebuilt with our own characters, rooms and lines. This skill grants no publishing authority."
---

# Style library

A style is a reusable way to stage and cut a Reel: shot lengths, camera, framing, type, palette and pacing. It is measured from a reference, then rebuilt with original material. The story is yours.

## Styles
| Style | Read | Good for | Status |
|---|---|---|---|
| Low-poly cutscene sitcom | [recipe](references/lowpoly-cutscene-sitcom.md) | A two-person dialogue joke with one screen that proves the point | Studied 23 Dec 2026. No studio film made in it yet |
| Blocky workplace skit | [recipe](references/blocky-workplace-skit.md), [acting rig](scripts/block_rig.py) | A confident claim or bad order that one object proves wrong. Best when faces and hands carry the joke | Studied 23 Dec 2026. Private 8 s test rendered. No studio film made in it yet |

Load only the recipe for the style in use.

## The library is a pool
New references keep coming so there is a choice. Every study adds to the pool. Nothing is replaced.
- A new reference becomes a new row and its own two files. It never rewrites or removes another style.
- A new finding inside a style is added as another way to do it, with where it was seen. Keep the earlier way beside it. The blocky skit's two openings and two endings are the pattern.
- Remove a rule only when it was measured wrong. Log the old rule, the new one and the reason at the end of that style's study.
- A style can also hold what sits around the look: its hook, story shape, ending and sound. Keep those in the recipe so they can be borrowed for another look.

## Use a style
1. Run the fit check of every style in the table against the story. If none fits, say so.
2. Tell the user which style or styles fit, up to three, with one line each on why and the status line. Wait for the choice. A studied style is not a proven one.
3. Follow the recipe's rules, template and checklist. Numbers marked (ours) are studio choices and can move. Measured numbers define the style.
4. Make a quick private first cut before any polish. Use `bmm-motion` for the 3D and `bmm-music` for sound.
5. Do not use the same style for two studio Reels in a row.
6. Naming, studying or adding a style is not a request for a video. Render nothing, not even a test, until a video is asked for.

## Add a style
1. Get the reference from the user. Download it to scratch only. Do not keep the video.
2. Measure it. Write down what was measured and what was read by eye.
   - Shot table: frames, length, shot type and camera move for every shot.
   - Cutting: count, mean, median, range, transition length, any repeated device.
   - Text: when it appears after a cut, size, colours, positions, animation.
   - Picture: palette, light, focus, frame rate of the animation.
   - Acting, when characters are animated: step through key moments frame by frame. Note what moves first, how many frames a pose takes, blinks, pauses, what the listener does and how hands meet props.
   - Framing: eye height, sides, eyelines.
   - First second and ending, including how it loops.
   - Sound: loudness, speech gaps, whether cuts follow a beat. Claude cannot hear. Say so.
3. Check five other Reels from the same account, starting with its most viewed. Compare hooks, the turn, endings and music. Separate the house style from the one-off, and note which look their biggest Reels use.
4. List what could not be determined.
5. Write `references/<style>.md` as the recipe: fit check, rules, a frame template, build steps, acceptance checklist and a "Do not copy" list. Write `references/<style>-study.md` with the measurements.
6. Keep stills and contact sheets in `$BMM_STUDIO/private/Style-Library/<style>/frames/`. They are third-party images and stay out of Git.
7. Add the row to the table above.

## Rules for every style
- Copy the method, never the material. New characters, room, palette and lines each time. No frame, texture, audio or model from a reference.
- No logos, game titles, interfaces or characters that belong to someone else.
- No readable text in y 0 to 330, y 1500 to 1920 or x above 1000 at 1080x1920. Move the reference's positions when they break this.
- Real people are quoted exactly and sourced. Invented lines belong only to fictional characters.
- The upload file never has an Instagram library song baked in.
- A person approves the story, listens to the mix and approves the exact post.
