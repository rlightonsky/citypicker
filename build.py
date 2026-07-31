#!/usr/bin/env python3
"""Build CityPicker — assemble dataset, compute winter daylight, verify, emit index.html."""
import json, math

class CityDataError(Exception):
    """A data-integrity violation. Raised so a bad edit fails the build instead of shipping."""

# ---- raw city data ----
# fields: name,country,cc,eu,lat,lon,
#   pm25,green(m2/cap),nature(0-10),resil(0-10),safety,health,transit,clean,noise(low),openness(0-10),
#   buy(eur/m2),col(index low),hub(0-10),culture(0-10),pop(M),english(EF),tax(low 0-100),visa(0-10),cit(yrs low)
# Monthly sunshine, daily highs, dew point, internet and freedom live in their own name-keyed
# tables below, because they are lists or were added after this row format was fixed.
COLS = ["name","country","cc","eu","lat","lon","pm25","green","nature","resil","safety",
        "health","transit","clean","noise","openness","buy","col","hub","culture","pop",
        "english","tax","visa","cit"]

R = [
["Helsinki","Finland","FI",1,60.17,24.94,6,100,9,10,75,74,78,85,28,7,6500,70,7.5,5.5,1.5,603,80,10,5],
["London","United Kingdom","GB",0,51.51,-0.13,11,27,4,9,45,74,80,46,59,9,8350,72,10,10,14,700,60,5,5],
["Paris","France","FR",1,48.85,2.35,12,11,4,8,48,78,82,39,61,8,9490,74,9.5,10,12.5,539,78,9,5],
["Lisbon","Portugal","PT",1,38.72,-9.14,9,22,8,6,70,72,65,58,48,8,6069,55,7.5,8,2.9,612,68,9,5],
["Berlin","Germany","DE",1,52.52,13.4,12,39,5,8,55,76,82,60,46,9,7000,65,8,9.5,5,615,75,9,5],
["Vienna","Austria","AT",1,48.21,16.37,12,120,7,8,74,79,88,81,32,7,7770,68,8.5,8.5,2.9,616,75,9,10],
["Amsterdam","Netherlands","NL",1,52.37,4.9,11,45,4,7,68,75,80,66,43,9,9437,75,9.5,8.5,2.5,624,72,9,5],
["Barcelona","Spain","ES",1,41.39,2.17,15,18,8,5,50,78,78,50,52,9,4800,58,8.5,9,5.5,540,65,9,10],
["Madrid","Spain","ES",1,40.42,-3.7,10,18,6,4,62,78,82,54,54,8,5832,55,9,9,6.7,540,60,9,10],
["Stockholm","Sweden","SE",1,59.33,18.07,6,90,9,10,55,70,80,80,29,8,8380,70,7.5,7.5,2.5,609,78,9,5],
["Milan","Italy","IT",1,45.46,9.19,25,15,6,6,52,75,70,35,65,7,5628,70,8.5,8,4.3,513,72,9,10],
["Copenhagen","Denmark","DK",1,55.68,12.57,10,35,6,9,74,76,78,78,36,8,8405,82,8.5,7,2.1,611,82,9,9],
["Brussels","Belgium","BE",1,50.85,4.35,13,28,4,8,52,78,68,48,52,8,3522,68,8,6.5,2.5,608,80,9,5],
["Lyon","France","FR",1,45.76,4.84,13,28,7,7,55,78,72,62,47,7,5000,68,6,6.5,2.3,539,78,9,5],
["Porto","Portugal","PT",1,41.15,-8.61,10,30,7,7,72,72,60,63,43,7,3500,50,6,6,1.7,612,68,9,5],
["Prague","Czechia","CZ",1,50.08,14.44,15,35,5,8,72,75,80,65,45,6,6126,55,7,7,2.7,582,55,9,5],
["Munich","Germany","DE",1,48.14,11.58,12,45,9,8,78,79,82,72,42,7,9500,72,8.5,7.5,2.9,615,75,9,5],
["Valencia","Spain","ES",1,39.47,-0.38,11,25,7,4,68,78,65,60,46,8,2600,50,5.5,6,2.5,540,62,9,10],
["Nice","France","FR",1,43.7,7.27,12,25,9,6,55,78,60,55,50,6,6000,72,6.5,5.5,1.0,539,78,9,5],
["Zurich","Switzerland","CH",0,47.38,8.54,10,60,9,9,82,82,85,82,30,7,18229,115,8,6.5,1.4,564,40,9,10],
["Geneva","Switzerland","CH",0,46.2,6.14,11,45,9,9,78,82,78,79,34,8,15000,112,7,6,1.0,564,45,9,10],
["Hamburg","Germany","DE",1,53.55,9.99,12,35,5,8,62,78,75,65,44,8,6500,68,6.5,6.5,5.1,615,75,9,5],
["Dublin","Ireland","IE",1,53.35,-6.26,8,30,7,9,52,60,55,62,41,8,8230,78,7.5,6.5,2.0,700,62,9,5],
["Oslo","Norway","NO",0,59.91,10.75,7,95,10,10,68,74,72,78,33,8,9332,90,7,6,1.5,613,70,9,7],
["Malaga","Spain","ES",1,36.72,-4.42,11,20,8,3,65,76,55,60,48,8,3500,52,6.5,6,1.7,540,60,9,10],
["Palma de Mallorca","Spain","ES",1,39.57,2.65,10,25,8,3,62,74,50,58,50,8,4200,58,6.5,5.5,1.2,540,62,9,10],
["Alicante","Spain","ES",1,38.35,-0.48,11,20,7,3,62,76,50,58,46,7,2400,50,5.5,5,0.8,540,60,9,10],
["Seville","Spain","ES",1,37.39,-5.98,12,15,6,2,65,76,58,58,50,7,2800,50,5,7,1.9,540,60,9,10],
["Marseille","France","FR",1,43.3,5.37,14,20,8,5,42,76,60,40,58,7,4000,65,6,6.5,1.9,539,78,9,5],
["Montpellier","France","FR",1,43.61,3.88,13,25,7,5,55,78,60,58,48,7,4200,62,4.5,5.5,0.8,539,78,9,5],
["Athens","Greece","GR",1,37.98,23.73,16,6,7,3,52,60,60,45,60,6,2500,55,8,8,3.6,592,65,9,7],
["Rome","Italy","IT",1,41.9,12.5,14,30,6,5,52,66,58,40,62,7,3300,68,8.5,9.5,4.3,513,72,9,10],
["Bologna","Italy","IT",1,44.49,11.34,20,30,6,6,58,72,62,55,50,8,3500,65,6,7,1.0,513,72,9,10],
["Valletta","Malta","MT",1,35.9,14.51,13,5,6,3,66,68,40,55,55,6,3800,65,5.5,6,0.55,700,50,9,5],
["Limassol","Cyprus","CY",1,34.71,33.02,16,20,7,3,72,65,35,62,48,6,3500,62,5.5,5,0.25,537,35,9,7],
["Split","Croatia","HR",1,43.51,16.44,16,20,9,5,78,62,45,60,50,5,3500,55,5,6,0.35,617,55,9,8],
["Istanbul","Turkey","TR",0,41.01,28.98,20,7,6,4,58,68,65,48,68,5,1800,40,9.5,8.5,16,488,50,5,5],
["Antalya","Turkey","TR",0,36.9,30.7,18,15,9,3,68,65,45,58,55,5,1500,38,6.5,5,2.6,488,50,5,5],
["Tbilisi","Georgia","GE",0,41.72,44.78,20,25,8,5,78,60,55,58,60,5,1200,38,5.5,6,1.2,541,25,8,10],
["Podgorica","Montenegro","ME",0,42.44,19.26,24,30,9,4,62,55,40,55,55,5,1800,45,4.5,4.5,0.2,560,30,5,10],
["Belgrade","Serbia","RS",0,44.79,20.45,26,20,5,5,65,58,55,50,58,5,3333,45,6.5,6.5,1.7,579,40,5,3],
["Tirana","Albania","AL",0,41.33,19.82,22,15,8,4,60,50,45,45,62,5,1500,42,5,5,0.9,555,40,6,5],
["Los Angeles","USA","US",0,34.05,-118.24,12,35,9,3,42,68,45,50,60,9,9000,78,9.5,9,13,700,55,3,5],
["Salzburg","Austria","AT",1,47.8,13.05,12,40,10,8,80,79,60,82,30,6,6500,68,4,7,0.3,616,75,9,10],
["Tokyo","Japan","JP",0,35.68,139.65,12,5,6,5,80,80,95,85,55,5,8000,75,9.5,9,37,460,60,4,5],
["Seoul","South Korea","KR",0,37.57,126.98,25,10,6,5,78,80,92,78,58,4,9000,70,9,8,26,520,55,4,5],
["Singapore","Singapore","SG",0,1.35,103.82,15,66,5,6,90,88,90,95,55,6,15000,95,9.5,5,6,700,45,3,10],
["San Francisco","USA","US",0,37.77,-122.42,10,20,9,3,55,75,65,55,55,9,13000,90,9,8,4.7,700,60,3,5],
["Toronto","Canada","CA",0,43.65,-79.38,8,30,6,8,62,78,70,72,45,9,9000,78,8.5,8,6.4,700,55,6,3],
["Vancouver","Canada","CA",0,49.28,-123.12,8,35,10,6,65,78,72,78,40,9,11000,82,8,7,2.6,700,55,6,3],
["Edinburgh","United Kingdom","GB",0,55.95,-3.19,8,50,8,9,65,74,62,68,40,8,5500,70,6.5,8,0.9,700,60,5,5],
["Frankfurt","Germany","DE",1,50.11,8.68,12,40,6,8,60,78,82,70,48,8,7000,72,9.5,7,2.3,615,75,9,5],
["Budapest","Hungary","HU",1,47.5,19.04,18,25,6,6,70,66,78,62,48,5,3000,50,7,8,1.8,560,55,9,8],
["Tallinn","Estonia","EE",1,59.44,24.75,6,50,8,10,72,70,72,78,32,6,3500,58,6,6,0.45,590,50,9,8],
["Ljubljana","Slovenia","SI",1,46.05,14.51,18,55,10,8,78,72,55,78,35,6,4000,60,5,6,0.3,617,65,9,10],
["Las Palmas","Spain","ES",1,28.12,-15.43,10,20,8,7,68,70,55,60,52,7,2900,48,7,6,0.65,540,58,9,10],
["Funchal","Portugal","PT",1,32.65,-16.91,7,30,9,7,78,62,45,72,42,6,3400,52,5.5,6,0.26,612,64,9,5],
# ---- global coverage set: chosen to span the space (climate, cost, size, governance), NOT to win ----
["New York","USA","US",0,40.71,-74.01,7,23,5,6,52,72,80,52,68,9,11000,88,10,9.5,20.1,700,58,3,5],
["Chicago","USA","US",0,41.88,-87.63,9,25,5,6,45,72,75,55,60,8,4200,72,9.5,8.5,9.5,700,60,3,5],
["Miami","USA","US",0,25.76,-80.19,8,20,7,3,48,68,45,50,62,8,6500,80,9,7,6.2,700,48,3,5],
["San Diego","USA","US",0,32.72,-117.16,8,30,8,4,58,72,50,62,52,8,8500,82,8,7,3.3,700,58,3,5],
["Montreal","Canada","CA",0,45.5,-73.57,9,30,7,8,68,78,72,68,48,9,4500,72,8,8.5,4.3,613,62,6,3],
["Mexico City","Mexico","MX",0,19.43,-99.13,22,15,5,4,42,58,60,42,68,7,2200,42,8.5,9,22.0,505,60,7,5],
["Buenos Aires","Argentina","AR",0,-34.6,-58.38,14,20,7,6,45,62,65,48,65,8,1900,38,8,9,15.5,566,45,7,2],
["Santiago","Chile","CL",0,-33.45,-70.67,25,18,7,4,52,65,62,52,62,7,2400,45,7,7,7.0,530,50,7,5],
["Sydney","Australia","AU",0,-33.87,151.21,7,30,9,5,72,80,75,75,50,9,9500,85,9,8,5.3,700,55,3,4],
["Melbourne","Australia","AU",0,-37.81,144.96,7,35,9,6,70,80,72,75,45,9,6800,80,8.5,8.5,5.1,700,55,3,4],
["Auckland","New Zealand","NZ",0,-36.85,174.76,6,40,10,7,72,72,55,72,42,8,7000,78,7,7,1.7,700,55,4,5],
["Taipei","Taiwan","TW",0,25.03,121.57,17,10,6,4,82,78,88,72,58,6,7500,62,8,8,7.0,530,52,4,5],
["Hong Kong","Hong Kong","HK",0,22.32,114.17,20,25,7,4,78,80,92,78,62,7,15000,78,9.5,8.5,7.5,560,35,4,7],
["Bangkok","Thailand","TH",0,13.76,100.5,24,5,6,3,58,60,62,45,70,6,3200,42,9.5,8,11.0,490,50,6,5],
["Dubai","UAE","AE",0,25.2,55.27,32,10,4,2,82,72,60,78,55,5,4800,72,10,6,3.6,540,25,6,10],
["Tel Aviv","Israel","IL",0,32.09,34.78,20,15,6,3,62,75,60,58,60,7,9000,80,7.5,7.5,4.2,600,55,4,3],
["Cape Town","South Africa","ZA",0,-33.93,18.42,10,25,10,4,32,58,42,50,58,7,2400,45,7.5,8,4.8,700,48,5,5],
["Cairo","Egypt","EG",0,30.04,31.24,55,3,4,2,48,50,52,35,72,5,1100,30,8,8.5,21.9,480,45,5,10],
["Faro","Portugal","PT",1,37.02,-7.93,8,20,8,5,74,62,40,65,40,7,2600,48,6.5,6,0.2,640,62,9,5],
["Florence","Italy","IT",1,43.77,11.26,18,18,6,5,62,72,55,52,55,7,4500,62,6.5,9.5,1.0,520,72,9,10],
["Tenerife","Spain","ES",1,28.47,-16.25,9,25,9,6,68,62,45,62,45,7,2400,46,6.5,6,0.4,560,50,9,10],
["Chania","Greece","GR",1,35.51,24.02,12,15,8,4,68,55,30,58,45,6,2200,48,5.5,7,0.15,590,62,9,7],
["Krakow","Poland","PL",1,50.06,19.94,30,35,6,6,72,65,65,55,50,6,2800,42,6.5,8,0.8,600,55,9,9],
["Palermo","Italy","IT",1,38.12,13.36,18,12,7,3,55,62,40,40,62,6,1800,50,6,8,0.9,490,72,9,10],
["Thessaloniki","Greece","GR",1,40.64,22.94,22,10,6,4,60,60,45,45,60,6,1900,45,6,7,1.1,590,65,9,7],
["Sofia","Bulgaria","BG",1,42.7,23.32,26,30,7,6,62,55,60,50,55,5,1500,40,6,6,1.3,555,35,9,9],
["Bucharest","Romania","RO",1,44.43,26.1,24,25,4,5,62,55,60,48,60,5,1900,40,6.5,6,1.8,560,35,9,9],
["Medellin","Colombia","CO",0,6.24,-75.58,22,15,6,5,52,62,68,55,60,7,1500,40,6.5,7.5,4.0,480,50,8,5],
["Bali","Indonesia","ID",0,-8.65,115.22,15,20,8,4,62,55,30,45,60,7,2000,42,6.5,7,1.0,530,50,7,10],
["Chiang Mai","Thailand","TH",0,18.79,98.98,32,20,7,4,65,60,30,48,55,7,1500,35,6,8,1.2,490,50,6,5],
["Kuala Lumpur","Malaysia","MY",0,3.14,101.69,20,30,6,5,65,70,65,58,58,6,2400,45,8.5,7,8.0,580,50,7,10],
["Ho Chi Minh City","Vietnam","VN",0,10.82,106.63,28,12,4,3,62,60,45,45,68,6,2600,42,7,7,9.0,505,50,6,10],
["Playa del Carmen","Mexico","MX",0,20.63,-87.07,9,15,8,3,55,55,30,55,55,7,2800,48,6.5,6,0.3,560,60,7,5],
["Marrakech","Morocco","MA",0,31.63,-8.01,30,8,5,3,65,55,40,50,60,6,1500,40,6.5,8,1.0,460,55,6,10],
["Goa","India","IN",0,15.49,73.83,28,25,8,3,60,55,30,50,55,6,1800,35,6,7,0.5,560,60,5,10],
["Reykjavik","Iceland","IS",0,64.15,-21.94,6,40,10,9,90,78,45,85,30,8,5500,100,6.5,7,0.23,660,78,8,7],
["Delhi","India","IN",0,28.61,77.21,92,15,3,2,55,55,60,30,68,6,2500,32,8,8,32,560,55,5,10],
["Shanghai","China","CN",0,31.23,121.47,38,25,5,4,78,75,90,72,58,5,9000,62,9,8,27,480,55,3,10],
["Lagos","Nigeria","NG",0,6.52,3.38,45,5,3,3,38,45,30,30,72,5,2000,45,6.5,7,15,620,50,4,10],
["Jakarta","Indonesia","ID",0,-6.21,106.85,40,8,3,2,55,58,50,40,68,6,2400,45,7.5,6,11,505,50,7,10],
["Doha","Qatar","QA",0,25.29,51.53,40,8,2,2,85,75,60,78,55,4,3500,68,9,5,2.4,560,25,5,10],
["Johannesburg","South Africa","ZA",0,-26.2,28.05,30,25,6,4,30,60,35,45,55,6,1200,42,8,7,6.0,700,48,5,5],
["Rio de Janeiro","Brazil","BR",0,-22.91,-43.17,16,15,8,4,42,62,55,48,62,7,2500,45,8,9,13,500,55,6,4],

]

