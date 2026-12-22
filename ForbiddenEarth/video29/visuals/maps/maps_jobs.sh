#!/bin/bash
# map zooms for video29 (physics seems broken); JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job -64.8600 46.1370 "Canada" "MAGNETIC HILL" "NEW BRUNSWICK, CANADA" frames_magnetic_hill "CANADA" 200 &
job -115.7200 34.8900 "United States of America" "KELSO DUNES" "CALIFORNIA, USA" frames_kelso_dunes "USA" 200; wait
job 10.6160 51.8000 "Germany" "BROCKEN" "HARZ, GERMANY" frames_brocken "GERMANY" 150 &
job -1.8720 53.3850 "United Kingdom" "KINDER DOWNFALL" "DERBYSHIRE, ENGLAND" frames_kinder_downfall "UK" 150; wait
job -87.5800 20.1400 "Mexico" "CENOTE ANGELITA" "YUCATÁN, MEXICO" frames_cenote_angelita "MEXICO" 200 &
job 139.5500 -17.7400 "Australia" "BURKETOWN" "QUEENSLAND, AUSTRALIA" frames_morning_glory "AUSTRALIA" 400; wait
job -78.7500 42.7000 "United States of America" "ETERNAL FLAME FALLS" "NEW YORK, USA" frames_eternal_flame "USA" 150 &
job 162.2700 -77.7200 "Antarctica" "BLOOD FALLS" "TAYLOR GLACIER, ANTARCTICA" frames_blood_falls "ANTARCTICA" 300; wait
job -117.5600 36.6800 "United States of America" "RACETRACK PLAYA" "DEATH VALLEY, USA" frames_racetrack_playa "USA" 150 &
job -74.7200 -8.8100 "Peru" "BOILING RIVER" "HUÁNUCO, PERU" frames_boiling_river "PERU" 300; wait
echo MAPS29DONE
