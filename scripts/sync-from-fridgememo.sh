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

cp "$FRIDGE_DIR/previewer/shared-models.js" "$ROOT_DIR/catalog-v2/runtime/"

cp "$FRIDGE_DIR/entry/src/main/resources/rawfile/pet3d/"* "$ROOT_DIR/xiaotie-studio/pet3d/"

cp "$FRIDGE_DIR/entry/src/main/ets/model/PetStateMachine.ets" \
   "$FRIDGE_DIR/entry/src/main/ets/model/PetWeatherProps3D.ets" \
   "$FRIDGE_DIR/entry/src/main/ets/model/PetTemplatePerformance.ets" \
   "$ROOT_DIR/xiaotie-studio/specs/"

echo "Synced the shared schedule models and XiaoTie 3D assets into $ROOT_DIR. The approved template manifest was not changed."