def daylight(lat):
    """Day length at the local WINTER solstice. Northern hemisphere = December (decl -23.44),
       southern = June (decl +23.44). Hardcoding December gave southern cities their longest day."""
    decl = -23.44 if lat >= 0 else 23.44
    x=-math.tan(math.radians(lat))*math.tan(math.radians(decl))
    x=max(-1.0,min(1.0,x)); return round(2*math.degrees(math.acos(x))/15,1)

# monthly sunshine hours [Jan..Dec] — currentresults.com where listed, else estimated from nearby stations
MONTHLY={
"Helsinki":[38,74,131,196,275,290,300,260,143,84,37,26],
"London":[45,65,102,148,171,180,190,180,134,105,60,46],
"Paris":[62,79,129,166,194,205,210,200,168,118,68,51],
"Lisbon":[144,151,208,235,291,310,360,340,261,213,157,142],
"Berlin":[45,72,122,158,222,225,230,215,156,111,52,37],
"Vienna":[70,100,143,197,239,240,260,250,182,133,66,51],
"Amsterdam":[63,88,126,183,222,200,205,190,139,109,62,51],
"Barcelona":[149,163,200,220,244,260,290,270,219,180,146,138],
"Madrid":[148,157,214,231,272,310,360,330,261,198,157,124],
"Stockholm":[40,72,135,185,276,290,290,240,154,99,54,33],
"Milan":[59,95,152,177,211,240,270,250,186,130,66,59],
"Copenhagen":[46,65,117,188,262,260,255,220,154,103,58,38],
"Brussels":[59,77,114,159,191,190,200,190,143,113,66,45],
"Lyon":[74,101,170,191,221,250,280,260,195,130,76,54],
"Porto":[120,130,180,200,250,280,300,290,210,180,130,120],
"Prague":[50,72,125,168,214,220,235,220,161,121,54,47],
"Munich":[61,84,128,157,199,200,230,220,173,129,69,49],
"Valencia":[160,165,200,230,260,290,320,300,230,190,160,155],
"Nice":[158,171,217,224,267,300,340,320,242,187,149,139],
"Zurich":[48,77,125,159,186,200,235,220,151,93,50,35],
"Geneva":[45,80,140,180,210,240,270,250,180,120,60,45],
"Hamburg":[42,67,105,161,217,200,210,200,141,101,53,35],
"Dublin":[59,76,109,159,192,170,160,160,129,102,72,53],
"Oslo":[40,76,126,178,220,230,225,200,144,86,51,35],
"Malaga":[170,175,210,250,310,330,360,340,250,210,170,160],
"Palma de Mallorca":[160,165,205,235,285,320,350,320,230,190,155,150],
"Alicante":[170,175,215,250,300,330,360,340,250,210,165,165],
"Seville":[180,180,220,260,320,350,390,360,270,220,180,170],
"Marseille":[145,174,239,244,293,320,360,330,259,187,152,135],
"Montpellier":[140,160,230,235,280,320,350,330,250,180,145,130],
"Athens":[129,136,183,230,291,340,383,360,277,208,152,127],
"Rome":[120,130,160,200,260,310,350,330,240,190,150,115],
"Bologna":[58,90,140,180,230,270,300,280,200,140,70,55],
"Valletta":[158,171,223,246,301,335,383,356,261,220,183,155],
"Limassol":[185,190,230,270,330,380,400,390,300,250,200,175],
"Split":[130,140,175,210,270,310,350,330,230,180,120,110],
"Istanbul":[71,73,143,159,223,270,300,290,213,140,99,71],
"Antalya":[160,170,210,250,310,360,390,370,290,230,180,150],
"Tbilisi":[90,100,130,160,220,250,270,260,210,160,100,90],
"Podgorica":[121,125,170,194,250,300,350,330,250,203,129,107],
"Belgrade":[72,102,153,188,242,270,300,290,204,163,97,65],
"Tirana":[120,130,165,190,250,310,350,330,250,190,125,120],
"Los Angeles":[225,220,260,290,280,300,360,350,270,250,225,215],
"Salzburg":[50,80,120,150,180,190,200,190,150,120,60,48],
"Tokyo":[180,150,160,170,170,120,150,180,130,130,150,180],
"Seoul":[160,160,180,200,210,180,120,150,170,200,150,150],
"Singapore":[150,180,180,170,160,160,160,160,150,150,130,120],
"San Francisco":[150,160,220,250,280,290,280,270,270,250,170,150],
"Toronto":[85,110,150,185,230,260,280,260,190,145,85,70],
"Vancouver":[55,90,135,185,230,235,290,280,210,120,60,50],
"Edinburgh":[50,75,115,155,195,180,175,165,135,100,60,40],
"Frankfurt":[45,75,120,170,210,225,235,220,160,110,50,38],
"Budapest":[50,90,150,190,240,260,280,260,200,150,70,48],
"Tallinn":[30,60,130,190,280,300,290,240,150,80,30,18],
"Ljubljana":[70,100,140,170,220,240,280,260,190,130,70,50],
"Las Palmas":[184,191,229,228,272,284,308,300,241,220,185,179],
"Funchal":[166,163,193,186,201,182,219,229,204,196,167,162],
# ---- global set (southern-hemisphere arrays are still calendar Jan..Dec, so they peak mid-array) ----
"New York":[163,168,213,226,256,257,268,268,219,211,151,145],
"Chicago":[135,136,187,215,281,311,318,283,231,193,113,106],
"Miami":[222,222,265,286,283,244,268,257,224,232,215,214],
"San Diego":[236,225,266,278,262,254,304,300,265,251,226,225],
"Montreal":[101,128,164,178,231,247,271,238,168,124,76,80],
"Mexico City":[210,220,235,206,190,160,175,178,150,180,200,200],
"Buenos Aires":[285,240,238,190,152,120,142,167,180,214,254,272],
"Santiago":[350,300,272,207,120,90,105,130,167,220,280,330],
"Sydney":[233,201,209,198,186,171,204,229,225,236,225,232],
"Melbourne":[273,238,229,180,133,109,127,164,175,207,213,242],
"Auckland":[247,199,193,164,143,117,133,150,155,190,203,222],
"Taipei":[80,72,91,97,116,131,190,188,157,131,105,94],
"Hong Kong":[145,94,91,101,140,146,212,188,172,193,172,172],
"Bangkok":[272,251,269,258,217,177,168,166,168,214,243,271],
"Dubai":[251,240,263,282,347,342,321,316,300,306,282,254],
"Tel Aviv":[192,204,244,281,331,348,362,347,300,282,232,190],
"Cape Town":[337,300,279,220,192,163,186,204,213,262,300,331],
"Cairo":[213,231,269,291,324,357,363,351,311,292,248,205],
"Faro":[175, 190, 230, 270, 310, 330, 360, 350, 270, 230, 180, 165],
"Florence":[110, 130, 160, 190, 240, 270, 320, 290, 220, 170, 110, 100],
"Tenerife":[180, 190, 230, 240, 280, 290, 320, 310, 250, 220, 180, 170],
"Chania":[130, 150, 200, 240, 300, 340, 380, 360, 290, 220, 160, 130],
"Krakow":[50, 70, 120, 170, 220, 230, 240, 230, 160, 110, 55, 40],
"Palermo":[140, 150, 190, 220, 280, 310, 350, 330, 260, 210, 150, 130],
"Thessaloniki":[110, 120, 160, 200, 260, 300, 330, 310, 250, 180, 120, 100],
"Sofia":[70, 90, 140, 180, 230, 270, 300, 290, 220, 160, 90, 60],
"Bucharest":[70, 90, 150, 190, 250, 290, 320, 300, 230, 170, 90, 60],
"Medellin":[180, 160, 150, 140, 150, 170, 190, 180, 160, 150, 150, 160],
"Bali":[190, 200, 230, 250, 270, 270, 280, 290, 270, 260, 220, 190],
"Chiang Mai":[270, 270, 270, 250, 210, 170, 160, 160, 180, 200, 240, 260],
"Kuala Lumpur":[180, 190, 200, 190, 190, 190, 190, 180, 170, 170, 160, 160],
"Ho Chi Minh City":[245, 250, 270, 240, 200, 170, 180, 170, 160, 180, 190, 220],
"Playa del Carmen":[230, 240, 270, 270, 260, 240, 250, 250, 220, 220, 210, 210],
"Marrakech":[220, 220, 260, 280, 300, 320, 350, 330, 290, 270, 240, 220],
"Goa":[280, 280, 290, 300, 290, 140, 110, 130, 190, 250, 270, 280],
"Reykjavik":[20, 60, 110, 155, 200, 180, 170, 150, 110, 90, 40, 15],
"Delhi":[230, 240, 270, 280, 290, 220, 150, 160, 220, 270, 250, 230],
"Shanghai":[110, 120, 130, 150, 160, 140, 190, 200, 170, 160, 140, 120],
"Lagos":[180, 200, 190, 190, 180, 140, 120, 120, 140, 180, 210, 200],
"Jakarta":[140, 160, 180, 200, 210, 220, 240, 250, 230, 220, 180, 150],
"Doha":[250, 250, 270, 290, 340, 360, 350, 340, 320, 300, 280, 250],
"Johannesburg":[250, 240, 230, 240, 260, 270, 280, 290, 290, 280, 250, 250],
"Rio de Janeiro":[220, 210, 200, 180, 180, 180, 190, 190, 160, 170, 180, 190],

}

