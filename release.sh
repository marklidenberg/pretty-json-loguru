#!/bin/bash
# - Bump the version, tag and push it, publish to PyPI
#     ./release.sh [patch|minor|major]    patch by default; UV_PUBLISH_TOKEN from .env

set -euo pipefail
cd "$(dirname "$0")"

BUMP="${1:-patch}"
case "$BUMP" in
    patch|minor|major) ;;
    *) echo "usage: ./release.sh [patch|minor|major]"; exit 1 ;;
esac

# - Only a clean main

[ "$(git branch --show-current)" = main ] || { echo "ERROR: not on main"; exit 1; }
[ -z "$(git status --porcelain)" ] || { echo "ERROR: the working tree is dirty"; exit 1; }

# - Bump, commit, tag, push

VERSION="$(uv version --bump "$BUMP" --short)"
git commit -qm "chore: release-$VERSION" -- pyproject.toml uv.lock
git tag -a "release-$VERSION" -m "chore: release-$VERSION"
git push --follow-tags

# - Build and publish

set -a; [ -f .env ] && . ./.env; set +a
rm -rf dist
uv build
uv publish
echo "Published $VERSION"
