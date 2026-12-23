"""Generate a schematic map from MLIT N03 2026 Okinawa GeoJSON ZIP.
Usage: python tools/generate-delivery-map.py <downloaded zip>
Source: https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2026.html (CC BY 4.0).
Colors are based on the existing Office page, not an independently verified route boundary.
"""
import sys,json,zipfile,math,html
from pathlib import Path
z=zipfile.ZipFile(sys.argv[1]); data=json.loads(z.read('N03-20260101_47.geojson'))
groups={
'1':('那覇市','浦添市','西原町','南風原町','与那原町','豊見城市'),
'2':('沖縄市','宜野湾市','北谷町','中城村','北中城村'),
'3':('恩納村','読谷村','嘉手納町','金武町','宜野座村'),
'4':('名護市','本部町','今帰仁村','東村','大宜味村','国頭村')}
colors={'1':'#71BCD6','2':'#F2CB4C','3':'#F39A62','4':'#8BC47E','mixed':'url(#mixed)','other':'#E5E7EB'}
town={name:key for key,names in groups.items() for name in names}
town['うるま市']='mixed'
def project(p):return (32+(p[0]-127.56)*645*math.cos(math.radians(26.45)),18+(26.89-p[1])*645)
def dp(p,t=.55):
 if len(p)<=2:return p
 a,b=p[0],p[-1]; dx=b[0]-a[0];dy=b[1]-a[1]; d=dx*dx+dy*dy
 def dist(c):
  if not d:return (c[0]-a[0])**2+(c[1]-a[1])**2
  q=max(0,min(1,((c[0]-a[0])*dx+(c[1]-a[1])*dy)/d));return (c[0]-a[0]-q*dx)**2+(c[1]-a[1]-q*dy)**2
 i=max(range(1,len(p)-1),key=lambda i:dist(p[i]))
 if dist(p[i])>t*t:return dp(p[:i+1],t)[:-1]+dp(p[i:],t)
 return [a,b]
def area(p):return abs(sum(a[0]*b[1]-b[0]*a[1] for a,b in zip(p,p[1:]+p[:1])))/2
def path(r):
 coords=[project(p) for p in r]
 if area(coords)<.14:return ''
 p=dp(coords)
 if len(p)<4:return ''
 return 'M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in p)+'Z'
parts={};features=set()
for f in data['features']:
 name=f['properties']['N03_004'];geom=f['geometry']
 if not geom:continue
 polys=geom['coordinates'] if geom['type']=='MultiPolygon' else [geom['coordinates']]
 for rings in polys:
  outer=rings[0]; minx=min(p[0] for p in outer);maxx=max(p[0] for p in outer); miny=min(p[1] for p in outer);maxy=max(p[1] for p in outer)
  if maxx<127.56 or minx>128.37 or maxy<26.05 or miny>26.89:continue
  # This is Okinawa main island and nearby islands in the map frame only.
  if not path(outer):continue
  paths=''.join(path(r) for r in rings)
  parts.setdefault(name,[]).append(paths);features.add(name)
assert set(town).issubset(features),set(town)-features
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="535" height="575" viewBox="0 0 535 575" role="img" aria-labelledby="title desc">','<title id="title">配食サービスのエリアの目安（4事業所）</title><desc id="desc">市町村単位の色分け。うるま市は黄色とオレンジの縞模様で、石川地区の担当区分があることを表す。詳細は地図下の事業所別一覧で確認。</desc>',
'<defs><pattern id="mixed" width="9" height="9" patternUnits="userSpaceOnUse" patternTransform="rotate(45)"><rect width="9" height="9" fill="#F2CB4C"/><rect width="4.5" height="9" fill="#F39A62"/></pattern><clipPath id="frame"><rect width="535" height="575" rx="14"/></clipPath></defs>',
'<rect width="535" height="575" rx="14" fill="#F0F7FA"/><g clip-path="url(#frame)" stroke="#465C63" stroke-width="1.25" stroke-linejoin="round" fill-rule="evenodd">']
for name,paths in sorted(parts.items()):
 svg.append(f'<path d="{"".join(paths)}" fill="{colors[town.get(name,"other")]}"><title>{html.escape(name or "所属未定地")}</title></path>')
