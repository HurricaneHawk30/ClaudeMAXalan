#!/bin/bash
# map zooms for video30 (countries that should not exist); JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
while pgrep -f "render.py edl.json" >/dev/null; do sleep 20; done
job -119.5900 39.2000 "United States of America" "MOLOSSIA" "NEVADA, USA" frames_molossia "USA" 150 &
job 7.6940 43.8260 "Italy" "SEBORGA" "LIGURIA, ITALY" frames_seborga "ITALY" 80; wait
job 25.2960 54.6810 "Lithuania" "UŽUPIS" "VILNIUS, LITHUANIA" frames_uzupis "LITHUANIA" 30 &
job 18.8700 45.7700 "Croatia,Serbia" "LIBERLAND" "ON THE DANUBE" frames_liberland "DANUBE" 40; wait
job -81.7800 24.5550 "United States of America" "KEY WEST" "FLORIDA KEYS, USA" frames_conch_republic "USA" 150 &
job 114.4700 -28.0800 "Australia" "HUTT RIVER" "WESTERN AUSTRALIA" frames_hutt_river "AUSTRALIA" 200; wait
job -178.9000 -23.6300 "Tonga,Fiji" "MINERVA REEFS" "SOUTH PACIFIC" frames_minerva "SOUTH PACIFIC" 600 &
job 12.6300 44.1700 "Italy" "ROSE ISLAND" "ADRIATIC SEA, ITALY" frames_rose_island "ITALY" 80; wait
job 1.4800 51.8950 "United Kingdom" "SEALAND" "NORTH SEA, OFF SUFFOLK" frames_sealand "UK" 80 &
job 12.4800 41.9050 "Italy" "ORDER OF MALTA" "ROME, ITALY" frames_order_of_malta "ITALY" 60; wait
echo MAPS30DONE
