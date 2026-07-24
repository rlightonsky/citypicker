// Generate projected SVG path strings for a Europe base map, matching template's projection.
const topo = require('world-atlas/countries-50m.json');
const {feature} = require('topojson-client');
const fc = feature(topo, topo.objects.countries);

// projection identical to template project(lon,lat)
const px = lon => (lon + 11) / 59 * 820 + 20;
const py = lat => (62 - lat) / 28 * 620 + 20;

// window (with padding for context); keep features intersecting it
const inWin = (lon,lat) => lon>-28 && lon<58 && lat>28 && lat<72;

function ringPath(ring){
  let d='', started=false;
  for(const [lon,lat] of ring){
    const x=Math.round(px(lon)), y=Math.round(py(lat));
    d += (started?'L':'M') + x + ' ' + y; started=true;
  }
  return d + 'Z';
}
const paths=[];
for(const f of fc.features){
  const g=f.geometry; if(!g) continue;
  const polys = g.type==='Polygon' ? [g.coordinates] : g.type==='MultiPolygon' ? g.coordinates : [];
  let d='';
  for(const poly of polys){
    // include polygon only if any vertex is near window
    const outer=poly[0];
    if(!outer.some(([lo,la])=>inWin(lo,la))) continue;
    for(const ring of poly) d += ringPath(ring);
  }
  if(d) paths.push(d);
}
require('fs').writeFileSync('mappaths.json', JSON.stringify(paths));
console.log('countries drawn:', paths.length, ' bytes:', JSON.stringify(paths).length);
