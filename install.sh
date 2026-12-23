#!/usr/bin/env bash
# Build Me Maybe skills for Claude Code, Codex and other agents.
# Run it once to install. Run the same command again to update.
#
#   curl -fsSL https://raw.githubusercontent.com/PranavSlathia/bmm-skills/main/install.sh | bash
#
# It needs curl and tar. It never uses sudo and never replaces a skill it did not install.
set -euo pipefail

SOURCE="${BMM_SKILLS_SOURCE:-https://codeload.github.com/PranavSlathia/bmm-skills/tar.gz/refs/heads/main}"
HOME_DIR="$HOME/.bmm-skills"
LIBRARY="$HOME_DIR/library"
work=""

say() { printf '%s\n' "$*"; }
stop() { printf 'Stopped. %s\n' "$*" >&2; exit 1; }

# The owner's machines hold the full set and update it with their own command.
owner_command() {
  local command=""
  if [ -f "$HOME/.config/bmm-skills/master" ]; then command="$(head -n 1 "$HOME/.config/bmm-skills/master")"; fi
  if [ ! -x "$command" ]; then command="$(command -v bmm-skills || true)"; fi
  [ -n "$command" ] && [ -x "$command" ] && printf '%s' "$command"
}

fingerprint() {
  (cd "$1" && find . -type f ! -name .installed ! -name .DS_Store ! -path '*/__pycache__/*' -exec cksum {} + | LC_ALL=C sort -k 3)
}

main() {
  local owner fresh skill name folder here added=0 kept="" count=0
  if owner="$(owner_command)"; then
    say "Owner setup found. Updating the full set."
    exec "$owner" update
  fi
  command -v curl >/dev/null || stop "curl is missing."
  command -v tar >/dev/null || stop "tar is missing."

  work="$(mktemp -d)"
  trap '[ -z "$work" ] || rm -rf "$work"' EXIT
  curl -fsSL --retry 2 "$SOURCE" -o "$work/library.tgz" || stop "Could not download the library. Nothing was changed."
  mkdir "$work/open"
  tar -xzf "$work/library.tgz" -C "$work/open" || stop "The download was incomplete. Nothing was changed."
  fresh="$(find "$work/open" -mindepth 1 -maxdepth 1 -type d | head -n 1)"
  [ -d "$fresh/skills" ] || stop "The download has no skills in it. Nothing was changed."
  for skill in "$fresh"/skills/*/; do
    [ -f "$skill/SKILL.md" ] || stop "A skill in the download is incomplete. Nothing was changed."
  done

  mkdir -p "$HOME_DIR"
  if [ -d "$LIBRARY" ]; then
    if [ -f "$LIBRARY/.installed" ] && [ "$(fingerprint "$LIBRARY")" = "$(cat "$LIBRARY/.installed")" ]; then
      rm -rf "$LIBRARY"
    else
      name="edited-$(date +%Y%m%d-%H%M%S)"
      mv "$LIBRARY" "$HOME_DIR/$name"
      say "You had edited these skills. Your version is saved in ~/.bmm-skills/$name"
    fi
  fi
  mv "$fresh" "$LIBRARY"
  fingerprint "$LIBRARY" > "$work/installed"
  mv "$work/installed" "$LIBRARY/.installed"

  # ~/.agents/skills serves Codex, Cursor, Gemini CLI and others. Claude Code has its own folder.
  for folder in "$HOME/.agents/skills" "$HOME/.claude/skills"; do
    mkdir -p "$folder"
    for skill in "$LIBRARY"/skills/*/; do
      name="$(basename "$skill")"
      here="$folder/$name"
      if [ -L "$here" ] && [ "$(readlink "$here")" = "$LIBRARY/skills/$name" ]; then
        continue
      elif [ -e "$here" ] || [ -L "$here" ]; then
        kept="$kept ${here/#$HOME/~}"
        continue
      fi
      ln -s "$LIBRARY/skills/$name" "$here"
      added=$((added + 1))
    done
    # Drop links to skills that have left the library.
    for here in "$folder"/*; do
      if [ -L "$here" ] && [ ! -e "$here" ]; then
        case "$(readlink "$here")" in "$LIBRARY"/skills/*) rm "$here" ;; esac
      fi
    done
  done

  say ""
  for skill in "$LIBRARY"/skills/*/; do
    say "  $(basename "$skill")"
    count=$((count + 1))
  done
  say ""
  if [ "$added" -gt 0 ]; then say "$count skills installed for Claude Code and Codex."; else say "$count skills updated."; fi
  if [ -n "$kept" ]; then say "Kept your own version of:$kept"; fi
  say "Restart Claude Code or Codex, then ask it to use one by name. Run this command again any time to update."
}

main "$@"
