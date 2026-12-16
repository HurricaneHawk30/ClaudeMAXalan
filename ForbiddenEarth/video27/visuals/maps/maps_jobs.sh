#!/bin/bash
# map zooms for video27 (ground swallowed everything); JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job 109.4300 30.6300 "China" "XIAOZHAI TIANKENG" "CHONGQING, CHINA" frames_xiaozhai "CHINA" 300 &
job -64.2200 4.5500 "Venezuela" "SIMA HUMBOLDT" "SARISARIÑAMA, VENEZUELA" frames_sima_humboldt "VENEZUELA" 300; wait
job -81.3500 28.5980 "United States of America" "WINTER PARK" "FLORIDA, USA" frames_winter_park "USA" 120 &
job -90.5200 14.6520 "Guatemala" "GUATEMALA CITY" "GUATEMALA" frames_guatemala "GUATEMALA" 120; wait
job -98.3700 19.1200 "Mexico" "SANTA MARÍA ZACATEPEC" "PUEBLA, MEXICO" frames_zacatepec "MEXICO" 150 &
job -91.1400 30.0000 "United States of America" "BAYOU CORNE" "LOUISIANA, USA" frames_bayou_corne "USA" 120; wait
job 56.8000 59.4100 "Russia" "BEREZNIKI" "PERM KRAI, RUSSIA" frames_berezniki "RUSSIA" 300 &
job 134.7700 67.5800 "Russia" "BATAGAIKA CRATER" "YAKUTIA, RUSSIA" frames_batagaika "RUSSIA" 600; wait
job 58.4400 40.2500 "Turkmenistan" "DARVAZA CRATER" "KARAKUM DESERT, TURKMENISTAN" frames_darvaza "TURKMENISTAN" 400 &
job -91.9800 29.9800 "United States of America" "LAKE PEIGNEUR" "LOUISIANA, USA" frames_peigneur "USA" 120; wait
echo MAPS27DONE
