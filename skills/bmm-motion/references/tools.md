# Shot selection and local tools

Use a fresh private version folder as the working directory. Keep the existing Reel project’s HyperFrames timeline in charge of the edit. A specialist renderer can deliver a single insert or a numbered image sequence. Record its starting frame and frame rate. Match the shot at real scale and in the final portrait crop.

```sh
LAB="${BMM_LAB:-$HOME/Library/Application Support/Build Me Maybe/Production}"
WEB="$LAB/web/node_modules"
TOOLS="$BMM_SKILLS/bmm-motion/scripts"
```

## Physical props and camera moves

- Use Blender for shadows, reflections, impacts, folds and rigid bodies. The local tool is Python with `bpy` 4.5.3. Run `"$LAB/.blender/bin/python" shot.py` in a separate process. Check the intended render engine and memory on one small frame first. Use a fixed seed. Apply object scale before physics. Evaluate every frame from the start or bake a cache before rendering random frames. Preserve the script, scene, texture sources and lights. Render in short ranges. Verify highlights and alpha against the actual plate. Do not rely on a desktop Blender launcher.
- Use Three.js for small geometric camera moves or a lit object in an existing browser composition. Use React Three Fiber when the scene already benefits from React. Set the canvas size, colour space and pixel ratio explicitly. Set positions from time and advance the renderer under the composition clock. Test backward seeking. If WebGL fails, render the shot separately and use its frames.

## Motion graphics

- Use the existing GSAP, Canvas and local SVG for most paper and type animation. Motion Canvas core and 2D are available for scripted diagrams, path drawing and transformations. Theatre.js core can sample authored keyframes from a local project state. These are libraries. Browser editing studios and exporters are separate. Wait for readiness and drive all keyframes from the shot clock.
- Rive’s canvas runtime can animate an existing authorised `.riv` state machine. Point `RuntimeLoader.setWasmUrl` at a locally served copy of `$WEB/@rive-app/canvas/rive.wasm` before loading the art. Keep auxiliary assets local. Ensure no fallback network requests. Use fixed elapsed time and reset state on backward seek. Keep approved brand artwork when no character rig exists.
- Bundle a local JS or JSX entry point from the shot directory with `NODE_PATH="$WEB${NODE_PATH:+:$NODE_PATH}" "$WEB/.bin/esbuild" shot.jsx --bundle --platform=browser --outfile=shot.bundle.js`. Dependencies and versions are in `$LAB/web/package-lock.json`. Verify the actual output in the project browser and a render. Merely importing a module does not test that shot.
- Manim works for explanatory motion with a meaningful spatial relationship. Test `"$LAB/.manim/bin/python" -m manim -ql --disable_caching --media_dir work/preview scene.py MyScene`. Set `config.pixel_width = 1080`, `config.pixel_height = 1920`, `config.frame_rate = 30` and the vertical world bounds for the final render, omitting `-ql`. Prefer studio fonts and Text. Check for a TeX installation before using MathTex.

## Real footage and inserts

Conform phone rotation and variable frame rate first. Track the clean plane on a privacy-safe copy. Specify a textured rectangle in pixels on frame zero. For a changing display, include stable bezel features and verify the motion actually follows the device.

```sh
"$LAB/.venv/bin/python" "$TOOLS/track.py" "$SHOT" corners.json --rect "$X" "$Y" "$WIDTH" "$HEIGHT"
```

The OpenCV helper returns top-left, top-right, bottom-right and bottom-left points, timestamps and inlier counts. Exit 2 can indicate a bad input or tracking loss. Inspect stderr, the last valid frame and `stop_reason` if a file exists. Trim or reacquire on loss. Verify position on every change in direction and at occlusions, then apply the perspective transform, masks, glare and motion blur. Match final frames to the edited voice and music cues. Avoid treating a plane as a full camera solve.

## Optional technologies

For this kit, HyperFrames handles composition and Librosa handles musical cues. Remotion and Essentia are outside the installed stack. Before adopting a different renderer or music library, check project fit, disk budget, [Remotion’s licence](https://www.remotion.dev/license) and [Essentia’s licensing terms](https://essentia.upf.edu/licensing_information.html) as applicable. Keep any guide recordings and unapproved media private.

## Glint product shots

Use [Glint](https://github.com/flxrnc/glint) to film a single physical object. Work inside a fresh private version folder. The wrapper pins the upstream archive by commit and SHA-256, keeps MIT notices and isolates its Python packages from the studio. Run setup once on a new Mac with Python 3.11, curl and internet access. It installs the headless Chromium shell and tests WebGL2. The cache defaults to `~/Library/Caches/bmm/glint` and can be relocated with `BMM_GLINT_CACHE`.

```sh
GL="$BMM_SKILLS/bmm-motion/scripts/glint.py"
python3 "$GL" setup
python3 "$GL" doctor
python3 "$GL" path
python3 "$GL" shot "$NEW_SHOT" "$FRAME_COUNT"
cd "$NEW_SHOT"
```

The shot command creates a 1080 × 1920 launch template at 30 fps. Replace its example and brief. Adjust the camera, shutter, sampling and duration in the editable scene and `film.json`. For a loop set `loop` true and design a continuous seam. Use the local engine, camera and lighting references under the printed skill path. Import authorised meshes and textures locally. Bake procedural finishes with Blender if export loses detail. Register actual contacts or clearance rules with the engine. Place sounds with `F.cue` and keep the master edit's chosen music.

```sh
python3 "$GL" stills "$KEY_TIMES" --n 4 --res half
python3 "$GL" preview --res half --sub 1
python3 "$GL" events
python3 "$GL" time
python3 "$GL" final
python3 "$GL" encode
```

Use comma-separated seconds for `KEY_TIMES`. Inspect physical contact, motion, material, silhouette and label legibility. Budget the render from `time` and change sampling deliberately. Resume the same render with `final`. Use a fresh version for changed picture. Check `out/conflicts.json` and feed `out/film_silent.mp4` plus `out/audio/events.json` to the edit. Keep the actual UI and your own ending in the parent film. Preserve `GLINT-LICENSE` and `engine/vendor/LICENSE` with redistributed source. A scripted product shot is an illustration. Use native evidence for walkthroughs.