# ---------------- monthly average daily HIGH (deg C), Jan..Dec ----------------
# The backbone of the new climate model: comfortable-month scoring and winter character
# are both derived from this, so no factor needs a hardcoded temperature threshold.
TMAX={
"Helsinki":[-1.3,-1.9,1.9,8.1,14.9,19.4,22.3,20.4,15.1,8.5,3.2,0.3],
"London":[8.1,8.4,11.3,14.2,17.9,21.0,23.5,23.2,20.0,15.5,11.1,8.3],
"Paris":[7.5,8.7,12.6,16.0,19.9,23.1,25.4,25.2,21.4,16.4,11.0,8.0],
"Lisbon":[15.2,16.4,18.9,20.0,22.4,25.9,28.3,28.6,26.6,22.5,18.3,15.6],
"Berlin":[3.0,4.5,8.7,13.6,18.9,21.8,23.8,23.5,18.9,13.4,7.5,4.1],
"Vienna":[3.6,5.5,10.6,15.6,20.6,23.4,25.8,25.4,20.0,14.2,8.0,4.4],
"Amsterdam":[6.1,6.6,9.9,13.7,17.7,20.1,22.3,22.3,19.0,14.6,10.0,6.7],
"Barcelona":[13.7,14.6,16.6,18.4,21.4,25.4,28.4,28.9,26.2,22.4,17.6,14.7],
"Madrid":[10.7,13.2,17.1,19.0,23.3,29.4,33.2,32.8,27.9,20.6,14.6,11.0],
"Stockholm":[-0.7,-0.6,2.9,9.1,15.9,20.2,22.4,21.2,16.1,9.5,4.4,1.1],
"Milan":[6.8,9.2,14.1,18.0,23.0,27.0,29.8,29.3,24.6,18.3,11.6,7.2],
"Copenhagen":[3.1,3.2,5.9,11.0,15.9,19.2,21.6,21.4,17.5,12.4,7.6,4.2],
"Brussels":[6.1,7.0,10.6,14.2,17.9,20.6,23.0,22.6,19.1,14.7,9.7,6.4],
"Lyon":[6.7,8.4,12.9,16.4,20.6,24.4,27.4,27.0,22.6,17.2,10.7,7.0],
"Porto":[14.0,15.1,17.4,18.3,20.2,23.3,25.3,25.6,24.2,21.0,17.0,14.5],
"Prague":[2.2,4.0,9.0,14.7,19.6,22.5,24.6,24.3,19.0,13.3,6.9,3.0],
"Munich":[3.5,5.1,10.0,14.6,19.4,22.3,24.5,24.2,19.4,14.0,7.8,4.1],
"Valencia":[16.4,17.2,19.3,20.8,23.4,27.1,29.6,30.1,27.8,24.1,19.7,16.9],
"Nice":[13.1,13.4,15.6,17.7,21.2,24.7,27.6,27.7,24.7,21.1,16.7,13.7],
"Zurich":[3.0,4.9,9.6,13.7,18.3,21.6,23.7,23.1,18.8,13.9,7.7,3.9],
"Geneva":[4.0,5.8,10.6,14.6,19.2,23.0,25.5,25.0,20.4,14.9,8.4,4.7],
"Hamburg":[4.0,4.9,8.4,13.2,17.9,20.5,22.7,22.5,18.5,13.4,8.2,5.0],
"Dublin":[8.1,8.3,10.2,12.1,14.8,17.6,19.5,19.2,17.0,13.9,10.5,8.3],
"Oslo":[-1.0,-0.3,3.6,9.3,15.8,19.9,21.5,20.2,15.2,8.7,3.2,-0.2],
"Malaga":[17.9,18.6,20.4,21.8,24.4,28.1,30.5,30.9,28.4,24.5,20.8,18.5],
"Palma de Mallorca":[15.4,15.6,17.6,19.6,23.0,27.1,30.1,30.4,27.3,23.5,19.2,16.4],
"Alicante":[16.8,17.6,19.8,21.4,24.2,28.0,30.8,31.3,28.5,24.6,20.3,17.6],
"Seville":[16.0,18.0,21.4,23.0,26.9,32.0,35.9,35.5,31.7,25.6,20.1,16.6],
"Marseille":[11.5,12.7,16.0,18.8,22.9,27.0,29.9,29.5,25.3,20.5,15.2,12.0],
"Montpellier":[11.7,12.8,16.0,18.6,22.4,26.6,29.5,29.2,25.0,20.4,15.2,12.2],
"Athens":[13.3,13.9,16.5,20.4,25.6,30.6,33.5,33.2,28.6,23.0,18.1,14.5],
"Rome":[12.9,13.9,16.5,19.4,23.7,27.9,30.9,31.0,26.9,22.2,17.0,13.6],
"Bologna":[6.2,8.6,13.4,17.8,22.9,27.2,30.1,29.6,25.0,18.9,11.9,6.9],
"Valletta":[15.7,15.6,17.3,19.6,23.6,27.7,30.6,30.8,28.2,24.6,20.6,17.2],
"Limassol":[17.0,17.3,19.3,22.5,26.3,30.1,32.6,32.7,30.5,27.1,22.7,18.6],
"Split":[10.5,11.5,14.3,18.0,23.0,27.0,30.2,29.9,25.3,20.2,15.2,11.7],
"Istanbul":[8.6,9.2,11.6,16.2,20.9,25.5,28.2,28.3,24.7,19.7,15.0,10.7],
"Antalya":[15.0,15.6,18.4,21.7,26.0,31.1,34.4,34.4,31.2,26.5,20.7,16.2],
"Tbilisi":[6.7,8.0,12.9,18.6,23.1,27.2,30.6,30.4,25.7,19.2,12.4,8.2],
"Podgorica":[8.7,10.8,14.6,18.8,24.0,27.8,31.4,31.2,26.7,20.9,14.5,10.0],
"Belgrade":[4.6,7.4,12.9,18.1,23.2,26.2,28.4,28.4,23.6,18.1,11.2,5.6],
"Tirana":[12.2,13.4,16.2,19.4,24.0,28.1,31.2,31.2,27.6,22.5,17.4,13.2],
"Los Angeles":[20.3,20.3,21.0,22.4,23.4,25.6,28.0,28.7,28.1,25.6,22.6,19.9],
"Salzburg":[3.4,5.2,10.2,14.6,19.5,22.2,24.3,23.8,19.2,14.1,7.7,3.7],
"Tokyo":[9.8,10.5,13.9,19.0,23.0,25.6,29.4,30.8,26.9,21.5,16.3,11.9],
"Seoul":[1.6,4.7,10.4,17.2,22.8,26.9,28.8,29.5,25.9,19.8,11.6,4.3],
"Singapore":[30.1,31.2,31.6,31.7,31.6,31.3,30.9,30.9,30.9,31.2,30.6,30.9],
"San Francisco":[14.0,15.7,16.6,17.4,18.2,19.5,19.8,20.5,21.4,20.7,17.2,14.0],
"Toronto":[-0.7,0.4,4.7,11.5,18.4,23.8,26.6,25.5,21.0,13.8,7.4,1.9],
"Vancouver":[6.9,8.2,10.3,13.2,16.7,19.6,22.2,22.2,18.9,13.5,9.2,6.3],
"Edinburgh":[7.0,7.5,9.4,11.9,15.1,17.8,19.6,19.2,16.9,13.4,9.8,7.0],
"Frankfurt":[4.0,5.5,10.0,14.6,19.4,22.5,24.7,24.4,19.9,14.4,8.3,4.8],
"Budapest":[2.7,5.4,11.4,17.0,21.9,24.9,27.3,26.9,22.0,16.1,8.6,3.5],
"Tallinn":[-1.5,-2.2,1.8,8.5,14.9,19.0,21.8,20.6,15.4,9.1,3.4,0.2],
"Ljubljana":[3.4,6.0,11.4,16.0,21.2,24.4,26.6,26.0,20.9,15.2,8.6,3.9],
"Las Palmas":[21.2,21.6,22.7,22.8,23.6,25.2,26.6,27.4,27.2,26.3,24.5,22.5],
"Funchal":[19.4,19.3,20.0,20.6,21.9,23.7,25.5,26.3,25.9,24.4,22.3,20.4],
"New York":[4.0,5.9,10.6,16.7,22.0,26.6,29.4,28.6,24.8,18.3,12.5,6.6],
"Chicago":[0.6,2.7,8.6,15.3,21.5,26.8,28.9,27.9,24.0,16.9,9.4,2.7],
"Miami":[24.7,25.6,27.1,28.5,30.4,31.6,32.5,32.6,31.6,29.6,27.2,25.3],
"San Diego":[18.9,18.9,19.2,20.3,20.9,22.4,24.6,25.7,25.1,23.4,21.1,18.6],
"Montreal":[-5.3,-3.2,2.5,11.6,18.9,23.9,26.3,25.0,20.0,12.7,5.2,-2.3],
"Mexico City":[22.6,24.2,26.5,27.0,26.5,24.8,23.4,23.5,23.0,23.2,23.0,22.2],
"Buenos Aires":[30.4,28.7,26.8,22.9,19.4,16.0,15.6,17.6,19.4,22.3,25.6,28.6],
"Santiago":[29.7,29.2,27.0,23.2,18.6,14.8,14.9,16.7,19.0,22.4,25.8,28.5],
"Sydney":[26.5,26.4,25.3,23.1,20.0,17.6,17.0,18.6,21.4,23.0,24.1,25.8],
"Melbourne":[26.0,26.2,23.9,20.3,16.7,14.1,13.5,15.0,17.3,19.7,22.0,24.2],
"Auckland":[23.7,24.2,22.9,20.4,17.9,15.6,14.8,15.4,16.9,18.5,20.4,22.4],
"Taipei":[19.6,20.3,22.7,26.3,29.4,32.1,34.3,33.8,31.6,28.2,24.6,21.2],
"Hong Kong":[18.6,19.0,21.5,25.0,28.4,30.2,31.4,31.1,30.1,27.8,24.1,20.2],
"Bangkok":[32.0,32.7,33.9,34.9,34.0,33.1,32.7,32.5,32.3,32.0,31.6,31.3],
"Dubai":[24.0,25.4,28.2,32.9,37.6,39.5,40.8,41.3,38.9,35.4,30.5,26.2],
"Tel Aviv":[17.8,18.3,20.3,23.4,25.6,28.2,29.9,30.6,29.4,27.2,23.5,19.6],
"Cape Town":[26.1,26.5,25.4,23.0,20.4,18.4,17.9,18.2,19.7,21.9,23.9,25.4],
"Cairo":[18.9,20.4,23.5,28.3,32.0,33.9,34.2,33.9,32.3,29.6,24.7,20.3],
"Faro":[16, 17, 19, 20, 23, 26, 29, 29, 27, 23, 19, 16],
"Florence":[10, 12, 15, 19, 24, 28, 31, 31, 26, 21, 14, 10],
"Tenerife":[21, 21, 22, 23, 24, 26, 28, 29, 28, 26, 24, 22],
"Chania":[16, 16, 18, 20, 24, 28, 31, 31, 28, 24, 21, 17],
"Krakow":[1, 3, 8, 14, 19, 22, 24, 24, 19, 14, 7, 2],
"Palermo":[15, 15, 17, 19, 23, 27, 30, 30, 28, 24, 20, 16],
"Thessaloniki":[9, 11, 14, 19, 24, 29, 32, 31, 27, 21, 15, 10],
"Sofia":[4, 6, 11, 17, 22, 26, 29, 29, 24, 17, 10, 5],
"Bucharest":[3, 5, 11, 18, 24, 28, 31, 30, 25, 18, 10, 4],
"Medellin":[28, 28, 28, 28, 28, 28, 28, 29, 28, 27, 27, 27],
"Bali":[31, 31, 31, 32, 31, 30, 29, 30, 31, 32, 32, 31],
"Chiang Mai":[29, 32, 35, 36, 34, 32, 31, 31, 31, 31, 30, 28],
"Kuala Lumpur":[32, 33, 33, 33, 33, 33, 32, 32, 32, 32, 31, 31],
"Ho Chi Minh City":[32, 33, 34, 35, 34, 33, 32, 32, 32, 31, 31, 31],
"Playa del Carmen":[28, 28, 30, 31, 32, 32, 33, 33, 32, 31, 29, 28],
"Marrakech":[19, 21, 24, 26, 30, 34, 38, 38, 33, 28, 23, 19],
"Goa":[31, 31, 32, 33, 33, 31, 29, 29, 30, 32, 33, 32],
"Reykjavik":[3, 3, 4, 6, 10, 13, 14, 13, 11, 7, 4, 3],
"Delhi":[20, 24, 30, 37, 40, 39, 35, 34, 34, 33, 28, 22],
"Shanghai":[8, 10, 14, 20, 25, 28, 32, 32, 28, 23, 17, 11],
"Lagos":[32, 33, 33, 32, 31, 30, 29, 29, 30, 31, 32, 32],
"Jakarta":[31, 31, 32, 32, 32, 32, 32, 32, 32, 32, 31, 31],
"Doha":[22, 24, 28, 33, 39, 42, 42, 41, 39, 35, 29, 24],
"Johannesburg":[26, 25, 24, 22, 19, 16, 17, 20, 23, 25, 25, 26],
"Rio de Janeiro":[30, 30, 29, 28, 26, 25, 25, 26, 26, 27, 28, 29],

}

