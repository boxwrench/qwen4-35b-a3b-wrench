#!/usr/bin/env bash
# make-brief.sh <env> <format> [ids...]
#
# Prints the final brief to stdout: base brief plus each addendum,
# verbatim, one paragraph per file, blank line between paragraphs.
# Writes the exact brief text plus a one-line recipe to
# results/briefs/<env>-<format>-<ids>.txt so the run is reproducible.
#
#   env:    space | coast | valley | desert | arctic | tank | reef | deepsea
#   format: F3D | BL | UN | GD
#   ids:    any of Q1 C1 S1 K1 U1 G1 ENV (ENV picks
#           prompts/addenda/env/<env>-<format>.txt when it exists,
#           else prompts/addenda/env/<env>.txt).
#           None means the base alone.
#
# Examples:
#   bash scripts/make-brief.sh space F3D
#   bash scripts/make-brief.sh space F3D Q1 C1 ENV
#
# The script only reads and writes text files. It prints help with --help.
set -u

if [ "${1:-}" = "--help" ] || [ "${1:-}" = "-h" ]; then
  echo "usage: make-brief.sh <env> <format> [ids...]"
  echo "  env:    space coast valley desert arctic tank reef deepsea"
  echo "  format: F3D BL UN GD"
  echo "  ids:    Q1 C1 S1 K1 U1 G1 ENV (ENV picks env/<env>-<format>.txt when it exists)"
  exit 0
fi

if [ "$#" -lt 2 ]; then
  echo "usage: make-brief.sh <env> <format> [ids...]" >&2
  exit 2
fi

# Paths are derived from the script location. No cached or system paths.
SCRIPT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
BASE_DIR="$SCRIPT_DIR/prompts/base"
ADDENDA_DIR="$SCRIPT_DIR/prompts/addenda"
ENV_DIR="$ADDENDA_DIR/env"
OUT_DIR="$SCRIPT_DIR/results/briefs"

ENV_NAME="$(printf '%s' "$1" | tr '[:upper:]' '[:lower:]')"
FORMAT_NAME="$(printf '%s' "$2" | tr '[:lower:]' '[:upper:]')"

case "$ENV_NAME" in
  space|coast|valley|desert|arctic|tank|reef|deepsea) ;;
  *) echo "unknown env: $1 (expected space|coast|valley|desert|arctic|tank|reef|deepsea)" >&2; exit 2 ;;
esac
case "$FORMAT_NAME" in
  F3D|BL|UN|GD) ;;
  *) echo "unknown format: $2 (expected F3D|BL|UN|GD)" >&2; exit 2 ;;
esac

BASE_FILE="$BASE_DIR/$ENV_NAME-$FORMAT_NAME.txt"
if [ ! -f "$BASE_FILE" ]; then
  echo "missing base brief: prompts/base/$ENV_NAME-$FORMAT_NAME.txt" >&2
  exit 2
fi

# Collect addendum files in the order requested (ids normalised to upper case).
IDS=()
ADD_FILES=()
if [ "$#" -gt 2 ]; then
  shift 2
  for raw in "$@"; do
    id="$(printf '%s' "$raw" | tr '[:lower:]' '[:upper:]')"
    case "$id" in
      Q1) f="$ADDENDA_DIR/Q1-quality-push.txt" ;;
      C1) f="$ADDENDA_DIR/C1-craft-cues.txt" ;;
      S1) f="$ADDENDA_DIR/S1-structure.txt" ;;
      K1) f="$ADDENDA_DIR/K1-self-critique.txt" ;;
      U1) f="$ADDENDA_DIR/U1-unity-craft.txt" ;;
      G1) f="$ADDENDA_DIR/G1-godot-craft.txt" ;;
      ENV)
        if [ -f "$ENV_DIR/$ENV_NAME-$FORMAT_NAME.txt" ]; then
          f="$ENV_DIR/$ENV_NAME-$FORMAT_NAME.txt"
        else
          f="$ENV_DIR/$ENV_NAME.txt"
        fi
        ;;
      L0|BASE|NONE) continue ;;   # L0 = the base brief alone
      *) echo "unknown addendum id: $raw (expected Q1|C1|S1|K1|U1|G1|ENV)" >&2; exit 2 ;;
    esac
    if [ ! -f "$f" ]; then
      echo "missing addendum file for id $id" >&2
      exit 2
    fi
    IDS+=("$id")
    ADD_FILES+=("$f")
  done
fi

# Build the brief: base, then each addendum, verbatim, blank line between.
brief="$(cat "$BASE_FILE")"
for f in "${ADD_FILES[@]:-}"; do
  # shellcheck disable=SC2086
  [ -z "$f" ] && continue
  brief="$brief

$(cat "$f")"
done

if [ "${#IDS[@]}" -eq 0 ]; then
  ids_label="base"
  recipe="# recipe: $ENV_NAME $FORMAT_NAME"
else
  ids_label="$(IFS=-; echo "${IDS[*]}")"
  recipe="# recipe: $ENV_NAME $FORMAT_NAME ${IDS[*]}"
fi

mkdir -p "$OUT_DIR"
OUT_FILE="$OUT_DIR/$ENV_NAME-$FORMAT_NAME-$ids_label.txt"
{
  printf '%s\n' "$brief"
  printf '%s\n' "$recipe"
} > "$OUT_FILE"

printf '%s\n' "$brief"
