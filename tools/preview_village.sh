#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build
sources=(main/village.c main/paint.c components/bsp/src/bsp_display_rounding.c)
flags=(-std=c11 -O2 -Wall -Wextra -Werror -Imain -Icomponents/bsp/src)
"${CC:-cc}" "${flags[@]}" -fsanitize=address,undefined -fno-sanitize-recover=all \
    tests/test_paint.c "${sources[@]}" -o build/test_paint
build/test_paint --stress
"${CC:-cc}" "${flags[@]}" tools/preview_village.c "${sources[@]}" -o build/village_movie
build/village_movie | ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb565be -s 240x320 -r 50 -i - \
  -vf 'scale=720:960:flags=neighbor,format=yuv444p' -c:v libx264 -crf 10 -pix_fmt yuv420p -movflags +faststart build/village.mp4
build/village_movie short | ffmpeg -loglevel error -y -f rawvideo -pix_fmt rgb565be -s 240x320 -r 50 -i - \
  -vf "select='eq(n,0)+eq(n,55)+eq(n,182)+eq(n,192)+eq(n,226)+eq(n,410)',tile=3x2,scale=1440:1280:flags=neighbor" \
  -frames:v 1 build/contact.png
