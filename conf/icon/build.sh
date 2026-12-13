#!/bin/sh
# Generates the icons in htdocs/ from htdocs/icon.svg and the two variants
# here: square.svg (full bleed, iOS rounds the corners itself) and
# maskable.svg (full bleed, the artwork inside the safe zone). The three
# share the artwork; change it in all of them. Needs ImageMagick.
set -eu
cd "$(dirname "$0")/../.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT

render() {
  magick -background none -density 600 "$1" -resize "$2x$2" -strip "$3"
}

render htdocs/icon.svg 32 htdocs/favicon.png
render htdocs/icon.svg 192 htdocs/icon-192.png
render htdocs/icon.svg 512 htdocs/icon-512.png
render conf/icon/square.svg 180 htdocs/apple-touch-icon.png
render conf/icon/maskable.svg 512 htdocs/icon-maskable-512.png
for size in 16 32 48; do
  render htdocs/icon.svg "$size" "$tmp/$size.png"
done
magick "$tmp/16.png" "$tmp/32.png" "$tmp/48.png" -type TrueColorAlpha htdocs/favicon.ico
