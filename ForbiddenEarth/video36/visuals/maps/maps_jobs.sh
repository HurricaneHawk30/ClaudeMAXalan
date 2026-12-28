#!/bin/bash
# map zooms for video36 (deadliest mountains); place left of centre, label right, so the altimeter stays clear; JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job -71.3033 44.2706 'United States of America' 'MOUNT WASHINGTON' 'NEW HAMPSHIRE, USA' frames_mount_washington USA 120 '' -70.4112,44.2706 right &
job 6.8652 45.8326 France 'MONT BLANC' 'FRANCE / ITALY' frames_mont_blanc FRANCE 120 6.8694,45.9237,CHAMONIX 7.7820,45.8326 right &
job 7.6586 45.9763 Switzerland MATTERHORN 'SWITZERLAND / ITALY' frames_matterhorn SWITZERLAND 120 7.7491,46.0207,ZERMATT 8.5778,45.9763 below; wait
job 8.0053 46.5776 Switzerland EIGER 'BERNESE OBERLAND, SWITZERLAND' frames_eiger SWITZERLAND 120 8.0414,46.6242,GRINDELWALD 8.9346,46.5776 below &
job -151.007 63.0692 'United States of America' DENALI 'ALASKA, USA' frames_denali USA 300 '' -147.4809,63.0692 right &
job 86.925 27.9881 Nepal 'MOUNT EVEREST' 'NEPAL / CHINA' frames_everest NEPAL 250 '' 88.4321,27.9881 right; wait
job 88.1475 27.7025 Nepal KANGCHENJUNGA 'NEPAL / INDIA' frames_kangchenjunga NEPAL 250 88.2627,27.0410,DARJEELING 89.6506,27.7025 right &
job 74.5892 35.2375 Pakistan 'NANGA PARBAT' PAKISTAN frames_nanga_parbat PAKISTAN 250 '' 76.2186,35.2375 right &
job 76.5133 35.8825 Pakistan K2 'PAKISTAN / CHINA' frames_k2 PAKISTAN 250 '' 78.1559,35.8825 right; wait
job 83.8203 28.5961 Nepal ANNAPURNA NEPAL frames_annapurna NEPAL 250 '' 85.3360,28.5961 right; wait
echo MAPS36DONE
