#!/bin/bash
# map zooms for video32 (animals outnumber people); JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
while ! grep -q MAPS31DONE /tmp/claude-0/s/698376213904/scratchpad/v31_maps.log; do sleep 20; done
job -76.4597 24.1844 "The Bahamas" "BIG MAJOR CAY" "EXUMA, THE BAHAMAS" frames_big_major_cay "THE BAHAMAS" 30 &
job 132.4797 33.7367 "Japan" "AOSHIMA" "EHIME, JAPAN" frames_aoshima "JAPAN" 40; wait
job 132.9925 34.3089 "Japan" "OKUNOSHIMA" "HIROSHIMA, JAPAN" frames_okunoshima "JAPAN" 40 &
job -59.95 43.93 "Canada" "SABLE ISLAND" "300 KM OFF NOVA SCOTIA" frames_sable_island "CANADA" 160 "-63.5752,44.6488,HALIFAX"; wait
job 103.0 46.8 "Mongolia" "MONGOLIA" "CENTRAL ASIA" frames_mongolia "MONGOLIA" 1800 &
job -97.7451 30.2617 "United States of America" "CONGRESS AVENUE BRIDGE" "AUSTIN, TEXAS" frames_congress_bridge "USA" 40; wait
job -170.28 57.15 "United States of America" "ST. PAUL ISLAND" "PRIBILOF ISLANDS, ALASKA" frames_st_paul "USA" 90 &
job -36.6 -54.35 "South Georgia and the Islands" "SOUTH GEORGIA" "SOUTH ATLANTIC" frames_south_georgia "SOUTH GEORGIA" 300; wait
job -177.37 28.21 "United States Minor Outlying Islands" "MIDWAY ATOLL" "NORTH PACIFIC" frames_midway "USA" 40 &
job 105.63 -10.49 "Indian Ocean Territories" "CHRISTMAS ISLAND" "INDIAN OCEAN, AUSTRALIA" frames_christmas_island "AUSTRALIA" 300 "106.85,-6.2,JAKARTA"; wait
echo MAPS32DONE
