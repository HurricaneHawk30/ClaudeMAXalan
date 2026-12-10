#!/bin/bash
# map zooms for video24 (10 strange borders); JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} ${12:+--dashed} ${13:+--source="${13}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job -123.0650 48.9850 "United States of America" "POINT ROBERTS" "WASHINGTON, USA" frames_point_roberts "USA" 40 &
job 19.1311 60.3008 "Finland,Sweden" "MÄRKET" "BALTIC SEA" frames_market "FINLAND / SWEDEN" 80; wait
job 1.9806 42.4644 "Spain" "LLÍVIA" "CERDANYA, SPAIN" frames_llivia "SPAIN / FRANCE" 40 &
job 8.6900 47.6967 "Germany" "BÜSINGEN" "GERMANY, INSIDE SWITZERLAND" frames_busingen "GERMANY / SWITZERLAND" 30; wait
job -72.0986 45.0055 "United States of America,Canada" "HASKELL LIBRARY" "DERBY LINE / STANSTEAD" frames_haskell "USA / CANADA" 40 &
job -169.0000 65.7800 "United States of America,Russia" "DIOMEDE ISLANDS" "BERING STRAIT" frames_diomede "USA / RUSSIA" 150; wait
job 33.7500 21.8700 "Egypt,Sudan" "BIR TAWIL" "BETWEEN EGYPT AND SUDAN" frames_bir_tawil "EGYPT / SUDAN" 350 &
job 88.7800 26.2400 "India,Bangladesh" "DAHALA KHAGRABARI" "INDIA / BANGLADESH (UNTIL 2015)" frames_dahala "INDIA / BANGLADESH" 100; wait
job -1.7653 43.3428 "Spain,France" "PHEASANT ISLAND" "BIDASOA RIVER" frames_pheasant "SPAIN / FRANCE" 20 &
job 4.9302 51.4398 "Belgium,Netherlands" "BAARLE" "BELGIUM / NETHERLANDS" frames_baarle "BELGIUM / NETHERLANDS" 20; wait
echo MAPS24DONE
