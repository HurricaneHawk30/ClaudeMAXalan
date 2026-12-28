#!/bin/bash
# map zooms for video37 (dirtiest cities); place left of centre, label right, so the filter stays clear; JPEG q92
cd "$(dirname "$0")"; P=/home/user/kvenv12/bin/python
job(){ rm -rf "$6"; $P globe_zoom.py --lon "$1" --lat "$2" --country "$3" --label "$4" --sub "$5" --out "$6" \
  ${7:+--country_label "$7"} ${8:+--end_km $8} ${9:+--extra="$9"} ${10:+--center="${10}"} ${11:+--label_side "${11}"} 2>&1 | grep -E "frames|Error|Trace" | sed "s|^|$6: |"
  $P -c "import glob,os,sys;from PIL import Image
for f in sorted(glob.glob(sys.argv[1]+'/*.png')): Image.open(f).convert('RGB').save(f[:-4]+'.jpg',quality=92); os.remove(f)" "$6"; }
job 111.519 36.088 China LINFEN 'SHANXI, CHINA' frames_linfen CHINA 150 '' 112.5071,36.0880 right &
job 7.0134 4.8156 Nigeria 'PORT HARCOURT' 'NIGER DELTA, NIGERIA' frames_port_harcourt NIGERIA 150 '' 7.8147,4.8156 right &
job -58.363 -34.638 Argentina RIACHUELO 'BUENOS AIRES, ARGENTINA' frames_riachuelo ARGENTINA 80 '-58.3700,-34.6033,BUENOS AIRES' -57.8454,-34.6380 below; wait
job 107.6191 -6.9175 Indonesia 'CITARUM RIVER' 'WEST JAVA, INDONESIA' frames_citarum INDONESIA 150 106.8456,-6.2088,JAKARTA 108.4235,-6.9175 right &
job -0.226 5.55 Ghana AGBOGBLOSHIE 'ACCRA, GHANA' frames_agbogbloshie GHANA 80 '' 0.2019,5.5500 right &
job 90.4125 23.8103 Bangladesh DHAKA BANGLADESH frames_dhaka BANGLADESH 150 '' 91.2853,23.8103 right; wait
job 74.3587 31.5204 Pakistan LAHORE 'PUNJAB, PAKISTAN' frames_lahore PAKISTAN 150 '' 75.2954,31.5204 right &
job 77.209 28.6139 India DELHI INDIA frames_delhi INDIA 150 '' 78.1186,28.6139 right &
job 91.865 26.05 India BYRNIHAT 'MEGHALAYA / ASSAM, INDIA' frames_byrnihat INDIA 120 '91.7362,26.1445,GUWAHATI;91.8933,25.5788,SHILLONG' 92.5760,26.0500 right; wait
job 77.287 28.752 India LONI 'UTTAR PRADESH, INDIA' frames_loni INDIA 60 77.2090,28.6139,DELHI 77.6513,28.7520 right; wait
echo MAPS37DONE
