#!/usr/bin/env bash
# Отдельная рабочая копия (git worktree) на один рилс: параллельные агенты не мешают друг другу в git.
#   studio/worktree.sh NNN [доп. пути ...]      напр.: studio/worktree.sh 110b videos/110_budilnik
# Копия лёгкая (sparse): корень, scripts/, studio/, docs/, tests/, assets/ (кроме тяжёлого), свой videos/NNN_*/ и доп. пути.
# Ветка reel/NNN от свежего origin/main; story_make --ship коммитит в неё и пушит в main (git pull --rebase --no-autostash).
# Убрать после сдачи: git worktree remove ../wt/NNN && git branch -D reel/NNN
set -euo pipefail
N="${1:?номер рилса, напр. 137}"; shift || true
ROOT="$(git -C "$(dirname "$0")/.." rev-parse --show-toplevel)"
DEST="${STUDIO_WT_DIR:-$(dirname "$ROOT")/wt}/$N"
if [ -d "$DEST" ]; then echo "уже есть: $DEST"; echo "$DEST"; exit 0; fi
git -C "$ROOT" fetch -q origin main
git -C "$ROOT" worktree add -q --no-checkout -B "reel/$N" "$DEST" origin/main
cd "$DEST"
git sparse-checkout init --no-cone
{
  echo '/*'
  echo '!/*/'
  for d in scripts studio docs tests look .claude assets/sfx assets/story_cta assets/fonts; do echo "/$d/"; done
  echo "/videos/${N}_*/"
  for p in "$@"; do echo "/${p#/}/"; done
} > "$(git rev-parse --git-path info/sparse-checkout)"
git checkout -q "reel/$N"
[ -f "$ROOT/.env" ] && [ ! -e .env ] && ln -s "$ROOT/.env" .env      # ключ голоса — тот же, файл не копируется
echo "$DEST"
