#!/bin/bash
# map zooms for video39 (poisonous animals); place left of centre, label right, so the toxin tag stays clear; JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job 147.37 -9.43 'Papua New Guinea' 'VARIRATA' 'NATIONAL PARK, PAPUA NEW GUINEA' frames_varirata 'PAPUA NEW GUINEA' 80 '147.18,-9.44,PORT MORESBY' 147.8011,-9.43 right &
job -104.67 24.02 'Mexico' 'DURANGO' 'MEXICO' frames_durango 'MEXICO' 150 '' -103.7971,24.02 right &
job -46.63 -23.55 'Brazil' 'SÃO PAULO' 'BRAZIL' frames_sao_paulo 'BRAZIL' 150 '' -45.7603,-23.55 right; wait
job 130.94 33.96 'Japan' 'SHIMONOSEKI' 'YAMAGUCHI, JAPAN' frames_shimonoseki 'JAPAN' 80 '' 131.4527,33.96 right &
job 75.09 13.5 'India' 'AGUMBE' 'KARNATAKA, INDIA' frames_agumbe 'INDIA' 150 '' 75.9100,13.5 right &
job 31.5 -24.0 'South Africa' 'KRUGER' 'NATIONAL PARK, SOUTH AFRICA' frames_kruger 'SOUTH AFRICA' 200 '' 33.3737,-24.0 right; wait
job 151.21 -33.87 'Australia' 'SYDNEY' 'NEW SOUTH WALES, AUSTRALIA' frames_sydney 'AUSTRALIA' 150 '' 152.1702,-33.87 right &
job 141.6 -25.3 'Australia' 'CHANNEL COUNTRY' 'QUEENSLAND, AUSTRALIA' frames_channel_country 'AUSTRALIA' 300 '' 144.4400,-25.3 right &
job 130.84 -12.46 'Australia' 'DARWIN' 'NORTHERN TERRITORY, AUSTRALIA' frames_darwin 'AUSTRALIA' 150 '' 132.1548,-12.46 right; wait
job -77.0 3.2 'Colombia' 'CHOCÓ' 'PACIFIC COAST, COLOMBIA' frames_choco 'COLOMBIA' 150 '' -75.7142,3.2 right; wait
echo MAPS39DONE
