#!/bin/sh
# SPDX-License-Identifier: AGPL-3.0-or-later
# Writes assets/tag.txt, the build tag in the goggles' menu and log: branch and commit, "+" with changes not committed.
# Run it before your own `tg dev build` or `tg dev pack`. git ignores the file; without it the build shows no tag.
# mod.json takes it with "assets/t*.[rt]*" (tile.rgba and tag.txt), as an entry that finds no file would stop the build.
set -eu
cd "$(dirname "$0")/.."
branch=$(git rev-parse --abbrev-ref HEAD)
[ "$branch" != HEAD ] || branch=commit
dirty=
[ -z "$(git status --porcelain --untracked-files=no)" ] || dirty=+
printf '%.20s %s%s\n' "${1:-$branch}" "$(git rev-parse --short=7 HEAD)" "$dirty" > assets/tag.txt
cat assets/tag.txt
