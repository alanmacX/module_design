#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
FRIDGE_DIR="${1:-$ROOT_DIR/../FridgeMemo}"

if [ ! -d "$FRIDGE_DIR/previewer" ]; then
  echo "FridgeMemo directory not found at: $FRIDGE_DIR" >&2
  exit 1
fi

echo "Building production previewer bundle in $FRIDGE_DIR ..."
(cd "$FRIDGE_DIR" && node previewer/build.cjs)

mkdir -p "$ROOT_DIR/catalog-v2/runtime" "$ROOT_DIR/xiaotie-studio/pet3d" "$ROOT_DIR/xiaotie-studio/specs"

cp "$FRIDGE_DIR/previewer/shared-models.js" \
   "$FRIDGE_DIR/previewer/shared-materials.js" \
   "$FRIDGE_DIR/previewer/capabilities.js" \
   "$FRIDGE_DIR/previewer/renderer.js" \
   "$FRIDGE_DIR/previewer/design-contract.js" \
   "$FRIDGE_DIR/design/template-release-2026-11-08/fixtures.js" \
   "$ROOT_DIR/catalog-v2/runtime/"

cp "$FRIDGE_DIR/entry/src/main/resources/rawfile/pet3d/"* "$ROOT_DIR/xiaotie-studio/pet3d/"

cp "$FRIDGE_DIR/entry/src/main/ets/model/PetStateMachine.ets" \
   "$FRIDGE_DIR/entry/src/main/ets/model/PetWeatherProps3D.ets" \
   "$FRIDGE_DIR/entry/src/main/ets/model/PetTemplatePerformance.ets" \
   "$FRIDGE_DIR/design/pet-timetable/README.md" \
   "$ROOT_DIR/xiaotie-studio/specs/"

echo "Synced 58 production templates and XiaoTie 3D studio assets into $ROOT_DIR."
