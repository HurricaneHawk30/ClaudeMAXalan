#!/bin/bash
# map zooms for video22 (10 vanishings): last known place; routes as dashed lines from the start; JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} ${12:+--dashed} ${13:+--source="${13}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job -73.0943 42.9787 "United States of America" "GLASTENBURY MOUNTAIN" "VERMONT, USA" frames_bennington "USA" 40 &
job 101.3800 4.4700 "Malaysia" "CAMERON HIGHLANDS" "PAHANG, MALAYSIA" frames_cameron_highlands "" 80; wait
job 143.5100 -38.8600 "Australia" "CAPE OTWAY" "BASS STRAIT, AUSTRALIA" frames_bass_strait "" 400 "145.10,-37.98,MOORABBIN;143.87,-39.88,KING ISLAND" &
job -75.3000 35.1500 "United States of America" "DIAMOND SHOALS" "CAPE HATTERAS, NORTH CAROLINA" frames_diamond_shoals "USA" 80; wait
job -79.0000 29.5000 "United States of America" "FLIGHT 19" "ATLANTIC OCEAN" frames_bermuda_triangle "USA" 900 "-80.15,26.07,FORT LAUDERDALE" &
job -54.6000 -11.7000 "Brazil" "DEAD HORSE CAMP" "MATO GROSSO, BRAZIL" frames_mato_grosso "" 900 "-56.10,-15.60,CUIABA"; wait
job -176.6160 0.8070 "Kiribati" "HOWLAND ISLAND" "CENTRAL PACIFIC" frames_howland "PACIFIC OCEAN" 1200 "-174.52,-4.67,NIKUMARORO" &
job -7.5890 58.2880 "United Kingdom" "EILEAN MOR" "FLANNAN ISLES, SCOTLAND" frames_flannan "SCOTLAND" 120; wait
job -45.7800 60.8200 "Greenland" "HVALSEY" "SOUTH GREENLAND" frames_greenland "GREENLAND" 200 &
job -75.7100 35.9400 "United States of America" "ROANOKE ISLAND" "NORTH CAROLINA, USA" frames_roanoke "USA" 150 "-75.53,35.25,CROATOAN"; wait
echo MAPS22DONE
