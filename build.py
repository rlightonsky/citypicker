#!/usr/bin/env python3
"""Build Eurescape v2 — assemble dataset, compute winter daylight, verify, emit index.html."""
import json, math

# ---- raw city data ----
# fields: name,country,cc,eu,bench,lat,lon,
#   winterSun(Dec hrs),janTemp,wet(winter rain days/mo),julyHigh,heat(days>35),pm25,
#   green(m2/cap),nature(0-10),resil(0-10),safety,health,transit,clean,noise(low),openness(0-10),
#   buy(eur/m2),col(index low),hub(0-10),culture(0-10),pop(M),english(EF),tax(low 0-100),visa(0-10),cit(yrs low)
COLS = ["name","country","cc","eu","bench","lat","lon","winterSun","janTemp","wet","julyHigh",
        "heat","pm25","green","nature","resil","safety","health","transit","clean","noise",
        "openness","buy","col","hub","culture","pop","english","tax","visa","cit"]

R = [
["Helsinki","Finland","FI",1,0,60.17,24.94,26,-4,10,22,0,6,100,9,10,75,74,78,85,28,7,6500,70,7.5,5.5,1.5,603,80,10,5],
["London","United Kingdom","GB",0,0,51.51,-0.13,46,5,11,24,1,11,27,4,9,45,74,80,46,59,9,8350,72,10,10,14,700,60,5,5],
["Paris","France","FR",1,0,48.85,2.35,51,5,10,26,3,12,11,4,8,48,78,82,39,61,8,9490,74,9.5,10,12.5,539,78,9,5],
["Lisbon","Portugal","PT",1,0,38.72,-9.14,142,12,9,28,4,9,22,8,6,70,72,65,58,48,8,6069,55,7.5,8,2.9,612,68,9,5],
["Berlin","Germany","DE",1,0,52.52,13.40,37,1,10,25,2,12,39,5,8,55,76,82,60,46,9,7000,65,8,9.5,5,615,75,9,5],
["Vienna","Austria","AT",1,0,48.21,16.37,51,1,8,27,3,12,120,7,8,74,79,88,81,32,7,7770,68,8.5,8.5,2.9,616,75,9,10],
["Amsterdam","Netherlands","NL",1,0,52.37,4.90,51,4,12,22,1,11,45,4,7,68,75,80,66,43,9,9437,75,9.5,8.5,2.5,624,72,9,5],
["Barcelona","Spain","ES",1,0,41.39,2.17,138,10,5,29,2,15,18,8,5,50,78,78,50,52,9,4800,58,8.5,9,5.5,540,65,9,10],
["Madrid","Spain","ES",1,0,40.42,-3.70,124,6,6,33,15,10,18,6,4,62,78,82,54,54,8,5832,55,9,9,6.7,540,60,9,10],
["Stockholm","Sweden","SE",1,0,59.33,18.07,33,-2,9,23,0,6,90,9,10,55,70,80,80,29,8,8380,70,7.5,7.5,2.5,609,78,9,5],
["Milan","Italy","IT",1,0,45.46,9.19,59,3,6,30,6,25,15,6,6,52,75,70,35,65,7,5628,70,8.5,8,4.3,513,72,9,10],
["Copenhagen","Denmark","DK",1,0,55.68,12.57,38,1,11,22,0,10,35,6,9,74,76,78,78,36,8,8405,82,8.5,7,2.1,611,82,9,9],
["Brussels","Belgium","BE",1,0,50.85,4.35,45,4,12,23,1,13,28,4,8,52,78,68,48,52,8,3522,68,8,6.5,2.5,608,80,9,5],
["Lyon","France","FR",1,0,45.76,4.84,54,3,9,28,5,13,28,7,7,55,78,72,62,47,7,5000,68,6,6.5,2.3,539,78,9,5],
["Porto","Portugal","PT",1,0,41.15,-8.61,120,10,12,25,2,10,30,7,7,72,72,60,63,43,7,3500,50,6,6,1.7,612,68,9,5],
["Prague","Czechia","CZ",1,0,50.08,14.44,47,0,8,25,3,15,35,5,8,72,75,80,65,45,6,6126,55,7,7,2.7,582,55,9,5],
["Munich","Germany","DE",1,0,48.14,11.58,49,0,9,24,2,12,45,9,8,78,79,82,72,42,7,9500,72,8.5,7.5,2.9,615,75,9,5],
["Valencia","Spain","ES",1,0,39.47,-0.38,155,11,5,30,5,11,25,7,4,68,78,65,60,46,8,2600,50,5.5,6,2.5,540,62,9,10],
["Nice","France","FR",1,0,43.70,7.27,139,9,6,28,2,12,25,9,6,55,78,60,55,50,6,6000,72,6.5,5.5,1.0,539,78,9,5],
["Zurich","Switzerland","CH",0,0,47.38,8.54,35,1,10,25,3,10,60,9,9,82,82,85,82,30,7,18229,115,8,6.5,1.4,564,40,9,10],
["Geneva","Switzerland","CH",0,0,46.20,6.14,45,2,10,26,4,11,45,9,9,78,82,78,79,34,8,15000,112,7,6,1.0,564,45,9,10],
["Hamburg","Germany","DE",1,0,53.55,9.99,35,2,12,23,1,12,35,5,8,62,78,75,65,44,8,6500,68,6.5,6.5,5.1,615,75,9,5],
["Dublin","Ireland","IE",1,0,53.35,-6.26,53,5,13,20,0,8,30,7,9,52,60,55,62,41,8,8230,78,7.5,6.5,2.0,700,62,9,5],
["Oslo","Norway","NO",0,0,59.91,10.75,35,-3,9,22,0,7,95,10,10,68,74,72,78,33,8,9332,90,7,6,1.5,613,70,9,7],
["Malaga","Spain","ES",1,0,36.72,-4.42,170,12,5,31,8,11,20,8,3,65,76,55,60,48,8,3500,52,6.5,6,1.7,540,60,9,10],
["Palma de Mallorca","Spain","ES",1,0,39.57,2.65,150,11,6,31,5,10,25,8,3,62,74,50,58,50,8,4200,58,6.5,5.5,1.2,540,62,9,10],
["Alicante","Spain","ES",1,0,38.35,-0.48,165,12,4,31,6,11,20,7,3,62,76,50,58,46,7,2400,50,5.5,5,0.8,540,60,9,10],
["Seville","Spain","ES",1,0,37.39,-5.98,160,11,6,36,30,12,15,6,2,65,76,58,58,50,7,2800,50,5,7,1.9,540,60,9,10],
["Marseille","France","FR",1,0,43.30,5.37,135,7,6,29,4,14,20,8,5,42,76,60,40,58,7,4000,65,6,6.5,1.9,539,78,9,5],
["Montpellier","France","FR",1,0,43.61,3.88,130,7,6,29,5,13,25,7,5,55,78,60,58,48,7,4200,62,4.5,5.5,0.8,539,78,9,5],
["Athens","Greece","GR",1,0,37.98,23.73,127,10,8,34,20,16,6,7,3,52,60,60,45,60,6,2500,55,8,8,3.6,592,65,9,7],
["Rome","Italy","IT",1,0,41.90,12.50,120,8,8,31,8,14,30,6,5,52,66,58,40,62,7,3300,68,8.5,9.5,4.3,513,72,9,10],
["Bologna","Italy","IT",1,0,44.49,11.34,80,3,7,31,8,20,30,6,6,58,72,62,55,50,8,3500,65,6,7,1.0,513,72,9,10],
["Valletta","Malta","MT",1,0,35.90,14.51,155,13,8,32,6,13,5,6,3,66,68,40,55,55,6,3800,65,5.5,6,0.55,700,50,9,5],
["Limassol","Cyprus","CY",1,0,34.71,33.02,170,12,6,33,12,16,20,7,3,72,65,35,62,48,6,3500,62,5.5,5,0.25,537,35,9,7],
["Split","Croatia","HR",1,0,43.51,16.44,110,8,8,30,7,16,20,9,5,78,62,45,60,50,5,3500,55,5,6,0.35,617,55,9,8],
["Istanbul","Turkey","TR",0,0,41.01,28.98,71,6,12,29,5,20,7,6,4,58,68,65,48,68,5,1800,40,9.5,8.5,16,488,50,5,5],
["Antalya","Turkey","TR",0,0,36.90,30.70,150,10,9,34,25,18,15,9,3,68,65,45,58,55,5,1500,38,6.5,5,2.6,488,50,5,5],
["Tbilisi","Georgia","GE",0,0,41.72,44.78,90,3,7,31,12,20,25,8,5,78,60,55,58,60,5,1200,38,5.5,6,1.2,541,25,8,10],
["Podgorica","Montenegro","ME",0,0,42.44,19.26,107,5,11,33,20,24,30,9,4,62,55,40,55,55,5,1800,45,4.5,4.5,0.2,560,30,5,10],
["Belgrade","Serbia","RS",0,0,44.79,20.45,65,1,9,29,8,26,20,5,5,65,58,55,50,58,5,3333,45,6.5,6.5,1.7,579,40,5,3],
["Tirana","Albania","AL",0,0,41.33,19.82,120,7,10,32,12,22,15,8,4,60,50,45,45,62,5,1500,42,5,5,0.9,555,40,6,5],
["Los Angeles","USA","US",0,0,34.05,-118.24,215,15,4,29,8,12,35,9,3,42,68,45,50,60,9,9000,78,9.5,9,13,700,55,10,0],
["Salzburg","Austria","AT",1,0,47.80,13.05,48,-1,11,25,3,12,40,10,8,80,79,60,82,30,6,6500,68,4,7,0.3,616,75,9,10],
["Tokyo","Japan","JP",0,0,35.68,139.65,180,6,5,31,8,12,5,6,5,80,80,95,85,55,5,8000,75,9.5,9,37,460,60,4,5],
["Seoul","South Korea","KR",0,0,37.57,126.98,150,-2,4,29,6,25,10,6,5,78,80,92,78,58,4,9000,70,9,8,26,520,55,4,5],
["Singapore","Singapore","SG",0,0,1.35,103.82,120,26,17,31,2,15,66,5,6,90,88,90,95,55,6,15000,95,9.5,5,6,700,45,3,10],
["San Francisco","USA","US",0,0,37.77,-122.42,150,11,10,21,3,10,20,9,3,55,75,65,55,55,9,13000,90,9,8,4.7,700,60,10,0],
["Toronto","Canada","CA",0,0,43.65,-79.38,70,-5,12,27,4,8,30,6,8,62,78,70,72,45,9,9000,78,8.5,8,6.4,700,55,6,3],
["Vancouver","Canada","CA",0,0,49.28,-123.12,50,4,18,22,2,8,35,10,6,65,78,72,78,40,9,11000,82,8,7,2.6,700,55,6,3],
["Edinburgh","United Kingdom","GB",0,0,55.95,-3.19,40,4,12,19,0,8,50,8,9,65,74,62,68,40,8,5500,70,6.5,8,0.9,700,60,5,6],
["Frankfurt","Germany","DE",1,0,50.11,8.68,38,1,10,26,4,12,40,6,8,60,78,82,70,48,8,7000,72,9.5,7,2.3,615,75,9,5],
["Budapest","Hungary","HU",1,0,47.50,19.04,48,0,8,28,6,18,25,6,6,70,66,78,62,48,5,3000,50,7,8,1.8,560,55,9,8],
["Tallinn","Estonia","EE",1,0,59.44,24.75,18,-4,10,21,0,6,50,8,10,72,70,72,78,32,6,3500,58,6,6,0.45,590,50,9,8],
["Ljubljana","Slovenia","SI",1,0,46.05,14.51,50,0,11,27,5,18,55,10,8,78,72,55,78,35,6,4000,60,5,6,0.3,617,65,9,10],
["Las Palmas","Spain","ES",1,0,28.12,-15.43,179,18,5,27,1,10,20,8,7,68,70,55,60,52,7,2900,48,7,6,0.65,540,58,9,10],
["Funchal","Portugal","PT",1,0,32.65,-16.91,162,16,8,26,0,7,30,9,7,78,62,45,72,42,6,3400,52,5.5,6,0.26,612,64,9,5],
]

