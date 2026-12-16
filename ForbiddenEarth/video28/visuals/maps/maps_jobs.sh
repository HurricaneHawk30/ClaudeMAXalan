#!/bin/bash
# map zooms for video28 (towns that had to move); JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job 148.7000 -36.0500 "Australia" "ADAMINABY" "NEW SOUTH WALES, AUSTRALIA" frames_adaminaby "AUSTRALIA" 200 &
job 10.5400 46.8000 "Italy" "CURON" "SOUTH TYROL, ITALY" frames_curon "ITALY" 120; wait
job 38.4300 58.1300 "Russia" "MOLOGA" "RYBINSK RESERVOIR, RUSSIA" frames_mologa "RUSSIA" 300 &
job 12.3900 51.1300 "Germany" "HEUERSDORF" "SAXONY, GERMANY" frames_heuersdorf "GERMANY" 120; wait
job 12.9700 37.7900 "Italy" "GIBELLINA" "SICILY, ITALY" frames_gibellina "ITALY" 150 &
job -92.9400 47.4300 "United States of America" "HIBBING" "MINNESOTA, USA" frames_hibbing "USA" 150; wait
job 32.8850 24.0250 "Egypt" "PHILAE" "ASWAN, EGYPT" frames_philae "EGYPT" 200 &
job 41.4100 37.7100 "Turkey" "HASANKEYF" "BATMAN PROVINCE, TÜRKIYE" frames_hasankeyf "TÜRKIYE" 200; wait
job -164.6300 60.9400 "United States of America" "NEWTOK" "ALASKA, USA" frames_newtok "USA" 400 &
job 20.2300 67.8500 "Sweden" "KIRUNA" "LAPLAND, SWEDEN" frames_kiruna "SWEDEN" 300; wait
echo MAPS28DONE