svg.append('</g>')
# Numbered pins and readable opening date callouts; coordinates are the same approximate points as existing site.
office=[(1,'配彩なは','1997年2月開設',26.231983,127.70697,232,466,'#246577'),
(2,'配彩あわせ','2014年1月開設',26.316044,127.83255,323,347,'#765800'),
(3,'配彩ナビィー','2002年11月開設',26.485386,127.858391,9,194,'#8D3C16'),
(4,'配彩やんばる','2000年6月開設',26.599773,127.963478,8,84,'#326B30')]
for num,name,year,lat,lon,lx,ly,c in office:
 x,y=project((lon,lat));w=208;h=60
 # callout anchor at closest box side
 ex=lx+w if lx<x else lx
 svg.append(f'<path d="M{x:.1f} {y:.1f} L{ex} {ly+30}" stroke="{c}" stroke-width="2.5" fill="none"/>')
 svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="16" fill="{c}" stroke="white" stroke-width="3"/><text x="{x:.1f}" y="{y+6:.1f}" fill="white" font-size="19" font-weight="bold" text-anchor="middle">{num}</text>')
 svg.append(f'<rect x="{lx}" y="{ly}" width="{w}" height="{h}" rx="10" fill="white" stroke="{c}" stroke-width="2"/><text x="{lx+10}" y="{ly+25}" font-size="20" font-weight="bold" fill="#172B35">{num} {name}</text><text x="{lx+11}" y="{ly+47}" font-size="17" fill="#172B35">{year}</text>')
svg.append('<g fill="#465C63"><path d="M500 49 l-10 22 h20 Z"/><text x="500" y="39" font-size="18" text-anchor="middle">北</text></g>')
svg.append('</svg>')
out=Path('public/images/official/delivery-areas-2026.svg');out.write_text(''.join(svg))
print('Map:',out,'bytes',out.stat().st_size,'municipalities',len(features),'covered',len(town))

# A purpose-drawn phone layout with larger text relative to its viewport, not merely a scaled desktop.
mobile=['<svg xmlns="http://www.w3.org/2000/svg" width="375" height="420" viewBox="0 0 375 420" role="img" aria-labelledby="title desc">',svg[1],svg[2].replace('id="frame"','id="desktop-frame"'),'<rect width="375" height="420" rx="12" fill="#F0F7FA"/>','<g transform="scale(.70)" stroke="#465C63" stroke-width="1.6" stroke-linejoin="round" fill-rule="evenodd">']
for name,paths in sorted(parts.items()):
 mobile.append(f'<path d="{"".join(paths)}" fill="{colors[town.get(name,"other")]}"><title>{html.escape(name or "所属未定地")}</title></path>')
mobile.append('</g>')
places={1:(160,325),2:(216,235),3:(5,123),4:(5,45)}
for num,name,year,lat,lon,_,__,c in office:
 x,y=project((lon,lat));x*=.70;y*=.70
 lx,ly=places[num];w=154;h=48
 ex=lx+w if lx<x else lx
 # Lines join closest side and do not cross the label text.
 ey=ly+24
 if lx<x<lx+w:ex=x;ey=ly+h if y>ly else ly
 mobile.append(f'<path d="M{x:.1f} {y:.1f} L{ex} {ey}" stroke="{c}" stroke-width="2.5" fill="none"/>')
 mobile.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="13" fill="{c}" stroke="white" stroke-width="2.5"/><text x="{x:.1f}" y="{y+5:.1f}" fill="white" font-size="15" font-weight="bold" text-anchor="middle">{num}</text>')
 mobile.append(f'<rect x="{lx}" y="{ly}" width="{w}" height="{h}" rx="8" fill="white" stroke="{c}" stroke-width="2"/><text x="{lx+8}" y="{ly+20}" font-size="17" font-weight="bold" fill="#172B35">{num} {name}</text><text x="{lx+8}" y="{ly+40}" font-size="14" fill="#172B35">{year}</text>')
mobile.append('<g fill="#465C63"><path d="M350 34 l-8 18 h16 Z"/><text x="350" y="25" font-size="14" text-anchor="middle">北</text></g></svg>')
out2=Path('public/images/official/delivery-areas-2026-mobile.svg');out2.write_text(''.join(mobile))
print('Mobile:',out2,'bytes',out2.stat().st_size)
