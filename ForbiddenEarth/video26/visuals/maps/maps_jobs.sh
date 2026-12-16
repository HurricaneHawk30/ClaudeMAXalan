#!/bin/bash
# map zooms for video26 (10 lost cities found underwater); JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job 1.6300 52.2770 "United Kingdom" "DUNWICH" "SUFFOLK, ENGLAND" frames_dunwich "UNITED KINGDOM" 150 &
job 8.6000 54.5400 "Germany" "RUNGHOLT" "NORTH FRISIA, GERMANY" frames_rungholt "GERMANY" 120; wait
job -91.1880 14.7000 "Guatemala" "SAMABAJ" "LAKE ATITLÁN, GUATEMALA" frames_samabaj "GUATEMALA" 150 &
job -76.8430 17.9370 "Jamaica" "PORT ROYAL" "KINGSTON HARBOUR, JAMAICA" frames_port_royal "JAMAICA" 80; wait
job 14.0730 40.8180 "Italy" "BAIAE" "BAY OF NAPLES, ITALY" frames_baiae "ITALY" 120 &
job 34.9330 32.7110 "Israel" "ATLIT YAM" "OFF ATLIT, ISRAEL" frames_atlit_yam "ISRAEL" 120; wait
job 23.0010 36.5180 "Greece" "PAVLOPETRI" "LACONIA, GREECE" frames_pavlopetri "GREECE" 120 &
job 29.8870 31.2100 "Egypt" "ALEXANDRIA" "EASTERN HARBOUR, EGYPT" frames_alexandria "EGYPT" 200; wait
job 30.1000 31.3200 "Egypt" "THONIS-HERACLEION" "ABOUKIR BAY, EGYPT" frames_heracleion "EGYPT" 200 &
job 118.9000 29.5500 "China" "SHICHENG" "QIANDAO LAKE, ZHEJIANG, CHINA" frames_shicheng "CHINA" 400; wait
echo MAPS26DONE
