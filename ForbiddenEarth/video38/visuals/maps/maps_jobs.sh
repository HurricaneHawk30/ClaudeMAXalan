#!/bin/bash
# map zooms for video38 (extreme amusement parks); place left of centre, label right, so the coaster profile stays clear; JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job 12.5757 55.7761 'Denmark' 'BAKKEN' 'KLAMPENBORG, DENMARK' frames_bakken 'DENMARK' 60 '12.5683,55.6761,COPENHAGEN' 13.1427,55.7761 right &
job -3.0545 53.7925 'United Kingdom' 'BLACKPOOL' 'LANCASHIRE, ENGLAND' frames_blackpool 'UNITED KINGDOM' 150 '' -1.7048,53.7925 right &
job -74.5099 41.1879 'United States of America' 'ACTION PARK' 'VERNON, NEW JERSEY' frames_action_park 'USA' 150 '-74.4404,40.1376,JACKSON' -73.4504,41.1879 right; wait
job 19.4084 49.9963 'Poland' 'ENERGYLANDIA' 'ZATOR, POLAND' frames_energylandia 'POLAND' 80 '' 20.0699,49.9963 right &
job 136.7334 35.0303 'Japan' 'NAGASHIMA' 'KUWANA, JAPAN' frames_nagashima 'JAPAN' 80 '136.9066,35.1815,NAGOYA' 137.2527,35.0303 right &
job -74.4404 40.1376 'United States of America' 'GREAT ADVENTURE' 'JACKSON, NEW JERSEY' frames_great_adventure 'USA' 150 '-74.5099,41.1879,VERNON' -73.3975,40.1376 right; wait
job -82.6835 41.4822 'United States of America' 'CEDAR POINT' 'SANDUSKY, OHIO' frames_cedar_point 'USA' 80 '' -82.1159,41.4822 right &
job -115.1555 36.1475 'United States of America' 'THE STRAT' 'LAS VEGAS, NEVADA' frames_the_strat 'USA' 60 '' -114.7606,36.1475 right &
job 54.6073 24.4837 'United Arab Emirates' 'FERRARI WORLD' 'YAS ISLAND, ABU DHABI' frames_ferrari_world 'UAE' 80 '55.2708,25.2048,DUBAI' 55.0745,24.4837 right; wait
job 46.28 24.58 'Saudi Arabia' 'QIDDIYA' 'NEAR RIYADH, SAUDI ARABIA' frames_qiddiya 'SAUDI ARABIA' 120 '46.6753,24.7136,RIYADH' 46.9814,24.58 right; wait
echo MAPS38DONE
