# Blocky workplace skit

Two block people at work. One gives a bad order. The other follows it exactly. An object proves who was right.

Part of the [style library](../SKILL.md). Numbers marked (ours) are studio choices. The look is blocky low-poly 3D. The motion is pose-to-pose.

Status: studied 23 December 2026. One Reel was measured frame by frame. The account's five most-viewed Reels were then compared for hooks, structure and sound. A private 8.4 s test with our own two characters was rendered the same day. No finished studio film has been made in this style yet.

## Fit check
Use it when:
- Someone gives an order, a rule or a number that sounds sensible and is wrong.
- The result can be shown as one physical pile, sign or counter.
- The viewer can see it coming before the character does.
- It works in 13 lines of six words or fewer.

Choose another style when:
- The proof is a real screen or a real product. Use footage or a walkthrough.
- The joke needs a real person's clip.
- It is only talk. Without an object there is no reveal. Try the low-poly cutscene sitcom.
- The last studio Reel already used this style.

## Rules that define it
**Story**
- Open with a confident claim, and put the thing that will break it in the same frame. Two ways work:
  - **The machine says it.** An object moves and a sign says PASS. First words at about 1.5 to 2 s. The two biggest Reels do this.
  - **A person says it.** A line of 5 to 9 words from frame 0, with the object already in hand or in view: a big saving, "it can't go wrong", or an odd question.
- Then one person asks how it was checked: how many, who, when, where. This question turns the story in all five.
- Give a real number before the turn and use it again at the end.
- Leave one stretch of 3 to 8 s with no dialogue in the second half, where the object proves the point.
- Plant every payoff in plain view first.
- End on a second, smaller hit after the reveal: a last line of one to three words, or a silent look at the proof. No explanation, no follow card.
- For an order followed exactly, use: hook, rule, bad order, pause, trap, montage, false win, reveal, fall.

**Cut**
- Hard cuts only. Median shot 1.3 s. Range 0.4 to 3 s.
- Montage: three shots under 0.5 s, then one full-length one.
- Cut to the listener for reactions, not only to the speaker.

**Camera**
- Push in 4 to 12% on every shot at a steady speed. No shake.
- Save two big moves: one travels to the reveal, one pushes on the callback object.
- Two-shot when a person arrives or an object changes hands. Close-up for a line or a look.

**Acting, in this order**
1. Blink on the first frame of a change: 1 half, 3 shut, 2 opening.
2. Eyes and brows move during the blink. Open eyes up to twice the normal height for shock, half for doubt.
3. Head moves with them. 8 frames to the pose, tiny overshoot.
4. Body follows 1 frame later. Hands 2 to 3 frames later. Held objects last, for up to 10 more frames.
5. The loudest word lands as the pose lands.
6. Then hold. Only slow drift, blinks and the mouth move.

- Before the key line: still face 10 frames, eyes slide away in 2, head follows 6 later, eyes return, blink, speak. About 1.1 s.
- A point takes 8 frames. The pointer looks at the other person, not at the object. The camera leaves 3 frames later.
- After bad news: hold the old face 12 frames. Then drop the face in 7. Then let the arms sink.
- The listener always acts. Turn the head before the speaker finishes arriving.
- Give the pair opposite shapes. One open and large, one closed and still.

**Mouth**
- Dark box, teeth strip, tongue block. Drive the height from the voice loudness each frame, at 0 frames offset. Wider for bright sounds, narrower for dull ones.

**Look**
- Cube head about 30% of height. No nose. White eyes, tall pupils, loose brows. Bent elbows. Real fingers.
- Flat colours, one sun, soft-edged shadow, bright fill. No textures on people.
- One clothing colour per role. Keep the cast and use it again.
- A pale room. One bright colour for the result sign.

**Type**
- One line at a time in a dark box with a thin light border. One key phrase in yellow. A small tag above gives the role.
- Switch on the cut frame. No animation. Turn it off during the pause.
- Box centre y 1412, height 140, x 110 to 970 (ours). Keep all text out of y 0 to 330, y 1500 to 1920 and x above 1000. Set signs can sit higher only when the joke works without reading them.

