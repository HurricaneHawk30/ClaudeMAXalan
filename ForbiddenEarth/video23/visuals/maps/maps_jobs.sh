#!/bin/bash
# map zooms for video23 (10 towns with rules); JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} ${12:+--dashed} ${13:+--source="${13}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job -98.3298 42.8297 "United States of America" "MONOWI" "NEBRASKA, USA" frames_monowi "USA" 60 &
job -84.6155 34.0234 "United States of America" "KENNESAW" "GEORGIA, USA" frames_kennesaw "USA" 60; wait
job -2.3630 49.4308 "Guernsey" "SARK" "CHANNEL ISLANDS" frames_sark "CHANNEL ISLANDS" 40 &
job 134.4020 33.8880 "Japan" "KAMIKATSU" "TOKUSHIMA, JAPAN" frames_kamikatsu "" 60; wait
job 7.4276 43.7396 "Monaco" "MONTE CARLO" "MONACO" frames_monaco "MONACO" 20 &
job -148.6837 60.7731 "United States of America" "WHITTIER" "ALASKA, USA" frames_whittier "USA" 60; wait
job -79.8398 38.4329 "United States of America" "GREEN BANK" "WEST VIRGINIA, USA" frames_green_bank "USA" 60 &
job -58.9637 -62.2006 "Antarctica" "VILLA LAS ESTRELLAS" "KING GEORGE ISLAND, ANTARCTICA" frames_villa_las_estrellas "ANTARCTICA" 150; wait
job 15.6267 78.2232 "Norway" "LONGYEARBYEN" "SVALBARD, NORWAY" frames_longyearbyen "SVALBARD" 150 &
job 130.1050 34.2440 "Japan" "OKINOSHIMA" "FUKUOKA, JAPAN" frames_okinoshima "" 120; wait
echo MAPS23DONE