def daylight(lat):
    decl=-23.44; x=-math.tan(math.radians(lat))*math.tan(math.radians(decl))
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
}
# Summer mugginess / feels-like oppressiveness 0-100 (higher = worse). Hot+humid scores high; dry heat or cool-damp lower.
MUG={
"Helsinki":42,"London":42,"Paris":45,"Lisbon":48,"Berlin":42,"Vienna":44,"Amsterdam":46,"Barcelona":60,
"Madrid":26,"Stockholm":40,"Milan":60,"Copenhagen":42,"Brussels":46,"Lyon":46,"Porto":46,"Prague":42,
"Munich":42,"Valencia":60,"Nice":56,"Zurich":46,"Geneva":46,"Hamburg":46,"Dublin":44,"Oslo":40,
"Malaga":52,"Palma de Mallorca":55,"Alicante":55,"Seville":42,"Marseille":48,"Montpellier":50,"Athens":50,
"Rome":56,"Bologna":60,"Valletta":56,"Limassol":58,"Split":56,"Istanbul":62,"Antalya":62,"Tbilisi":48,
"Podgorica":54,"Belgrade":54,"Tirana":54,"Los Angeles":34,"Salzburg":46,"Tokyo":82,"Seoul":74,
"Singapore":95,"San Francisco":26,"Toronto":66,"Vancouver":42,"Edinburgh":42,"Frankfurt":46,"Budapest":50,
"Tallinn":42,"Ljubljana":52,"Las Palmas":46,"Funchal":50,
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
}
CAP=150  # monthly saturation: sun beyond ~5h/day/month earns nothing (summer excess can't be banked)
cities=[]
for row in R:
    d=dict(zip(COLS,row))
    d["eu"]=bool(d["eu"]); d["bench"]=bool(d["bench"])
    d["daylight"]=daylight(d["lat"])
    d["afford"]=round(700000/d["buy"])   # m2 you can buy for 700k EUR
    m=MONTHLY[d["name"]]
    d["effSun"]=sum(min(x,CAP) for x in m)               # capped annual sunshine
    d["trough"]=round((m[10]+m[11]+m[0]+m[1])/4)          # Nov+Dec+Jan+Feb avg hrs/mo
    d["months"]=m                                         # monthly sun hours for the detail-panel climate strip
    d["mug"]=MUG[d["name"]]; d["free"]=FREE[d["name"]]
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
 {"key":"effSun","cat":"climate","label":"Yearly sunshine (summer-capped)","dir":"high","fmt":"n","rate":"Total sun across the year, each month capped at ~150h so an intense summer counts but can't run away with it. 100% = sunniest overall."},
 {"key":"janTemp","cat":"climate","label":"Winter warmth","dir":"target","target":12,"tol":18,"fmt":"c","rate":"How close a city's Jan temperature is to your ideal. 100% = hits your target °C."},
 {"key":"daylight","cat":"climate","label":"Winter daylight (solstice hrs)","dir":"high","fmt":"h","rate":"More daylight hours at midwinter = better. 100% = longest."},
 {"key":"wet","cat":"climate","label":"Dryness in winter","dir":"low","fmt":"d","rate":"Fewer winter rain days = better. 100% = driest winter."},
 {"key":"julyHigh","cat":"climate","label":"Summer comfort","dir":"target","target":26,"tol":13,"fmt":"c","rate":"How close July's high is to your ideal summer temp. 100% = hits your target; too hot AND too cold are penalised."},
 {"key":"heat","cat":"climate","label":"Avoids extreme heat","dir":"low","fmt":"a","rate":"Fewer days over 35°C = better. 100% = fewest."},
 {"key":"mug","cat":"climate","label":"Low summer humidity","dir":"low","fmt":"n","rate":"How muggy/oppressive summers feel (humidity + heat combined). Lower = more comfortable. Steady tropical swelter (Singapore) scores worst; dry heat and cool summers score best."},
 {"key":"pm25","cat":"nature","label":"Clean air (PM2.5)","dir":"low","fmt":"n","rate":"Lower fine-particle pollution = better. 100% = cleanest air."},
 {"key":"green","cat":"nature","label":"Green space (m²/person)","dir":"high","fmt":"n","rate":"More parkland per person = better. 100% = greenest."},
 {"key":"nature","cat":"nature","label":"Outdoors access","dir":"high","fmt":"s","rate":"Proximity to coast/mountains/nature = better. 100% = best access."},
 {"key":"resil","cat":"nature","label":"Climate resilience","dir":"high","fmt":"s","rate":"Lower long-term heat/drought/water-stress risk = better. 100% = most resilient."},
 {"key":"safety","cat":"urban","label":"Safety","dir":"high","fmt":"n","rate":"Higher safety index = better. 100% = safest."},
 {"key":"health","cat":"urban","label":"Healthcare","dir":"high","fmt":"n","rate":"Better healthcare access/quality = better. 100% = best."},
 {"key":"transit","cat":"urban","label":"Public transit","dir":"high","fmt":"n","rate":"Better metro/tram/rail = better. 100% = best."},
 {"key":"clean","cat":"urban","label":"Cleanliness","dir":"high","fmt":"n","rate":"Cleaner streets = better. 100% = cleanest."},
 {"key":"noise","cat":"urban","label":"Quiet","dir":"low","fmt":"n","rate":"Less noise = better. 100% = quietest."},
 {"key":"openness","cat":"urban","label":"Openness / diversity","dir":"high","fmt":"s","rate":"More open, diverse, welcoming = better. 100% = most."},
 {"key":"afford","cat":"cost","label":"Home for €700k (m²)","dir":"afford","fmt":"m","rate":"More square metres your €700k buys = better. 100% = most space."},
 {"key":"col","cat":"cost","label":"Cost of living","dir":"low","fmt":"n","rate":"Lower day-to-day costs = better. 100% = cheapest."},
 {"key":"tax","cat":"cost","label":"Low tax burden","dir":"low","fmt":"n","rate":"Lower local personal tax = better. 100% = lightest tax."},
 {"key":"culture","cat":"culture","label":"Culture & character","dir":"high","fmt":"s","rate":"Cultural richness AND soul/character combined — a lively, authentic scene, not just amenities. Sterile-but-polished places (Singapore) score lower than their museum count suggests; soulful cities (Rome, Lisbon, Tokyo) score high."},
 {"key":"pop","cat":"culture","label":"City size / vibrancy","dir":"vibr","fmt":"p","rate":"Bigger, busier metro = better. 100% = largest."},
 {"key":"hub","cat":"settle","label":"Flight connectivity","dir":"high","fmt":"s","rate":"Bigger airport / more direct routes = better. 100% = best-connected."},
 {"key":"english","cat":"settle","label":"English spoken","dir":"high","fmt":"e","rate":"More widely-spoken English = better. 100% = most (native English on top)."},
 {"key":"visa","cat":"settle","label":"Easy to live there","dir":"high","fmt":"s","rate":"Less visa/residency friction for you = better. 100% = easiest (EU cities)."},
 {"key":"cit","cat":"settle","label":"Fast citizenship path","dir":"low","fmt":"y","rate":"Fewer years to citizenship = better. 100% = fastest."},
]
# provenance: short "where this number comes from" note per factor, shown in the city detail panel
SRC={
 "effSun":"Sum of monthly sun hours; currentresults.com climatology, some cities estimated from nearby stations",
 "janTemp":"January mean temperature, standard climate normals",
 "daylight":"Computed from latitude (winter-solstice day length)",
 "wet":"Winter rain days per month, climate normals",
 "julyHigh":"July average daily high, climate normals",
 "heat":"Days ≥35°C per year, estimated from climate records",
 "mug":"Author estimate: summer humidity + heat oppressiveness, 0–100",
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
 "afford":"Asking prices €/m² from property portals (Idealista etc.), 2025",
 "col":"Cost-of-living index (higher = pricier)",
 "tax":"Effective personal tax burden estimate, 0–100",
 "culture":"Author estimate 0–10: cultural richness and character",
 "hub":"Author estimate 0–10: airport size and direct-route breadth",
 "pop":"Metro-area population, millions",
 "english":"EF English Proficiency Index country score (700 = native)",
 "visa":"Author estimate 0–10 for this profile (US citizen / FI resident)",
 "cit":"Typical naturalisation timeline in years for this profile",
}
for f in FACTORS: f["src"]=SRC[f["key"]]