**Sound**
- Voices and physical sounds carry it. No music under dialogue.
- Music only in the wordless montage, about 2 s, then out.
- Give the object its own sound: snap, ding, clang, beep. It is the punctuation.
- Drop to full silence once, at the reveal or just before the last line.
- About -14 LUFS, true peak at or under -1.5 dB. No library song baked in.
- The source uses no Instagram library song. Whether ours should add a quiet one in Edits is the owner's call for each post. Do not let it cover the silence.

## Template: 34 seconds, 1,020 frames
| Frames | Shot | Job |
|---|---|---|
| 0-66 | Three object shots | It works, it breaks or it passes. Result stamp by frame 54 |
| 66-150 | A medium | A's routine and one dry line |
| 150-190 | Two-shot | B walks in talking |
| 190-260 | A, then B close | The rule, then B's shock |
| 260-370 | B with the object, then A pointing | How many, and why it cannot work |
| 370-440 | B close | The bad order |
| 440-520 | A close | The pause, then the trap line |
| 520-600 | Hands and paper | B commits. A keeps the proof |
| 600-690 | Montage | Counter climbs. Last one plays in full |
| 690-720 | Sign | The false win |
| 720-860 | Two-shot, A, B | Three short lines. B is delighted |
| 860-925 | A points, camera travels | The pile. Hold still 10 frames. Last sound here |
| 925-960 | B close | Smile holds, then falls |
| 960-1000 | A brings back the proof | Fast push |
| 1000-1015 | B looks at it | One blink |
| 1015-1020 | Black | Cut, no card |

For a 12 to 15 s version use hook, bad order, pause, answer, reveal and fall. Drop the montage.

## Build
1. **Story and lines.** Say what the pile is before writing dialogue.
2. **Voices.** Get exact lengths and a loudness value per frame before animating.
3. **Cast and room** in Blender with [block_rig.py](../scripts/block_rig.py). It gives an `Actor` with elbows, fingers, pupils, lids, brows and a voice-driven mouth.
   - `actor.beat(frame, face, head, body, hands)` applies the measured order of a pose change.
   - `actor.key(...)` and `actor.hand(...)` set single moves. `actor.say(frame, voice)` drives the mouth.
   - `Caption` draws the box and role tag in the studio positions.
4. **Stills first.** Render about 14 key frames at 432 px wide. Check faces, hands, eyelines and sign cropping before the full render.
5. **Render.** A 432 px still takes about 1.2 s. The 252-frame test at 720 px took about 18 minutes while the Mac was busy with other work.
6. **Sound and final checks** with bmm-sync and bmm-music.

The rig cannot do these yet: walk cycles (legs are fixed), knees, folding paper, or passing an object between two hands. In the test, clasped hands merged and a raised hand clipped its sleeve, so check hands first. The hook, montage and callback also need their own objects. Build and test those before promising a full 34 s film.

## Acceptance checklist
- [ ] With sound off, a new viewer can say what the bad order was and why it failed.
- [ ] The first 2 s hold a confident claim and the object that will break it.
- [ ] Someone asks how it was checked.
- [ ] The viewer gets it before the character does.
- [ ] Every pose change has a blink, face before hands, and lands on a word.
- [ ] The pause before the trap line is at least 1 s with no caption.
- [ ] The listener is doing something in every two-shot.
- [ ] Hands do not pass through bodies, clothes or props. Check each held object at full size.
- [ ] Heads do not cover a sign the viewer must read.
- [ ] After the reveal there is at most one line of three words or fewer.
- [ ] No music plays under speech, and the sound drops out once.
- [ ] No needed text enters the blocked areas.
- [ ] Cast, room, objects and lines are ours.
- [ ] A person listened to the full mix. If not, say so in the handoff.
- [ ] For a story Reel or software demo, an independent first viewer passed the private cut. A standalone meme does not wait for one.

## Do not copy
- Any character from the reference: the intern in the yellow cap, the orange mechanical engineer, the green-capped machinist, the plum quality inspector, the blue-suited manager, or the charcoal and mustard engineer.
- The tensile test, the 2,000 parts, the signed directive, the TOP HALVES and BOTTOM HALVES bins, or any line from the source.
- Their navy caption box with department tags in the same colours and font. Use our plum, coral and paper colours.
- Game block textures, logos or names. Keep people as plain boxes.
- Any frame, model or audio from the source.
- An employer's project, a client's story or a real colleague. Invent the workplace.

Using this recipe does not permit posting. Hand sound to bmm-music.
