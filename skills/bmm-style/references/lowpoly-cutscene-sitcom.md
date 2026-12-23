# Low-poly cutscene sitcom

Two people talk at a table as if stuck in an old game cutscene. The room is ordinary. The delivery is flat. One screen proves the point.

Part of the [style library](../SKILL.md). Numbers marked (ours) are studio choices, not measurements.

Status: studied 23 December 2026 from one Reel. No studio film has been made in this style yet. The reference account's biggest Reels use a different, smooth cartoon look, so this look is not proven to be why that account grows.

## Fit check
Use it when:
- The story is a disagreement or misunderstanding between two people.
- It works as 8 to 12 lines of nine words or fewer.
- One screen can show the result in under 5 seconds.

Choose another style when:
- The viewer must follow steps or read a dense screen.
- The builder is telling it alone, or it depends on a real person's clip.
- The physical product must look real. Use footage.
- The last studio Reel already used this style.

## Rules that define it
**Cut**
- Hard cuts only between shots. Transition length is 0 frames.
- Shots run 0.9 to 2.4 s. Allow one 3 to 5 s thesis shot and one 4 to 5 s screen shot. Aim for a median near 1.8 s (ours, for 24 s).
- Two-to-four-word replies get 0.9 to 1.1 s.
- Cut on the line, not on the music.
- Allow one snap reframe: 8 frames, sliding about 170 px and slowing, then a hard cut to the clean framing. Use it once, before the turn.

**Camera**
- Every close-up pushes in slowly, 2 to 6% over the shot. The last reaction may push 10 to 13%.
- Add a slight handheld drift of up to about 25 px. Lock the wide shot except for a 2% push.
- Keep one side of the table. A looks right, B looks left. Never cross the line.
- Go a little tighter on each return to the same person.

**Frame, at 1080x1920**
- Eyes at y 470 to 520. A's face right of centre, B's near or left of centre.
- Wide: both in profile, table between them, window centred behind.
- Screen shot: listener's head in the top 25%, screen from about y 550 to 1350, dark keyboard below.

**Look**
- Low-poly bodies with flat facets on face, neck and sleeves. Detailed painted or photographed cloth and skin textures that we own or make.
- Render sharp at full resolution. Do not pixelate the picture. Only the type is pixelated.
- Warm light from the front, soft shadows, darker edges. One cool window in the wide.
- Reference balance: 80% browns and tans, up to 20% near-black, about 1% white. Pick a new single colour family for each film (ours). Starting set for a green room: #6f7a55, #4d5638, #a89f7c, #c9bd9a, #2c2a1c, #12110c.
- Blur the listener softly in screen shots. Keep dialogue shots mostly sharp.

**Acting**
- Flat faces, small head turns, slow sway. Mouth is a simple open and shut jaw timed to the voice.
- Animate on every frame at 30 fps. No bouncing or cartoon squash.

**Type**
- One wide pixel font with an open licence, for example Press Start 2P. Check the licence file before use.
- Subtitles: capital height 40 px, line step 60 px, 5 px dark outline, centred, up to two lines (ours).
- Speaker A white #fdfdfd. Speaker B yellow or another accent of similar brightness. Keep it fixed.
- Subtitle on 3 to 4 frames after the cut. Off on the cut or up to 6 frames before. No animation.
- Keep subtitles inside y 1360 to 1490 and x 80 to 990.
- Clock: capital height 46 px at x 60, y 345 to 391. Second line 24 px high at y 415 to 439. Hide both in screen shots and when a notification shows.
- Notification: starts at y 340. Fade and slide 60 px down over 4 frames, 23 px overshoot, settle in 4. The reference drops from the top edge, which our safe area rules out for text.

**Safe area, always**
- No text in y 0 to 330, y 1500 to 1920, or x above 1000. This includes shirt text, screen text and signs that must be read.
- The reference breaks this. Do not copy its positions.

