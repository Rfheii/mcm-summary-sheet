#!/usr/bin/env bash
# Install the mcm-summary-sheet agent skill.
#
#   ./install.sh                          # from a checkout
#   curl -fsSL <raw>/install.sh | bash    # remote one-liner
#
# Env:
#   SKILL_DIR  destination (default: first existing skills dir, else ~/.agents/skills/mcm-summary-sheet)
#   REPO       git url used when not running inside a checkout
set -euo pipefail

SKILL_NAME="mcm-summary-sheet"
REPO="${REPO:-https://github.com/Rfheii/mcm-summary-sheet.git}"

detect_skill_root() {
    local d
    for d in "${CLAUDE_CONFIG_DIR:+$CLAUDE_CONFIG_DIR/skills}" \
             "$HOME/.claude/skills" "$HOME/.agents/skills" "$HOME/.dsh/skills" \
             "$HOME/.cursor/skills" "$HOME/.codex/skills"; do
        [ -n "$d" ] && [ -d "$d" ] && { printf '%s' "$d"; return; }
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

cleanup=""
trap '[ -n "$cleanup" ] && rm -rf "$cleanup"' EXIT

# --- locate source -----------------------------------------------------------
if [ -n "${BASH_SOURCE[0]:-}" ] && [ -f "$(dirname "${BASH_SOURCE[0]}")/SKILL.md" ]; then
    SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    say "  source: local folder ($SRC)"
else
    TMP="$(mktemp -d)"
    cleanup="$TMP"
    if command -v git >/dev/null 2>&1; then
        say "  source: cloning $REPO"
        git clone --depth 1 --quiet "$REPO" "$TMP/skill"
    else
        warn "git not found, trying tarball"
        base="${REPO%.git}"
        curl -fsSL "$base/archive/refs/heads/main.tar.gz" | tar -xz -C "$TMP"
        mv "$TMP"/*/ "$TMP/skill" 2>/dev/null || true
    fi
    SRC="$TMP/skill"
fi

# --- guard -------------------------------------------------------------------
if [ -e "$TARGET" ]; then
    if [ -f "$TARGET/SKILL.md" ]; then
        if [ "${FORCE:-0}" != "1" ]; then
            warn "already installed at $TARGET (set FORCE=1 to overwrite)"
            exit 0
        fi
        rm -rf "$TARGET"
    else
        warn "refusing to delete $TARGET: no SKILL.md inside"
        exit 1
    fi
fi

# --- copy --------------------------------------------------------------------
mkdir -p "$TARGET"
( cd "$SRC" && tar --exclude=.git -cf - . ) | ( cd "$TARGET" && tar -xf - )

[ -f "$TARGET/SKILL.md" ] || { warn "install failed: SKILL.md missing"; exit 1; }
say "  installed: $TARGET/SKILL.md"

# --- deps --------------------------------------------------------------------
if command -v python3 >/dev/null 2>&1 || command -v python >/dev/null 2>&1; then
    PY="$(command -v python3 || command -v python)"
    if "$PY" -c "import docx, PIL" 2>/dev/null; then
        say "  deps     : python-docx + Pillow OK"
    else
        warn "deps missing -> $PY -m pip install -r \"$TARGET/requirements.txt\""
    fi
else
    warn "python not found -> install Python 3.9+, then pip install -r requirements.txt"
fi

say ""
say "  Done. Open a NEW conversation and type  /$SKILL_NAME"
say "  (the / menu is cached per session, so a fresh chat is required)"
say ""
