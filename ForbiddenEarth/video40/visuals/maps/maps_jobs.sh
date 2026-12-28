#!/bin/bash
# map zooms for video40 (dangerous prisons); place left of centre, label right, so the escape route stays clear; JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job 147.85 -43.15 'Australia' 'PORT ARTHUR' 'TASMAN PENINSULA, AUSTRALIA' frames_port_arthur 'TASMANIA' 40 '147.92,-43.01,EAGLEHAWK NECK' 148.2945,-43.15 right &
job 18.37 -33.8 'South Africa' 'ROBBEN ISLAND' 'TABLE BAY, SOUTH AFRICA' frames_robben_island 'SOUTH AFRICA' 40 '18.42,-33.93,CAPE TOWN' 18.7603,-33.8 right &
job -73.885 40.793 'United States of America' 'RIKERS ISLAND' 'NEW YORK CITY, USA' frames_rikers_island 'NEW YORK' 15 '-73.88,40.845,THE BRONX' -73.7244,40.793 right; wait
job 100.5 13.86 'Thailand' 'BANG KWANG' 'NONTHABURI, THAILAND' frames_bang_kwang 'THAILAND' 40 '100.52,13.74,BANGKOK' 100.8341,13.86 right &
job -52.585 5.295 'France' "DEVIL'S ISLAND" 'SALVATION ISLANDS, FRENCH GUIANA' frames_devils_island 'FRENCH GUIANA' 40 '-52.65,5.16,KOUROU' -52.2593,5.295 right &
job 37.7 60.1 'Russia' 'PETAK ISLAND' 'LAKE NOVOZERO, RUSSIA' frames_petak_island 'RUSSIA' 100 '' 39.3265,60.1 right; wait
job 54.99 51.16 'Russia' 'BLACK DOLPHIN' 'SOL-ILETSK, RUSSIA' frames_black_dolphin 'RUSSIA' 150 '55.10,51.77,ORENBURG' 56.9293,51.16 right &
job -122.423 37.827 'United States of America' 'ALCATRAZ' 'SAN FRANCISCO BAY, USA' frames_alcatraz 'CALIFORNIA' 20 '-122.42,37.775,SAN FRANCISCO' -122.2177,37.827 right &
job -88.79 13.52 'El Salvador' 'CECOT' 'TECOLUCA, EL SALVADOR' frames_cecot 'EL SALVADOR' 120 '-89.19,13.69,SAN SALVADOR' -87.7893,13.52 right; wait
job -105.09 38.36 'United States of America' 'ADX FLORENCE' 'COLORADO, USA' frames_adx_florence 'COLORADO' 250 '-104.99,39.74,DENVER' -102.5049,38.36 right; wait
echo MAPS40DONE
