#!/usr/bin/env bash

# Local skill registry — used by npx skills and manual skill discovery
declare -A SKILLS=(
  [open-vision]="skills/open-vision/SKILL.md"
)

if [[ $# -eq 0 ]]; then
  echo "Usage: source ./skill.sh <skill-name>"
  echo "Available skills: ${!SKILLS[@]}"
else
  echo "${SKILLS[$1]}"
fi
