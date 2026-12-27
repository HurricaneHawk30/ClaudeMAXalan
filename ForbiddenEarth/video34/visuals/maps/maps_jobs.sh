#!/bin/bash
# map zooms for video34 (time is broken); JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job -110.60 35.90 "United States of America" "NAVAJO & HOPI LANDS" "NORTHEAST ARIZONA, USA" frames_arizona "USA" 300 &
job 85.3240 27.7172 "Nepal" "KATHMANDU" "NEPAL" frames_nepal "NEPAL" 250 "86.3361,27.9533,GAURI SHANKAR"; wait
job 128.883 -31.676 "Australia" "EUCLA" "WESTERN AUSTRALIA" frames_eucla "AUSTRALIA" 350 "125.483,-32.267,CAIGUNA" &
job -176.55 -43.95 "New Zealand" "CHATHAM ISLANDS" "NEW ZEALAND" frames_chatham_islands "NEW ZEALAND" 900 "172.636,-43.532,CHRISTCHURCH"; wait
job 159.080 -31.550 "Australia" "LORD HOWE ISLAND" "NEW SOUTH WALES, AUSTRALIA" frames_lord_howe "AUSTRALIA" 900 "151.209,-33.868,SYDNEY" &
job 87.6168 43.8256 "China" "URUMQI" "XINJIANG, CHINA" frames_xinjiang "CHINA" 3200 "116.397,39.909,BEIJING"; wait
job 8.5940 59.8790 "Norway" "RJUKAN" "TELEMARK, NORWAY" frames_rjukan "NORWAY" 60 &
job -156.789 71.290 "United States of America" "UTQIAGVIK" "ALASKA, USA" frames_utqiagvik "USA" 400; wait
job 0.0 -89.99 "Antarctica" "SOUTH POLE" "AMUNDSEN-SCOTT STATION" frames_south_pole "ANTARCTICA" 1500 &
job -171.761 -13.833 "Samoa" "APIA" "SAMOA" frames_samoa "SAMOA" 250 "-170.702,-14.279,AMERICAN SAMOA"; wait
echo MAPS34DONE
