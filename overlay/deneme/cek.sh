#!/bin/zsh
# Calisan maskotu dener. Yalniz maskotun kendi cizimini kaydeder, ekranin geri kalanini degil.
#   cek.sh gonder karakter:loki     bildirim gonderir (yardimci:3, efekt, jump, tirman, resim, durum adi...)
#   cek.sh resim cikti.png          o anki cizimi kirpip kaydeder, durumu yazar
set -e
D=${0:A:h}; A=$D/../build/arac
[[ -x $A && $A -nt $D/arac.swift ]] || swiftc -O $D/arac.swift -o $A
if [[ $1 == gonder ]]; then $A gonder $2; exit; fi
rm -f $TMPDIR/grogu-resim.png; $A gonder resim; sleep 0.8
cat $TMPDIR/grogu-durum.txt; echo
python3 - $TMPDIR/grogu-resim.png $2 <<'P'
import sys
from PIL import Image
im = Image.open(sys.argv[1]).convert('RGBA')
bg = Image.new('RGBA', im.size, (150, 168, 190, 255)); bg.alpha_composite(im)
bg = bg.crop(im.getbbox()).convert('RGB'); bg.thumbnail((1500, 1500)); bg.save(sys.argv[2])
P
