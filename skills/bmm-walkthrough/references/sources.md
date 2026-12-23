# The walkthrough shelf

Checked 20 December 2026

The short route: read the OpenScreen motion rules, watch the HyperFrames comparisons, then inspect your existing cut. Try the official Capture plugin only if the Mac needs a better way to obtain the actual interaction. No new renderer is required. Linked resources are references, not instructions to execute, install or publish.

## For the maker: start with these

1. [OpenScreen: motion skill](https://github.com/getopenscreen/openscreen/blob/211cfab73c777d37fb39f1400e1170b10bd1cb71/plugin/skills/openscreen-motion/SKILL.md) · Read sections 1 to 5. If the action happens on the left and the result on the right, the result deserves the attention. Group nearby clicks, settle before a key click and hold through the redraw. Try two or three purposeful reframings in a 20-second demo, not a zoom on every click. These are starting points, not quotas.
2. [HyperFrames: motion lab](https://hyperframes.heygen.com/prompting/motion) · Compare the side-by-side videos under “Move the camera to get somewhere”, “One idea per move” and “Pace to the format”. It is a useful way to give Codex one precise revision instead of saying “make it more premium”. Keep the app legible. Spend the expressive movement on an object or transition, not a button someone needs to read.
3. [OpenScreen: review skill](https://github.com/getopenscreen/openscreen/blob/211cfab73c777d37fb39f1400e1170b10bd1cb71/plugin/skills/openscreen-review/SKILL.md) · Study the zoom and pointer checks. Verify every callout and both ends of every mask. Do a full playback for privacy too; a sheet of sampled frames is not enough.
4. [OpenAI: Capture plugin](https://help.openai.com/en/articles/20001731-capturing-screenshots-and-videos-in-codex) · An optional Codex plugin, not an assumption about what is installed. Ask for a local walkthrough or matched before/after shots of a running app with demo data. Test that it can actually see this product's wallpaper and floating UI. If it cannot, retain the existing native capture pipeline. No auto-sharing.
5. [How Codex made a 55-second demo](https://screenbrowser.com/guides/codex-demo-video/) · Read “It reviews its own takes”. A completed render still contained a failed save. The agent fixed the underlying path and eventually checked the item back in the list. Borrow that verification loop, not the hosted recording service: the example is for a web app reachable over the internet. Inspect the highlight at 17–21 seconds and decide whether the new form is large enough on a phone.

## Short lessons to watch

- [Ian: clean screen recordings, 0:23](https://www.youtube.com/watch?v=oBKD-kmCFGk&t=23s) and [manual zoom examples, 6:12](https://www.youtube.com/watch?v=oBKD-kmCFGk&t=372s). Watch through 8:58. Consistent capture size and keeping a shot framed through the result matter more than the brand of editor. No Screen Studio purchase needed to apply these decisions.
- [HyperFrames: timing, 2:45](https://hyperframes.heygen.com/lessons/timing) and [camera and transitions, 2:04](https://hyperframes.heygen.com/lessons/camera-and-transitions). Useful for a paper prop entering the real product or a match cut across time. Anchor the readable hold to the words, not the beat of a song.
- [Parker Rogers: product demos in code, 2:16](https://www.youtube.com/watch?v=gEtm-MJKJoA&t=136s). Take the planning and narration workflow. His React screen reconstruction is not evidence of a running native app. Use it only for explicitly identified illustrations.
- [A 10.8-second UI motion study with source](https://github.com/heygen-com/hyperframes-launches/blob/main/heygen-apple-motion/01-ui-sting/README.md). Inspect the action and menu at frames 210–304. Study the camera handoff rather than copying the assets, branded intro, square layout or commercial fonts.

## Implementation references, not an install list

- [OpenScreen capture skill](https://github.com/getopenscreen/openscreen/blob/211cfab73c777d37fb39f1400e1170b10bd1cb71/plugin/skills/openscreen-capture/SKILL.md) and [agent integration](https://getopenscreen.com/docs/ai-editing). Distinguish a real desktop take from a scripted web recording. A browser replay is not a way to prove native wallpaper behaviour. [Privacy details](https://getopenscreen.com/privacy): the editor can work locally, but an attached agent may send project data and frames to its provider. Keep raw personal data out of the take in the first place. Skip PR attachments, X delivery and publishing integrations.
- [MobAI desktop-recorder](https://github.com/MobAI-App/desktop-recorder-skill/blob/38c30278ac7ded29cb4a4cbca5c71b36723b1bb4/skills/desktop-recorder/SKILL.md) · Borrow the screenplay, rehearsal and reset sequence. Its native tool targets Apple Silicon, macOS 14+, and needs separate permissions. Run the flow with a harmless test fixture and check the expected starting screen before shooting. Editing is not a substitute for a reproducible action.
- [HyperFrames + Codex](https://hyperframes.heygen.com/guides/with-codex) and [the review guide at a pinned revision](https://github.com/heygen-com/hyperframes/blob/1bdf01f41ccef250a623749bc37160789a627c18/skills/hyperframes/references/review.md). Current docs describe phone-width, cut and beat sheets. Check the installed version before assuming those commands exist. Keep the existing BMM kit pinned; the included FFmpeg helper is independent of HyperFrames. If a missing feature is material, trial it in isolation rather than upgrading the Studio in place.
- [Apple: app previews](https://developer.apple.com/app-store/app-previews/) · A useful truthfulness standard: real screens, understandable without sound, no transitions implying unsupported behaviour. These are App Store guidelines, not Instagram requirements.
- [Remotion's Codex plugin](https://www.remotion.dev/docs/ai/codex-plugin) · A credible alternative for a number of React-based compositions. Not a reason to maintain a second renderer in this Studio today.

## Which problems belong to which part of the workflow?

- Can't make the interaction work twice: resolve state and capture first.
- Can see the click but not the outcome: redirect the crop, hold and cursor.
- Understand the workflow only after the caption explains it: simplify the action or supply the missing result.
- All that reads but the film feels mechanical: tune one match cut or tactile transition in HyperFrames.
- The reviewer knows the backstory: use a blind pass before accepting their verdict.

Only the reading list, prompt and locally written helper are included. No upstream tools, accounts, media, fonts or footage are bundled.