# Mean dew point in the warmest quarter (deg C). Objective replacement for the old 0-100 "mugginess"
# guess. Meteorological comfort scale: <13 dry, 16-18 sticky, 18-21 oppressive, >21 punishing.
DEW={
"Helsinki":11,"London":12,"Paris":12,"Lisbon":15,"Berlin":12,"Vienna":12,"Amsterdam":13,"Barcelona":19,
"Madrid":11,"Stockholm":11,"Milan":17,"Copenhagen":12,"Brussels":12,"Lyon":13,"Porto":15,"Prague":12,
"Munich":12,"Valencia":19,"Nice":18,"Zurich":12,"Geneva":12,"Hamburg":12,"Dublin":12,"Oslo":11,
"Malaga":18,"Palma de Mallorca":19,"Alicante":19,"Seville":15,"Marseille":16,"Montpellier":16,"Athens":15,
"Rome":16,"Bologna":17,"Valletta":19,"Limassol":20,"Split":18,"Istanbul":18,"Antalya":21,"Tbilisi":15,
"Podgorica":16,"Belgrade":15,"Tirana":17,"Los Angeles":14,"Salzburg":12,"Tokyo":22,"Seoul":21,
"Singapore":25,"San Francisco":12,"Toronto":17,"Vancouver":12,"Edinburgh":11,"Frankfurt":12,"Budapest":14,
"Tallinn":11,"Ljubljana":14,"Las Palmas":18,"Funchal":18,
"New York":19,"Chicago":17,"Miami":24,"San Diego":16,"Montreal":17,"Mexico City":12,"Buenos Aires":18,
"Santiago":9,"Sydney":17,"Melbourne":12,"Auckland":14,"Taipei":24,"Hong Kong":24,"Bangkok":25,
"Dubai":22,"Tel Aviv":20,"Cape Town":12,"Cairo":15,
"Faro":17,"Florence":18,"Tenerife":17,"Chania":18,"Krakow":15,"Palermo":19,"Thessaloniki":18,"Sofia":15,"Bucharest":16,"Medellin":18,"Bali":24,"Chiang Mai":22,"Kuala Lumpur":24,"Ho Chi Minh City":25,"Playa del Carmen":24,"Marrakech":12,"Goa":24,"Reykjavik":9,"Delhi":24,"Shanghai":24,"Lagos":24,"Jakarta":25,"Doha":22,"Johannesburg":13,"Rio de Janeiro":23,

}
# Summer mugginess / feels-like oppressiveness 0-100 (higher = worse). Hot+humid scores high; dry heat or cool-damp lower.
# "Good internet" 0-10: median fixed broadband speed, fibre availability AND actual take-up,
# blended. Take-up is what separates the brochure from the lived experience — Germany has Europe's
# second-most homes passed but only ~14% of them on fibre, while Spain pairs 96.5% coverage with
# ~90% take-up. Deliberately NOT a wealth proxy: Germany/Austria/Australia/Belgium are rich and
# mediocre here; Spain, Portugal and Thailand punch far above their income.
NET={
"Helsinki":9.5,"London":7,"Paris":8.5,"Lisbon":9,"Berlin":5,"Vienna":6,"Amsterdam":9,"Barcelona":9.5,
"Madrid":9.5,"Stockholm":9,"Milan":6.5,"Copenhagen":9,"Brussels":6,"Lyon":8.5,"Porto":9,"Prague":7,
"Munich":5,"Valencia":9.5,"Nice":8.5,"Zurich":8.5,"Geneva":8.5,"Hamburg":5,"Dublin":7.5,"Oslo":9,
"Malaga":9.5,"Palma de Mallorca":9.5,"Alicante":9.5,"Seville":9.5,"Marseille":8.5,"Montpellier":8.5,
"Athens":5.5,"Rome":6.5,"Bologna":6.5,"Valletta":9,"Limassol":7,"Split":6.5,"Istanbul":5.5,"Antalya":5.5,
"Tbilisi":6,"Podgorica":5.5,"Belgrade":6,"Tirana":5.5,"Los Angeles":7.5,"Salzburg":6,"Tokyo":9,
"Seoul":9.5,"Singapore":10,"San Francisco":8,"Toronto":7.5,"Vancouver":7.5,"Edinburgh":7,"Frankfurt":5,
"Budapest":8,"Tallinn":8.5,"Ljubljana":7.5,"Las Palmas":9,"Funchal":8.5,
"New York":7.5,"Chicago":7.5,"Miami":7.5,"San Diego":7.5,"Montreal":7.5,"Mexico City":5.5,
"Buenos Aires":5,"Santiago":7,"Sydney":6,"Melbourne":6,"Auckland":8,"Taipei":9,"Hong Kong":9.5,
"Bangkok":8.5,"Dubai":9,"Tel Aviv":7.5,"Cape Town":5.5,"Cairo":5,
"Faro":8.5,"Florence":6.5,"Tenerife":9,"Chania":8,"Krakow":8,"Palermo":6.5,"Thessaloniki":8,"Sofia":8,"Bucharest":9.5,"Medellin":6.5,"Bali":6.5,"Chiang Mai":7,"Kuala Lumpur":7.5,"Ho Chi Minh City":7,"Playa del Carmen":6,"Marrakech":5.5,"Goa":6,"Reykjavik":9.5,"Delhi":6,"Shanghai":7,"Lagos":5,"Jakarta":6,"Doha":8,"Johannesburg":5.5,"Rio de Janeiro":6,

}
# Personal freedom / civil liberties 0-100 (higher = freer), country-level (Freedom House-style)
FREE={
"Helsinki":100,"London":93,"Paris":90,"Lisbon":96,"Berlin":94,"Vienna":93,"Amsterdam":97,"Barcelona":92,
"Madrid":92,"Stockholm":100,"Milan":88,"Copenhagen":100,"Brussels":96,"Lyon":90,"Porto":96,"Prague":91,
"Munich":94,"Valencia":92,"Nice":90,"Zurich":96,"Geneva":96,"Hamburg":94,"Dublin":97,"Oslo":100,
"Malaga":92,"Palma de Mallorca":92,"Alicante":92,"Seville":92,"Marseille":90,"Montpellier":90,"Athens":86,
"Rome":88,"Bologna":88,"Valletta":90,"Limassol":87,"Split":85,"Istanbul":32,"Antalya":32,"Tbilisi":58,
"Podgorica":62,"Belgrade":60,"Tirana":65,"Los Angeles":83,"Salzburg":93,"Tokyo":96,"Seoul":83,
"Singapore":48,"San Francisco":83,"Toronto":97,"Vancouver":97,"Edinburgh":93,"Frankfurt":94,"Budapest":66,
"Tallinn":94,"Ljubljana":92,"Las Palmas":92,"Funchal":96,
"New York":83,"Chicago":83,"Miami":83,"San Diego":83,"Montreal":97,"Mexico City":60,"Buenos Aires":85,
"Santiago":94,"Sydney":95,"Melbourne":95,"Auckland":99,"Taipei":94,"Hong Kong":41,"Bangkok":36,
"Dubai":18,"Tel Aviv":74,"Cape Town":79,"Cairo":18,
"Faro":96,"Florence":88,"Tenerife":92,"Chania":86,"Krakow":82,"Palermo":88,"Thessaloniki":86,"Sofia":78,"Bucharest":83,"Medellin":70,"Bali":58,"Chiang Mai":36,"Kuala Lumpur":52,"Ho Chi Minh City":19,"Playa del Carmen":60,"Marrakech":37,"Goa":63,"Reykjavik":100,"Delhi":63,"Shanghai":12,"Lagos":43,"Jakarta":58,"Doha":25,"Johannesburg":79,"Rio de Janeiro":74,

}
DARK_H=120   # a month under ~120 h of sun is under 4 h of sun a day: a genuinely dark month

