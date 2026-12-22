#!/bin/bash
# map zooms for video31 (buildings nobody should build); JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
while pgrep -f "render.py edl.json" >/dev/null; do sleep 20; done
job 95.2335 20.9236 "Myanmar" "TAUNG KALAT" "MOUNT POPA, MYANMAR" frames_taung_kalat "MYANMAR" 60 &
job 77.1786 33.2486 "India" "PHUKTAL" "ZANSKAR, INDIA" frames_phuktal "INDIA" 80; wait
job -1.5115 48.6361 "France" "MONT-SAINT-MICHEL" "NORMANDY, FRANCE" frames_mont_saint_michel "FRANCE" 50 &
job 80.7598 7.9570 "Sri Lanka" "SIGIRIYA" "CENTRAL SRI LANKA" frames_sigiriya "SRI LANKA" 60; wait
job 39.6589 40.6900 "Turkey" "SUMELA" "TRABZON, TURKEY" frames_sumela "TURKEY" 60 &
job 43.1944 42.2875 "Georgia" "KATSKHI PILLAR" "IMERETI, GEORGIA" frames_katskhi "GEORGIA" 50; wait
job 21.6306 39.7217 "Greece" "METEORA" "THESSALY, GREECE" frames_meteora "GREECE" 60 &
job -2.3878 56.4339 "United Kingdom" "BELL ROCK" "OFF ARBROATH, SCOTLAND" frames_bell_rock "UK" 50; wait
job 89.3636 27.4919 "Bhutan" "TIGER'S NEST" "PARO VALLEY, BHUTAN" frames_tigers_nest "BHUTAN" 50 &
job 113.7097 39.6667 "China" "HANGING TEMPLE" "SHANXI, CHINA" frames_hanging_temple "CHINA" 80; wait
echo MAPS31DONE
