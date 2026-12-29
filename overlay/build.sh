#!/bin/sh
# GroguOverlay'i derler: build/GroguOverlay
set -e
cd "$(dirname "$0")"
mkdir -p build
swiftc -O -swift-version 5 \
  -framework AppKit -framework QuartzCore -framework ImageIO \
  main.swift karakterler.swift -o build/GroguOverlay
echo "derlendi: $(pwd)/build/GroguOverlay"