# ---- structural checks, before assembly ----
# dict(zip(COLS,row)) truncates silently, so a row that is one value short loses its last field
# and a row one value long drops it on the floor. Both have to be caught here, not downstream.
_err=[]
for i,row in enumerate(R):
    if len(row)!=len(COLS):
        _err.append(f"row {i} ({row[0]!r}) has {len(row)} values, COLS has {len(COLS)}")
_names=[row[0] for row in R]
for n in sorted({n for n in _names if _names.count(n)>1}):
    _err.append(f"duplicate city name {n!r} ({_names.count(n)} rows)")
for tname,table in (("MONTHLY",MONTHLY),("TMAX",TMAX),("DEW",DEW),("NET",NET),("FREE",FREE)):
    missing=[n for n in _names if n not in table]
    extra=[n for n in table if n not in _names]
    if missing: _err.append(f"{tname} is missing {len(missing)}: {', '.join(missing[:6])}")
    if extra:   _err.append(f"{tname} has {len(extra)} cities not in R: {', '.join(extra[:6])}")
for tname,table,length in (("MONTHLY",MONTHLY,12),("TMAX",TMAX,12)):
    for n,vals in table.items():
        if len(vals)!=length:
            _err.append(f"{tname}[{n!r}] has {len(vals)} values, expected {length}")
        elif not all(isinstance(v,(int,float)) and math.isfinite(v) for v in vals):
            _err.append(f"{tname}[{n!r}] contains a non-finite value")
