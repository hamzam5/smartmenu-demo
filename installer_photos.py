import urllib.request, urllib.parse, json, base64, re, pathlib, html
root=pathlib.Path(__file__).resolve().parent
src=root/'SmartMenu_Pro_Photos.html'
if not src.exists(): raise SystemExit('Place SmartMenu_Pro_Photos.html dans le même dossier que ce script.')
s=src.read_text(encoding='utf-8')
queries=['Moroccan tomato cucumber salad','Moroccan briouat cheese','chicken tagine preserved lemon','Moroccan couscous','fruit salad','chocolate cake slice','Moroccan mint tea','espresso cup']
old=re.findall(r"\[\d,\d+,'[^']*','([^']+)'",s)
credits=[]
def get(url):
 return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'SmartMenuDemo/1.0 (personal educational demo; Wikimedia image retrieval)'}),timeout=30).read()
for i,(q,o) in enumerate(zip(queries,old)):
 try:
  params={'action':'query','generator':'search','gsrsearch':q+' filetype:bitmap','gsrnamespace':6,'gsrlimit':8,'prop':'imageinfo','iiprop':'url|extmetadata|mime','iiurlwidth':640,'format':'json'}
  pages=json.loads(get('https://commons.wikimedia.org/w/api.php?'+urllib.parse.urlencode(params)))['query']['pages']
  for p in sorted(pages.values(),key=lambda x:x.get('index',99)):
   try:
    info=p['imageinfo'][0]; m=info['extmetadata']; license=m.get('LicenseShortName',{}).get('value','');
    if not (license.startswith(('CC BY','CC0')) or license=='Public domain'): continue
    url=info.get('thumburl',info['url']); data=get(url)
    mime='image/jpeg' if data.startswith(b'\xff\xd8') else 'image/png' if data.startswith(b'\x89PNG') else None
    if not mime: continue
    s=s.replace(o,'data:'+mime+';base64,'+base64.b64encode(data).decode(),1)
    artist=html.unescape(re.sub('<[^>]+>','',m.get('Artist',{}).get('value','Auteur non indiqué')))
    credits.append(f'{q}: {artist} — {license} — {info["descriptionurl"]} — {m.get("LicenseUrl",{}).get("value","")}')
    print('OK:',q); break
   except Exception: continue
  else: print('Aucune photo récupérée:',q)
 except Exception as e: print('Erreur:',q,e)
s=s.replace("d[3].startsWith('https://')","(d[3].startsWith('https://')||d[3].startsWith('data:'))")
s=s.replace('</footer>','<details><summary>Crédits photographiques</summary><p>'+ '<br>'.join(html.escape(c) for c in credits)+'</p></details></footer>')
(root/'pro.html').write_text(s,encoding='utf-8')
print(f'{len(credits)}/8 photos intégrées. Ouvre pro.html et vérifie les photos avant publication.')
