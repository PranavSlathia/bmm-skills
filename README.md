# Build Me Maybe skills

Skills for making short videos with Claude Code, Codex and other coding agents: animation styles, motion shots, timing, music, voice edits, memes and product demos.

## Install or update

Paste this in a terminal. Paste it again any time to get the latest version.

```sh
curl -fsSL https://raw.githubusercontent.com/PranavSlathia/bmm-skills/main/install.sh | bash
```

Tested on macOS. It uses only bash, curl and tar, so Linux and Windows with WSL should work too. It adds links in `~/.agents/skills` (Codex, Cursor, Gemini CLI and others) and `~/.claude/skills` (Claude Code). It needs no account and never uses `sudo`. If you already have a skill with the same name, yours stays. If you edit an installed skill, the next update saves your version in `~/.bmm-skills` first.

Restart your agent, then ask for a skill by name.

## What is inside

| Skill | Use it to |
| --- | --- |
| `bmm-style` | Follow a measured animation style, or study a new one from a reference. Includes the low-poly cutscene sitcom and the blocky workplace skit |
| `bmm-motion` | Build one motion shot, 3D prop or tracked insert with Blender, Three.js, Glint, OpenCV or Manim |
| `cinetic-studio` | Direct launch films, kinetic type and effects |
| `bmm-sync` | Time picture to speech, beats or lyrics |
| `bmm-music` | Compare songs against a cut, split stems and mix a transition |
| `bmm-voice` | Clean up your own recorded takes and keep captions and picture in time |
| `bmm-meme` | Research current meme formats and how an edit works |
| `bmm-meme-director` | Cut comedy edits from real footage |
| `bmm-walkthrough` | Plan, record and check a product demo |

Try this first:

> Use bmm-style to check which style fits my idea, then plan the shots.

The planning skills work straight away. Rendering, audio and 3D need extra tools. See the [setup guide](skills/bmm-motion/references/setup.md).

## Prefer the Skills CLI?

```sh
npx skills add PranavSlathia/bmm-skills -g
npx skills update -g
```

Use one method, not both.

## Remove

```sh
find ~/.agents/skills ~/.claude/skills -type l -lname "$HOME/.bmm-skills/*" -delete
rm -rf ~/.bmm-skills
```

## Suggest a change

Open an issue or a pull request. Only the owner can approve and merge one.

## Licence and credits

[MIT](LICENSE), except where a skill includes its own licence.

`cinetic-studio` is by [Leonxlnx](https://github.com/Leonxlnx/cinetic) under its own [MIT licence](skills/cinetic-studio/LICENSE.txt). Other sources are credited in [bmm-meme](skills/bmm-meme/references/sources.md) and [bmm-meme-director](skills/bmm-meme-director/references/origins.md). These licences cover the tools, not any footage or music you use with them.