if _err:
    raise CityDataError("dataset is not shippable:\n  - "+"\n  - ".join(_err)+
                        "\nFix the tables in build.py and re-run; nothing was written.")

cities=[]
for row in R:
    d=dict(zip(COLS,row))
    d["eu"]=bool(d["eu"])
    d["hemi"]= 1 if d["lat"]>=0 else -1                   # southern cities have inverted seasons
    d["daylight"]=daylight(d["lat"])                      # hours of light at the LOCAL winter solstice
    m=MONTHLY[d["name"]]; t=TMAX[d["name"]]
    d["months"]=m                                         # calendar Jan..Dec sunshine, for the climate strip
    d["tmax"]=t                                           # calendar Jan..Dec average daily high
    d["gloom"]=sum(1 for x in m if x<DARK_H)              # how many months of the year are dark
    d["winterT"]=min(t)                                   # coldest month's average high = "winter character"
    d["dew"]=DEW[d["name"]]                               # summer mugginess, measured
    d["net"]=NET[d["name"]]                               # internet: speed + availability + take-up
    d["trough"]=round(sum(sorted(m)[:4])/4)               # avg sun across the 4 darkest months (hemisphere-safe)
    d["free"]=FREE[d["name"]]
    cities.append(d)

# ---- factor + category metadata ----
CATS=[
 {"key":"climate","label":"Climate"},
 {"key":"nature","label":"Nature & Environment"},
 {"key":"urban","label":"Everyday Quality of Life"},
 {"key":"cost","label":"Cost"},
 {"key":"culture","label":"Culture & Vibrancy"},
 {"key":"settle","label":"Connectivity & Settling"},
]
# dir: high(more=better), low(less=better), afford, vibr, target(closest to your ideal=100%)
# rate = plain-language note on what the 0-100% rating measures for each city
FACTORS=[
 {"key":"comfy","cat":"climate","label":"Comfortable months","dir":"comfy","fmt":"mo","rate":"How much of the year sits in YOUR comfortable temperature range. Each month scores by how close its typical daytime high is to your range — so a short summer and a brutal one both lose. Set the range in the sliders; a narrow range means you're fussy."},
 {"key":"gloom","ord":1,"cat":"climate","label":"Few dark months","dir":"low","fmt":"mo","rate":"Months averaging under 4 hours of sun a day. This is the Nordic-winter factor, deliberately measured separately from temperature — darkness and cold are different miseries. 100% = fewest dark months."},
 {"key":"winterT","cat":"climate","label":"Winter character","dir":"target","target":3,"tol":12,"fmt":"c","rate":"The coldest month's average daytime high, scored against YOUR ideal winter. Set it cold if you want proper snowy winters, mild if you want to escape them — this factor takes no side."},
 {"key":"dew","cat":"climate","label":"Dry summer air","dir":"low","fmt":"dp","rate":"Measured summer dew point — how sticky the air actually feels. Under 13°C is dry and pleasant, 16-18 sticky, 18-21 oppressive, above 21 punishing. 100% = driest air."},
 {"key":"pm25","cat":"nature","label":"Clean air (PM2.5)","dir":"low","fmt":"ug","rate":"Lower fine-particle pollution = better. 100% = cleanest air."},
 {"key":"green","cat":"nature","label":"Green space (m²/person)","dir":"high","fmt":"m","rate":"More parkland per person = better. 100% = greenest."},
 {"key":"nature","cat":"nature","label":"Outdoors access","dir":"high","fmt":"s","rate":"Proximity to coast/mountains/nature = better. 100% = best access."},
 {"key":"resil","cat":"nature","label":"Climate resilience","dir":"high","fmt":"s","rate":"Lower long-term heat/drought/water-stress risk = better. 100% = most resilient."},
 {"key":"safety","cat":"urban","label":"Safety","dir":"high","fmt":"i","rate":"Higher safety index = better. 100% = safest."},
 {"key":"health","cat":"urban","label":"Healthcare","dir":"high","fmt":"i","rate":"Better healthcare access/quality = better. 100% = best."},
 {"key":"transit","cat":"urban","label":"Public transit","dir":"high","fmt":"i","rate":"Better metro/tram/rail = better. 100% = best."},
 {"key":"clean","cat":"urban","label":"Cleanliness","dir":"high","fmt":"i","rate":"Cleaner streets = better. 100% = cleanest."},
 {"key":"noise","cat":"urban","label":"Quiet","dir":"low","fmt":"i","rate":"Less noise = better. 100% = quietest."},
 {"key":"openness","cat":"urban","label":"Openness / diversity","dir":"high","fmt":"s","rate":"More open, diverse, welcoming = better. 100% = most."},
 {"key":"net","cat":"urban","label":"Good internet","dir":"high","fmt":"s","rate":"Fast, reliable, actually-available internet — median broadband speed combined with fibre coverage and how many people are really on it. Rich doesn't mean good: Germany and Australia lag badly, while Spain, Portugal and Thailand are excellent. 100% = best."},
 {"key":"buy","cat":"cost","label":"Property price","dir":"low","fmt":"eur","rate":"Typical asking price per square metre to buy. Lower = more home for your money, whatever your budget. 100% = cheapest."},
 {"key":"col","cat":"cost","label":"Cost of living","dir":"low","fmt":"n","rate":"Lower day-to-day costs = better. 100% = cheapest."},
 {"key":"tax","cat":"cost","label":"Low tax burden","dir":"low","fmt":"n","rate":"Lower local personal tax = better. 100% = lightest tax."},
 {"key":"culture","cat":"culture","label":"Culture & character","dir":"high","fmt":"s","rate":"Cultural richness AND soul/character combined — a lively, authentic scene, not just amenities. Sterile-but-polished places (Singapore) score lower than their museum count suggests; soulful cities (Rome, Lisbon, Tokyo) score high."},
 {"key":"pop","cat":"culture","label":"City size / vibrancy","dir":"vibr","fmt":"p","rate":"Bigger, busier metro = better. 100% = largest."},
 {"key":"hub","cat":"settle","label":"Flight connectivity","dir":"high","fmt":"s","rate":"Bigger airport / more direct routes = better. 100% = best-connected."},
 {"key":"english","cat":"settle","label":"English spoken","dir":"high","fmt":"e","rate":"More widely-spoken English = better. 100% = most (native English on top)."},
 {"key":"visa","ord":1,"cat":"settle","label":"Easy residency","dir":"high","fmt":"s","rate":"How straightforward it is for a qualified foreigner to get long-term residency here — work, remote-work, retirement and investor routes, and how much friction each carries. Nationality-neutral: if you already hold rights here (an EU passport in the EU, say), treat this factor as solved and turn it down."},
 {"key":"cit","ord":1,"cat":"settle","label":"Fast citizenship path","dir":"low","fmt":"y","rate":"Typical years of residency before naturalisation is possible. Fewer = better. 100% = fastest."},
]
# provenance: short "where this number comes from" note per factor, shown in the city detail panel
SRC={
 "comfy":"Derived from 12 monthly average daily highs (climate normals) scored against your comfort range",
 "gloom":"Count of months under 120 h of sunshine; monthly sun climatology",
 "winterT":"Coldest month's average daily high, climate normals",
 "dew":"Mean dew point in the warmest quarter, climate normals",
 "pm25":"Annual mean PM2.5 µg/m³, WHO/IQAir-style city data",
 "green":"Urban green space m²/person, city reports (rough)",
 "nature":"Author estimate 0–10: coast/mountains/nature within reach",
 "resil":"Author estimate 0–10 from heat/drought/water-stress outlooks",
 "safety":"Safety index, Numbeo-style crowdsourced data",
 "health":"Healthcare access/quality index estimate",
 "transit":"Public transit quality index estimate",
 "clean":"Street cleanliness index estimate",
 "noise":"Noise level index estimate (lower = quieter)",
 "openness":"Author estimate 0–10: openness to foreigners/diversity",
 "net":"Composite 0–10 from Ookla median fixed broadband speed + FTTH Council fibre coverage and take-up; country baseline, nudged for cities whose infrastructure genuinely differs (islands, tech hubs)",
 "buy":"Asking prices €/m² from property portals (Idealista etc.), 2025",
 "col":"Cost-of-living index (higher = pricier)",
 "tax":"Effective personal tax burden estimate, 0–100",
 "culture":"Author estimate 0–10: cultural richness and character",
 "hub":"Author estimate 0–10: airport size and direct-route breadth",
 "pop":"Metro-area population, millions",
 "english":"EF English Proficiency Index country score, adjusted where a city genuinely differs (Quebec, Sicily, expat coasts) (700 = native)",
 "visa":"Author estimate 0–10: how open the country is to qualified foreign residents (nationality-neutral)",
 "cit":"Typical naturalisation timeline in years for a foreign resident",
}
for f in FACTORS: f["src"]=SRC[f["key"]]

