"""Download licensed Wikimedia Commons thumbnails. Run only during setup."""
import csv,json,hashlib,urllib.parse,urllib.request,time,re,html
from pathlib import Path
from PIL import Image
from io import BytesIO
from generate import ROOT,FIELDS
API='https://commons.wikimedia.org/w/api.php'
QUERIES=['red clothing fabric','patterned textile clothing','colourful household objects','colourful fruit still life','grey household objects','dark room interior objects','sunlit objects shadows','reflective metal objects','cluttered desk objects','blue clothing fabric','colourful market objects','blurry street objects']
def fetch(url):
    req=urllib.request.Request(url,headers={'User-Agent':'PrismSenseEvaluation/1.0 (dataset research; Wikimedia Commons)'})
    with urllib.request.urlopen(req,timeout=15) as r: return r.read()
def clean(s): return html.unescape(re.sub('<[^>]+>','',s or '')).strip()
def main():
    out=ROOT/'test_data/public'; out.mkdir(parents=True,exist_ok=True)
    rows=[]; hashes=set()
    manifest=ROOT/'test_data/public.csv'
    for qi,q in enumerate(QUERIES):
        params=dict(action='query',format='json',generator='search',gsrsearch=q+' filetype:bitmap',gsrnamespace=6,gsrlimit=20,prop='imageinfo',iiprop='url|extmetadata',iiurlwidth=640)
        try: pages=json.loads(fetch(API+'?'+urllib.parse.urlencode(params)))['query']['pages'].values()
        except Exception as e:
            print('Search unavailable:',q,e); continue
        count=0
        for page in sorted(pages,key=lambda p:p.get('index',999)):
            if count>=8: break
            try:
                info=page['imageinfo'][0]; meta=info.get('extmetadata',{})
                lic=clean(meta.get('LicenseShortName',{}).get('value',''))
                if lic.lower() not in {'cc0','public domain','cc by 2.0','cc by 3.0','cc by 4.0','cc by-sa 2.0','cc by-sa 3.0','cc by-sa 4.0'}: continue
                data=fetch(info.get('thumburl',info['url']))
                digest=hashlib.sha256(data).hexdigest()
                if digest in hashes: continue
                im=Image.open(BytesIO(data)); im.verify()
                im=Image.open(BytesIO(data)).convert('RGB')
                fn=f'{qi:02d}_{count:02d}_{digest[:8]}.jpg'; im.save(out/fn,quality=92)
                hashes.add(digest)
                rows.append(dict(filename='public/'+fn,source_url=info.get('descriptionurl',''),creator=clean(meta.get('Artist',{}).get('value','')),license=lic,category=q,dominant='',secondary='',expected_response='',lighting='unverified',difficulty='unverified',verification='human review required',split='heldout' if count%4==0 else 'development',kind='public'))
                count+=1
                time.sleep(.15)
            except Exception as e: print('Skipped:',str(e)[:100])
        print(q,count)
        with manifest.open('w',newline='',encoding='utf-8') as f:
            w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    if not rows: print('No public images downloaded. Retry when network is available.')
if __name__=='__main__': main()

