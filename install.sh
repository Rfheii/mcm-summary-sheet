#!/usr/bin/env bash
# Install the mcm-summary-sheet agent skill.
#
#   curl -fsSL https://raw.githubusercontent.com/Rfheii/mcm-summary-sheet/main/install.sh | bash
#   ./install.sh                          # from a checkout
#
# No git required: falls back to the GitHub archive over curl.
# Re-running overwrites the previous install (acts as an updater).
#
# Env:
#   SKILL_DIR  destination (default: first existing skills dir, else ~/.agents/skills/<name>)
#   REPO       git url used when the local folder is not available
set -euo pipefail

SKILL_NAME="mcm-summary-sheet"
REPO="${REPO:-https://github.com/Rfheii/mcm-summary-sheet.git}"

detect_skill_root() {
    local d
    for d in "${CLAUDE_CONFIG_DIR:+$CLAUDE_CONFIG_DIR/skills}" \
             "$HOME/.claude/skills" "$HOME/.agents/skills" "$HOME/.dsh/skills" \
             "$HOME/.cursor/skills" "$HOME/.codex/skills"; do
        if [ -n "$d" ] && [ -d "$d" ]; then printf '%s' "$d"; return; fi
    done
    printf '%s' "$HOME/.agents/skills"
}

TARGET="${SKILL_DIR:-$(detect_skill_root)/$SKILL_NAME}"

say()  { printf '%s\n' "$*"; }
warn() { printf '  ! %s\n' "$*" >&2; }

say ""
say "  mcm-summary-sheet installer"
say "  target: $TARGET"
say ""

TMP="$(mktemp -d 2>/dev/null || mktemp -d -t "$SKILL_NAME")"
cleanup() { rm -rf "$TMP"; }
trap cleanup EXIT

# --- resolve source ----------------------------------------------------------
SCRIPT_DIR=""
if [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "${BASH_SOURCE[0]}" ]; then
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
fi

if [ -n "$SCRIPT_DIR" ] && [ -f "$SCRIPT_DIR/SKILL.md" ] && [ "$SCRIPT_DIR" != "$TARGET" ]; then
    SRC="$SCRIPT_DIR"
    IS_LOCAL=1
    say "  source: local folder"
else
    IS_LOCAL=0
    SRC="$TMP/src"
    if command -v git >/dev/null 2>&1; then
        say "  source: cloning $REPO"
        if ! git clone --depth 1 --quiet "$REPO" "$SRC"; then
            printf '  git clone failed: %s\n' "$REPO" >&2
            exit 1
        fi
    else
        ARCHIVE="$(printf '%s' "$REPO" | sed -e 's/\.git$//' -e 's#^https://github.com/#https://codeload.github.com/#')/zip/refs/heads/main"
        say "  source: downloading archive"
        if ! curl -fsSL "$ARCHIVE" -o "$TMP/repo.zip"; then
            printf '  download failed: %s\n' "$ARCHIVE" >&2
            exit 1
        fi
        mkdir -p "$TMP/x"
        if command -v unzip >/dev/null 2>&1; then
            unzip -q "$TMP/repo.zip" -d "$TMP/x"
        elif command -v python3 >/dev/null 2>&1; then
            python3 -m zipfile -e "$TMP/repo.zip" "$TMP/x"
        else
            printf '  need unzip or python3 to extract the archive\n' >&2
            exit 1
        fi
        SRC="$(find "$TMP/x" -mindepth 1 -maxdepth 1 -type d -print -quit)"
        if [ -z "$SRC" ]; then
            if [ -f "$TMP/x/SKILL.md" ]; then SRC="$TMP/x"; else
                printf '  archive layout unexpected: SKILL.md not found\n' >&2
                exit 1
            fi
        fi
    fi
fi

# --- guard existing install --------------------------------------------------
if [ -e "$TARGET" ]; then
    if [ ! -f "$TARGET/SKILL.md" ]; then
        printf '  refusing to delete %s : no SKILL.md inside\n' "$TARGET" >&2
        exit 1
    fi
    if [ "$IS_LOCAL" = "1" ] && [ "${FORCE:-0}" != "1" ]; then
        warn "already installed. Re-run with FORCE=1 ./install.sh to overwrite."
        exit 0
    fi
    say "  updating existing install"
    rm -rf "$TARGET"
fi

mkdir -p "$TARGET"
(cd "$SRC" && tar cf - --exclude .git .) | (cd "$TARGET" && tar xf -)

if [ ! -f "$TARGET/SKILL.md" ]; then
    printf '  install failed: SKILL.md missing\n' >&2
    exit 1
fi

say "  installed: $TARGET/SKILL.md"

# --- dependency hint ---------------------------------------------------------
if command -v python3 >/dev/null 2>&1 && python3 -c "import docx, PIL" >/dev/null 2>&1; then
    say "  deps     : python-docx + Pillow OK"
else
    warn "python-docx / Pillow missing -> pip install -r \"$TARGET/requirements.txt\" (only needed to build docx)"
fi

say ""
say "  Done. Open a NEW conversation and type  /$SKILL_NAME"
say "  (the / menu is cached per session, so a fresh chat is required)"
say ""
