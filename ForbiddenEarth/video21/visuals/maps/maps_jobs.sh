#!/bin/bash
# map zooms for video21 (10 poisoned towns): town circle + pollution source marker (triangle = mine, square = plant); JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} ${12:+--dashed} ${13:+--source="${13}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job -85.8316 33.6598 "United States of America" "ANNISTON" "ALABAMA, USA" frames_anniston "USA" 20 "" "-85.849,33.662" "right" "" "-85.866,33.662,PCB PLANT,plant" &
job -115.5560 48.3880 "United States of America" "LIBBY" "MONTANA, USA" frames_libby "USA" 50 "" "-115.49,48.41" "left" "" "-115.420,48.430,VERMICULITE MINE,mine"; wait
job -94.8300 36.9870 "United States of America" "PICHER" "OKLAHOMA, USA" frames_picher "USA" 15 "" "-94.840,36.991" "right" "" "-94.851,36.996,LEAD MINES,mine" &
job -78.9440 43.0935 "United States of America" "LOVE CANAL" "NIAGARA FALLS, NEW YORK" frames_love_canal "USA" 10 "" "-78.947,43.090" "right" "" "-78.9530,43.0895,CHEMICAL DUMP,plant"; wait
job 28.4470 -14.4450 "Zambia" "KABWE" "ZAMBIA" frames_kabwe "" 25 "" "28.437,-14.460" "right" "" "28.428,-14.475,LEAD MINE,mine" &
job -75.8990 -11.5190 "Peru" "LA OROYA" "ANDES, PERU" frames_la_oroya "" 8 "" "-75.900,-11.523" "right" "" "-75.904,-11.527,SMELTER,plant"; wait
job 130.4085 32.2125 "Japan" "MINAMATA" "KUMAMOTO, JAPAN" frames_minamata "" 10 "" "130.403,32.209" "right" "" "130.3975,32.2055,CHEMICAL FACTORY,plant" &
job 43.4610 56.2380 "Russia" "DZERZHINSK" "NIZHNY NOVGOROD REGION, RUSSIA" frames_dzerzhinsk "RUSSIA" 35 "" "43.515,56.249" "left" "" "43.570,56.260,CHEMICAL PLANTS,plant"; wait
job 88.2010 69.3490 "Russia" "NORILSK" "ARCTIC SIBERIA, RUSSIA" frames_norilsk "RUSSIA" 70 "" "88.07,69.333" "right" "" "87.930,69.315,SMELTER,plant" &
job 66.5286 52.2472 "Kazakhstan" "KALACHI" "AKMOLA REGION, KAZAKHSTAN" frames_kalachi "" 12 "" "66.537,52.254" "left" "" "66.545,52.262,URANIUM MINE,mine"; wait
echo MAPS21DONE