# How much to trust each number, used by the stress test to wobble soft data harder than hard data.
#   high = measured physical/market data · med = third-party index · low = author judgement call
CONF={
 "comfy":"high","gloom":"high","winterT":"high","dew":"med",
 "pm25":"med","green":"med","nature":"low","resil":"low",
 "safety":"med","health":"med","transit":"med","clean":"med","noise":"med","openness":"low","net":"med",
 "buy":"high","col":"med","tax":"med",
 "culture":"low","pop":"high",
 "hub":"low","english":"med","visa":"low","cit":"med",
}
for f in FACTORS: f["conf"]=CONF[f["key"]]

DEFAULT_TARGETS={"winterT":3}          # neutral winter ideal; set it cold if you like proper winters
DEFAULT_BAND={"lo":22,"hi":26}         # your comfortable daytime range; narrow = fussy, wide = easygoing
GATE={"key":"free","T":90,"p":2}   # freedom gate: full pass at >=90; graduated ding below; steep tank for the unfree
DEFAULT_SEV=80
# FLAT model: each factor has one absolute importance weight (0-100). Score = sum(weight*rating)/sum(weight).
# No category math — categories are only visual colour groups.
# Rebalanced for the new climate model. The old set gave 72% of climate weight to four factors
# that measured nearly the same thing (r~0.63), so climate's real influence was far above its
# nominal 37%. With the double-counting gone these are neutral-ish defaults, not a personal profile.
DEFAULT_FW={
 "comfy":70,"gloom":55,"winterT":18,"dew":32,
 "pm25":30,"green":22,"nature":24,"resil":16,
 "safety":48,"health":40,"transit":32,"clean":30,"noise":20,"openness":30,"net":34,
 "buy":70,"col":48,"tax":24,
 "culture":40,"pop":34,
 "hub":36,"english":34,"visa":30,"cit":12,
}
# The same trap the climate rebalance above walked out of is now open under "everyday life", and it
# is left documented rather than silently re-tuned, because which way to correct it is a judgement
# about what this tool is for, not an arithmetic error. Measured on the current field:
#   nominal share -> effective share of score variance (covariance allocation)
#     everyday life  28.2% -> 58.9%      cost  17.1% -> -25.1%
#     climate        21.1% -> 23.1%      nature 11.1% -> 23.1%
#     settling       13.5% -> 16.2%      culture 8.9% ->   3.8%
# Everyday life is therefore the real dominant axis at roughly twice its nominal weight, because its
# seven factors overlap heavily (safety~clean r=0.77, clean~noise 0.76, health~transit 0.72), while
# cost acts as a suppressor pulling against them: buy~health is -0.71 and buy~transit -0.66, so
# expensive cities are also the safe, well-served ones. Net effect at these defaults is that price
# correlates +0.30 with the final score - the top ten median is EUR 5,316/m2 against EUR 2,300 for
# the bottom ten. The cost sliders do work (doubling them puts Tenerife and Las Palmas first), so
# this is a property of the DEFAULTS, not a broken mechanism.
# Also worth knowing before touching these: buy and col correlate at 0.89 and carry 14.2% of the
# total between them, which is close to counting the same thing twice.

