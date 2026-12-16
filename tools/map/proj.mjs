import {geoAlbersUsa} from 'd3-geo';
const P=geoAlbersUsa().scale(1300).translate([487.5,305]);
// my implementation
const R=Math.PI/180,y0=29.5*R,y1=45.5*R,n=(Math.sin(y0)+Math.sin(y1))/2,c=1+Math.sin(y0)*(2*n-Math.sin(y0)),r0=Math.sqrt(c)/n;
const raw=(l,p)=>{const r=Math.sqrt(c-2*n*Math.sin(p))/n;return [r*Math.sin(l*n),r0-r*Math.cos(l*n)]};
const k=1300,cen=raw(-0.6*R,38.7*R);
const mine=(lon,lat)=>{let l=(lon+96)*R;const q=raw(l,lat*R);return [487.5+(q[0]-cen[0])*k,305-(q[1]-cen[1])*k]};
for(const [lo,la] of [[-77.2253,39.8115],[-90.851,32.3446],[-79.8747,32.7523],[-122.4,37.8],[-70,44]])console.log(P([lo,la]).map(v=>v.toFixed(2)),mine(lo,la).map(v=>v.toFixed(2)));
console.log(JSON.stringify({n,c,r0,cx:cen[0],cy:cen[1]}));
