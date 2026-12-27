#!/bin/bash
# map zooms for video35 (curses); place left of centre, label right, so the dossier column stays clear; JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job -1.3426 54.2330 'United Kingdom' THIRSK 'NORTH YORKSHIRE, ENGLAND' frames_busby_chair ENGLAND 120 '' -0.2497,54.2330 right &
job -1.7036 52.1873 'United Kingdom' STRATFORD-UPON-AVON 'WARWICKSHIRE, ENGLAND' frames_shakespeare_grave ENGLAND 120 '' -0.6617,52.1873 right &
job -109.7880 34.9100 'United States of America' 'PETRIFIED FOREST' 'ARIZONA, USA' frames_petrified_forest USA 250 '' -108.1651,34.9100 right; wait
job -155.2867 19.4069 'United States of America' KILAUEA 'HAWAII, USA' frames_pele_rocks HAWAII 200 -155.0868,19.7241,HILO -154.1579,19.4069 below &
job 131.0369 -25.3444 Australia ULURU 'NORTHERN TERRITORY, AUSTRALIA' frames_uluru AUSTRALIA 250 '130.7370,-25.3000,KATA TJUTA' 132.5095,-25.3444 right &
job -77.0365 38.8977 'United States of America' 'THE WHITE HOUSE' 'WASHINGTON, D.C.' frames_white_house USA 1000 -86.8434,40.5025,TIPPECANOE -70.1965,38.8977 right; wait
job -77.0261 38.8913 'United States of America' SMITHSONIAN 'WASHINGTON, D.C., USA' frames_hope_diamond USA 80 '' -76.4790,38.8913 right &
job 19.9354 50.0541 Poland WAWEL 'KRAKOW, POLAND' frames_wawel POLAND 120 '' 20.9303,50.0541 right &
job 32.6014 25.7402 Egypt 'VALLEY OF THE KINGS' 'LUXOR, EGYPT' frames_valley_of_kings EGYPT 150 32.6396,25.6872,LUXOR 33.4879,25.7402 below; wait
job 66.9688 39.6484 Uzbekistan GUR-E-AMIR 'SAMARKAND, UZBEKISTAN' frames_gur_e_amir UZBEKISTAN 250 '' 68.6972,39.6484 right; wait
echo MAPS35DONE