DROP={"eu","hemi","trough"}   # computed for build-time use; nothing in the browser reads them
slim=[{k:v for k,v in c.items() if k not in DROP} for c in cities]
mapPaths=json.load(open("mappaths.json"))
payload={"cities":slim,"cats":CATS,"factors":FACTORS,
         "defFW":DEFAULT_FW,"defTargets":DEFAULT_TARGETS,"defBand":DEFAULT_BAND,
         "gate":GATE,"defSev":DEFAULT_SEV,"mapPaths":mapPaths}

# ---- verification ----
# Winsorised normalisation: a single outlier must not define the whole scale.
# (Raw min-max let Tbilisi's 583 m² set 100% on affordability, squashing every realistic
#  candidate into the bottom half of the highest-weighted cost factor.)
P_LO,P_HI=0.05,0.95
def _pct(vals,q):
    a=sorted(vals); i=q*(len(a)-1); lo=int(math.floor(i)); hi=int(math.ceil(i))
    return a[lo] if lo==hi else a[lo]+(a[hi]-a[lo])*(i-lo)
def _band(vals): return _pct(vals,P_LO),_pct(vals,P_HI)
def _clamp01(x): return 0.0 if x<0 else (1.0 if x>1 else x)
def norm_high(vals,v):
    a,b=_band(vals); return 0 if b==a else _clamp01((v-a)/(b-a))
def norm_low(vals,v):
    a,b=_band(vals); return 0 if b==a else _clamp01((b-v)/(b-a))
pool=cities
def tgt(v,target,tol): return max(0.0,1-abs(v-target)/tol)
def month_comfort(t,lo,hi):
    """Plateau inside [lo,hi]; outside, falls linearly to zero over the width of the band itself.
       So a narrow band = fussy (steep falloff), a wide band = easygoing. One control, two jobs."""
    if lo<=t<=hi: return 1.0
    fall=max(3.0,hi-lo)
    d=(lo-t) if t<lo else (t-hi)
    return max(0.0,1-d/fall)
def comfy_months(c,band): return sum(month_comfort(t,band["lo"],band["hi"]) for t in c["tmax"])
# Ordinal factors: dark months, residency openness and years-to-citizenship carry only 8 distinct
# values each across the whole field, so treating them as continuous and winsorising at 5/95 pinned
# half the cities to exactly 1.0 — 51 of 100 on residency alone. That is not an outlier problem,
# which is what winsorisation is for; it is a mass-point problem. A midrank spreads them by how many
# cities each actually beats, so "no dark months" reads as "better than 48, tied with 52" rather
# than as a perfect score shared by half the world.
def norm_rank(vals,v,high):
    n=len(vals) or 1
    better=sum(1 for x in vals if (x<v if high else x>v))
    same=sum(1 for x in vals if x==v)
    return (better+0.5*same)/n
def normf(f,c,targets,band=DEFAULT_BAND):
    k=f["key"]
    if f["dir"]=="target": return tgt(c[k],targets[k],f["tol"])
    if f.get("ord"): return norm_rank([x[k] for x in pool],c[k],f["dir"]=="high")
    if f["dir"]=="comfy":
        vals=[comfy_months(x,band) for x in pool]; return norm_high(vals,comfy_months(c,band))
    if f["dir"]=="vibr": return norm_high([math.log(x["pop"]) for x in pool],math.log(c["pop"]))
    vals=[x[k] for x in pool]
    return norm_high(vals,c[k]) if f["dir"]=="high" else norm_low(vals,c[k])
# ---- GATE (non-compensatory): freedom is a pass/fail multiplier, not a weighted factor ----
# Free societies (>= T) pass with mult 1.0 (no help). Unfree ones are multiplied DOWN, hard.
def gate_floor(sev): return 1-(sev/100.0)*0.85
def gate_mult(c,sev=DEFAULT_SEV):
    f=c[GATE["key"]]
    if f>=GATE["T"]: return 1.0
    fl=gate_floor(sev); return fl+(1-fl)*(f/GATE["T"])**GATE["p"]
def base_score(c,fw,targets=DEFAULT_TARGETS):
    T=sum(fw[f["key"]] for f in FACTORS) or 1
    return sum((fw[f["key"]]/T)*normf(f,c,targets) for f in FACTORS)
def score_city(c,fw,targets=DEFAULT_TARGETS,sev=DEFAULT_SEV):
    return base_score(c,fw,targets)*gate_mult(c,sev)
ranked=sorted(pool,key=lambda c:-score_city(c,DEFAULT_FW))
print("=== default ranking (%d cities) ==="%len(pool))
for i,c in enumerate(ranked,1):
    print(f"{i:2}. {c['name']:<20} {score_city(c,DEFAULT_FW)*100:5.1f}  comfy {comfy_months(c,DEFAULT_BAND):4.1f}mo  dark {c['gloom']:>2}mo  winter {c['winterT']:>5.1f}C  EUR{c['buy']:>6}/m2")
# category weight readout (default)
Tw=sum(DEFAULT_FW[f['key']] for f in FACTORS)
print("category shares:", {ct['key']:round(100*sum(DEFAULT_FW[f['key']] for f in FACTORS if f['cat']==ct['key'])/Tw) for ct in CATS})
# ---- checks ----
# These used to print and exit 0, so a build could announce a defect and ship it anyway.
# Everything below now accumulates and raises before a single byte is written.
err=[]
need=[f["key"] for f in FACTORS if f["key"]!="comfy"]+["daylight","tmax","months","hemi","free","lat","lon"]
miss=[(c['name'],k) for c in cities for k in need if k not in c or c[k] is None]
print("\nmissing:",miss or "none")
if miss: err+= [f"{n} is missing {k!r}" for n,k in miss]
bad=[c['name'] for c in cities if len(c['tmax'])!=12 or len(c['months'])!=12]
print("bad monthly arrays:",bad or "none")
if bad: err+= [f"{n} has a monthly array that is not 12 long" for n in bad]
nonfinite=[(c['name'],k) for c in cities for k in need
           if isinstance(c.get(k),(int,float)) and not math.isfinite(c[k])]
if nonfinite: err+= [f"{n}.{k} is not a finite number" for n,k in nonfinite]
south=[c['name'] for c in cities if c['hemi']<0]
print(f"southern hemisphere ({len(south)}):",", ".join(south))
print("daylight sanity (winter solstice hours) — Sydney/Melbourne should be ~9-10, not ~14:")
for n in ["Helsinki","Sydney","Melbourne","Cape Town","Singapore"]:
    c=[x for x in cities if x['name']==n][0]; print(f"   {n:<12}{c['daylight']:>6} h")
# the author's own stated invariant: southern-hemisphere cities must get their LOCAL winter
for c in cities:
    if not 0<=c['daylight']<=24: err.append(f"{c['name']} daylight {c['daylight']} is not a real number of hours")
for n,lo,hi in [("Sydney",8.5,11.0),("Melbourne",8.5,11.0),("Cape Town",8.5,11.0)]:
    v=[x for x in cities if x['name']==n][0]['daylight']
    if not lo<=v<=hi: err.append(f"{n} winter daylight {v} h is outside {lo}-{hi} h — the hemisphere flip has regressed")
# Factors that are national by definition must not vary between cities in the same country.
# The 75->100 expansion introduced exactly this drift by re-typing country values per city, so
# it is asserted rather than trusted. `net`, `english` and `tax` are deliberately excluded: they
# are country baselines the author adjusts per city, which their descriptions now say.
NATIONAL=("free","visa","cit")
_bycountry={}
for c in cities: _bycountry.setdefault(c["country"],[]).append(c)
for country,group in sorted(_bycountry.items()):
    for f in NATIONAL:
        vals={c[f] for c in group}
        if len(vals)>1:
            spread=", ".join(f"{c['name']}={c[f]}" for c in group)
            err.append(f"{f!r} is national but varies within {country}: {spread}")
if err:
    raise CityDataError("refusing to write index.html:\n  - "+"\n  - ".join(err))

# ---- emit HTML ----
with open("template.html") as f: tpl=f.read()
if tpl.count("/*DATA*/")!=1:
    raise CityDataError(f"template.html contains {tpl.count('/*DATA*/')} /*DATA*/ tokens, expected exactly 1. "
                        "Zero would ship a page whose script cannot parse.")
html=tpl.replace("/*DATA*/", json.dumps(payload))
with open("index.html","w") as f: f.write(html)
print("\nWrote index.html (%d KB)"%(len(html)//1024))
