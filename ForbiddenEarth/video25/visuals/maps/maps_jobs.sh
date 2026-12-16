#!/bin/bash
# map zooms for video25 (10 places built to trap sunlight); JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job 11.8644 51.1983 "Germany" "GOSECK CIRCLE" "SAXONY-ANHALT, GERMANY" frames_goseck "GERMANY" 300 &
job 72.1330 23.5835 "India" "MODHERA" "GUJARAT, INDIA" frames_modhera "INDIA" 450; wait
job 14.4364 35.8267 "Malta" "MNAJDRA" "MALTA" frames_mnajdra "MALTA" 40 &
job -107.9147 36.0447 "United States of America" "FAJADA BUTTE" "NEW MEXICO, USA" frames_fajada "USA" 400; wait
job 32.6573 25.7188 "Egypt" "KARNAK" "LUXOR, EGYPT" frames_karnak "EGYPT" 400 &
job 103.8670 13.4125 "Cambodia" "ANGKOR WAT" "SIEM REAP, CAMBODIA" frames_angkor "CAMBODIA" 300; wait
job -88.5678 20.6843 "Mexico" "CHICHÉN ITZÁ" "YUCATÁN, MEXICO" frames_chichen_itza "MEXICO" 400 &
job -3.1885 58.9966 "United Kingdom" "MAESHOWE" "ORKNEY, SCOTLAND" frames_maeshowe "UNITED KINGDOM" 150; wait
job 31.6258 22.3372 "Egypt" "ABU SIMBEL" "ASWAN, EGYPT" frames_abu_simbel "EGYPT" 400 &
job -6.4755 53.6947 "Ireland" "NEWGRANGE" "BOYNE VALLEY, IRELAND" frames_newgrange "IRELAND" 150; wait
echo MAPS25DONE
