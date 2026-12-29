#!/bin/sh
# GroguOverlay'i girişte açılacak şekilde kurar/günceller.
# Masaüstü klasörü macOS izni (TCC) istediği için ikili dosya ve kareler
# ~/Library/Application Support/GroguOverlay altına kopyalanır.
set -e
cd "$(dirname "$0")"
DEST="$HOME/Library/Application Support/GroguOverlay"
PLIST="$HOME/Library/LaunchAgents/com.huseyin.grogu-overlay.plist"
./build.sh
mkdir -p "$DEST"
cp build/GroguOverlay "$DEST/GroguOverlay"
rm -rf "$DEST/frames.new" && cp -R ../grogu/overlay-frames "$DEST/frames.new"
rm -rf "$DEST/frames" && mv "$DEST/frames.new" "$DEST/frames"
rm -rf "$DEST/karakterler.new" && cp -R ../karakterler/kareler "$DEST/karakterler.new"
rm -rf "$DEST/karakterler" && mv "$DEST/karakterler.new" "$DEST/karakterler"
sed "s#__DEST__#$DEST#g" com.huseyin.grogu-overlay.plist > "$PLIST"
plutil -lint "$PLIST" >/dev/null
launchctl bootout "gui/$(id -u)/com.huseyin.grogu-overlay" 2>/dev/null || true
pkill -f "build/GroguOverlay" 2>/dev/null || true
launchctl bootstrap "gui/$(id -u)" "$PLIST"
echo "kuruldu: $DEST (girişte otomatik açılır)"
