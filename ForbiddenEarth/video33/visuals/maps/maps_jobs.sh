#!/bin/bash
# map zooms for video33 (vanished wonders); JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job 118.7856 32.0128 "China" "PORCELAIN TOWER" "NANJING, CHINA" frames_porcelain_tower "CHINA" 60 &
job 116.2985 40.0080 "China" "OLD SUMMER PALACE" "BEIJING, CHINA" frames_old_summer_palace "CHINA" 50; wait
job 38.2752 34.5476 "Syria" "TEMPLE OF BEL" "PALMYRA, SYRIA" frames_temple_of_bel "SYRIA" 80 &
job 67.8256 34.8323 "Afghanistan" "BAMIYAN" "BAMIYAN VALLEY, AFGHANISTAN" frames_bamiyan "AFGHANISTAN" 80; wait
job 27.4241 37.0379 "Turkey" "HALICARNASSUS" "MODERN BODRUM, TURKEY" frames_halicarnassus "TURKEY" 60 &
job 21.6300 37.6380 "Greece" "OLYMPIA" "PELOPONNESE, GREECE" frames_zeus_olympia "GREECE" 60; wait
job 28.2264 36.4510 "Greece" "RHODES" "ISLAND OF RHODES, GREECE" frames_colossus_rhodes "GREECE" 60 &
job 29.8856 31.2140 "Egypt" "ALEXANDRIA" "PHAROS ISLAND, EGYPT" frames_lighthouse_alexandria "EGYPT" 50; wait
job 27.3637 37.9497 "Turkey" "EPHESUS" "NEAR SELCUK, TURKEY" frames_temple_of_artemis "TURKEY" 60 &
job 44.4209 32.5363 "Iraq" "BABYLON" "ON THE EUPHRATES, IRAQ" frames_hanging_gardens "IRAQ" 600 "43.1525,36.3594,NINEVEH"; wait
echo MAPS33DONE