## Template: 24 seconds, 720 frames
| Frames | Length s | Shot | Job |
|---|---|---|---|
| 0-54 | 1.8 | A close-up | A blunt question. Clock and 0:10 countdown visible on frame 0. Subtitle by frame 9 |
| 54-102 | 1.6 | B medium close | Literal answer that sounds wrong |
| 102-144 | 1.4 | A tighter | Doubt |
| 144-186 | 1.4 | B tighter | Dry defence |
| 186-222 | 1.2 | Wide | A misunderstands |
| 222-306 | 2.8 | B | Thesis line, nine words or fewer. Countdown hits zero at frame 300 |
| 306-336 | 1.0 | A | "Now what?" or a silent stare |
| 336-480 | 4.8 | Over the screen | One action, then the result. A stays visible behind. A speaks once near the end |
| 480-516 | 1.2 | A close-up | Recognises something personal |
| 516-543 | 0.9 | B | Two-to-four-word reply |
| 543-597 | 1.8 | A | The turn: A now wants one. Put the snap reframe in the first 8 frames |
| 597-624 | 0.9 | B | "Already did." or its equivalent in our own words |
| 624-660 | 1.2 | Second screen | The proof, readable at once |
| 660-720 | 2.0 | B | Thesis returns, shorter. Cut on the last word plus 10 frames |

For the loop, end on B looking towards A, then restart on A's question. It should feel like the next cut. Do not add a black frame.

For 20 s, drop frames 144-186 and 480-516, then tighten the thesis. For 30 s, lengthen the screen shot and add one question and answer. Do not slow every shot.

Pacing: quick exchange, one hold, a sudden goal, one longer screen moment, then faster replies and a short callback.

Inside the screen shot:
- Push in 10 to 12% to read the action, then ease back to show the listener.
- If the screen plays a mini film, cut it every 10 to 28 frames with a 2 to 4 frame pale flash. No flash is allowed on the main cuts.
- Avoid more than three flashes in any second.

## Build
1. **Story.** Write the lines and the one-sentence result first. Read them aloud. Every claim on the screen must be true or labelled as a demo.
2. **Voice.** Record or make placeholder voices. Get line lengths before animating.
3. **Blender.** Build two new characters, one room, a table and a screen. Give each a jaw control and head turn. Set five cameras: A close, A tight, B close, wide, over-screen.
4. **HyperFrames.** Make the screen content as its own clip. Also make the clock, subtitles, notification and callback card. Render overlays from one timing file so cuts and subtitles stay together.
5. **Assembly.** Place the screen clip on the 3D screen in Blender. Use Three.js for a rough cut or when the characters are simple enough. Do not build both versions for one film.
6. **OpenCV.** Check cut frames, subtitle delay, safe area and palette. No tracking is needed for an all-3D film.
7. **Real footage.** Optional, inside the screen only. Use our footage or cleared material. Use a real product screenshot when making a product claim.
8. **Sound.** Dialogue leads. Add quiet room tone and a small sound for typing, a notification and the countdown reaching zero. Aim near -14 LUFS (reference level). Do not bake an Instagram library song into the upload. Choose it later in Edits.

A person must do these: approve the story and characters, judge the acting and humour, listen to voices and mix, clear any third-party asset, and approve the exact post.

## Acceptance checklist
- [ ] With the sound off, a new viewer can say who wants what by 5 s.
- [ ] Frame 0 has a face and a clock. The question appears by frame 9.
- [ ] The countdown runs in real time and something changes at zero.
- [ ] All main cuts are 0 frames. The snap reframe appears once at most.
- [ ] Each subtitle starts 3 to 4 frames after its cut, apart from the opening and a deliberate pause.
- [ ] Eyelines match across the table in every pair.
- [ ] No readable text enters the blocked areas. Check a sheet at 2 fps and every text change.
- [ ] Screen text is readable at phone size, or it is not needed for the joke.
- [ ] The thesis returns and the restart feels like another reply.
- [ ] Characters, room, palette and lines are new. Neither character is a brand mascot.
- [ ] Any quote from a real person is exact and sourced. Skit lines belong only to fictional characters.
- [ ] A person listened to the full mix. If not, say so in the handoff.
- [ ] The upload file has no Instagram library song.
- [ ] For a story Reel or software demo, an independent first viewer passed the private cut. A standalone meme does not wait for one.

## Do not copy
- The headband mother, blond son, their clothes, voices or faces.
- The mustard-wallpaper kitchen, floral cloth, teapot and exact camera layouts.
- The shirt slogan, "Claude time" line, "Who are you?" ending or any other line from the source.
- The neighbour, lawn-care and bake-sale stories or their trailers.
- The source clock and reset-countdown wording. Use a deadline from our own story.
- The yellow comment button and comment-a-word offer.
- Claude, Higgsfield, Apple or game logos and interface look-alikes. No game titles, map, health bar or character from any game.
- Any frame, texture, audio or model from the source. The private stills are for study only.
- Fake payments, clients, results or messages presented as real.

Using this recipe does not permit posting. Hand sound to bmm-music.