DEFAULT_TARGETS={"janTemp":12,"julyHigh":26}
GATE={"key":"free","T":90,"p":2}   # freedom gate: full pass at >=90; graduated ding below; steep tank for the unfree
DEFAULT_SEV=80
# FLAT model: each factor has one absolute importance weight (0-100). Score = sum(weight*rating)/sum(weight).
# No category math — categories are only visual colour groups.
DEFAULT_FW={
 "effSun":95,"janTemp":48,"daylight":60,"wet":36,"julyHigh":32,"heat":19,"mug":40,
 "pm25":26,"green":19,"nature":19,"resil":14,
 "safety":43,"health":34,"transit":26,"clean":26,"noise":17,"openness":26,
 "afford":83,"col":44,"tax":22,
 "culture":36,"pop":31,
 "hub":36,"english":39,"visa":17,"cit":9,
}

mapPaths=json.load(open("mappaths.json"))
payload={"cities":cities,"cats":CATS,"factors":FACTORS,
         "defFW":DEFAULT_FW,"defTargets":DEFAULT_TARGETS,
         "gate":GATE,"defSev":DEFAULT_SEV,"mapPaths":mapPaths}

# ---- verification ----
def norm_high(vals,v): mn,mx=min(vals),max(vals); return 0 if mx==mn else (v-mn)/(mx-mn)
def norm_low(vals,v): mn,mx=min(vals),max(vals); return 0 if mx==mn else (mx-v)/(mx-mn)
pool=[c for c in cities if not c["bench"]]   # LA excluded from normalization + ranking
def tgt(v,target,tol): return max(0.0,1-abs(v-target)/tol)
def normf(f,c,targets):
    k=f["key"]
    if f["dir"]=="target": return tgt(c[k],targets[k],f["tol"])
    if f["dir"]=="afford": return norm_high([x["afford"] for x in pool],c["afford"])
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
    print(f"{i:2}. {c['name']:<20} {score_city(c,DEFAULT_FW)*100:5.1f}  winterSun {c['trough']:>3}h/mo  afford {c['afford']}m²")
# category weight readout (default)
Tw=sum(DEFAULT_FW[f['key']] for f in FACTORS)
print("category shares:", {ct['key']:round(100*sum(DEFAULT_FW[f['key']] for f in FACTORS if f['cat']==ct['key'])/Tw) for ct in CATS})
# checks
miss=[(c['name'],k) for c in cities for k in COLS+['daylight','afford'] if k not in c or c[k] is None]
print("\nmissing:",miss or "none")
anchors=["Los Angeles","Helsinki","London","Stockholm","Barcelona"]
print("anchors present:",all(any(c['name']==a for c in cities) for a in anchors))

# ---- emit HTML ----
with open("template.html") as f: tpl=f.read()
html=tpl.replace("/*DATA*/", json.dumps(payload))
with open("index.html","w") as f: f.write(html)
print("\nWrote index.html (%d KB)"%(len(html)//1024))
