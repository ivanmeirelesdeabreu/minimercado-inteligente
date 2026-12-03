"""Coleta candidatos de fotografias reais; revise antes de usar como gabarito."""
import csv, hashlib, io, time, zipfile, re, html
from pathlib import Path
import requests
from PIL import Image
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

ROOT = Path(__file__).resolve().parent / 'fotografias_75_produtos'
ROOT.mkdir(exist_ok=True)
CAT = {
'bebidas': [('Coca-Cola','coca_cola','coca-cola lata'),('Pepsi','pepsi','pepsi lata'),('Fanta','fanta','fanta lata'),('Sprite','sprite','sprite lata'),('Guaraná Antarctica','guarana','guarana antarctica lata')],
'frutas': [('Banana','banana','banana fruit'),('Maçã','maca','apple fruit'),('Laranja','laranja','orange fruit'),('Abacaxi','abacaxi','pineapple fruit'),('Mamão','mamao','papaya fruit')],
'cafes': [('Pilão','pilao','cafe pilao'),('Melitta','melitta','cafe melitta'),('3 Corações','tres_coracoes','cafe 3 coracoes'),('Caboclo','caboclo','cafe caboclo'),('Café do Ponto','cafe_do_ponto','cafe do ponto')],
'laticinios': [('Leite','leite','leite integral'),('Iogurte','iogurte','iogurte'),('Manteiga','manteiga','manteiga'),('Queijo','queijo','queijo'),('Requeijão','requeijao','requeijao')],
'mercearia': [('Arroz','arroz','arroz'),('Feijão','feijao','feijao'),('Açúcar','acucar','acucar'),('Macarrão','macarrao','macarrao'),('Farinha','farinha','farinha de trigo')]
}
s = requests.Session()
s.headers['User-Agent'] = 'MinimercadoInteligente-IESB/1.0 (academic image collection; Python requests)'
s.mount('https://', HTTPAdapter(max_retries=Retry(total=2, backoff_factor=2, status_forcelist=[429,500,502,503,504])))
FIELDS = ['arquivo','produto_esperado','categoria','fonte','pagina_origem','url_imagem','autor','licenca','descricao_fonte','status','sha256']
def get(url, **kw):
    r=s.get(url,timeout=45,**kw); r.raise_for_status(); return r

def clean(x): return html.unescape(re.sub('<[^>]*>','',x or ''))
def commons(term):
    data=get('https://commons.wikimedia.org/w/api.php',params={'action':'query','format':'json','generator':'search','gsrnamespace':6,'gsrsearch':term+' filetype:bitmap','gsrlimit':25,'prop':'imageinfo','iiprop':'url|extmetadata|mime','iiurlwidth':700}).json()
    for p in sorted(data.get('query',{}).get('pages',{}).values(),key=lambda p:p.get('index',999)):
        i=p.get('imageinfo',[{}])[0]; m=i.get('extmetadata',{})
        def v(k): return clean(m.get(k,{}).get('value',''))
        lic=v('LicenseShortName')
        if not lic or not any(x in lic.lower() for x in ('cc by','cc0','public domain')): continue
        if i.get('mime') not in ('image/jpeg','image/png'): continue
        yield (i.get('thumburl') or i.get('url'),i.get('descriptionurl',''),v('Artist'),lic,p.get('title',''),'Wikimedia Commons')

def off(term):
    time.sleep(7)
    d=get('https://world.openfoodfacts.org/cgi/search.pl',params={'search_terms':term,'search_simple':1,'action':'process','json':1,'page_size':50,'fields':'code,product_name,brands,image_front_url,selected_images'}).json()
    for p in d.get('products',[]):
        url=p.get('image_front_url')
        if not url: continue
        code=p.get('code','')
        yield (url,'https://world.openfoodfacts.org/product/'+code,'Colaboradores Open Food Facts (ver página do produto)','CC BY-SA (ver termos da fonte)',str(p.get('product_name',''))+' | '+str(p.get('brands','')),'Open Food Facts')

def main():
    manifest=ROOT/'fontes_imagens.csv'
    rows=[]
    if manifest.exists():
        with manifest.open(encoding='utf-8-sig',newline='') as f: rows=[r for r in csv.DictReader(f) if (ROOT/r['arquivo']).is_file()]
    seen={r['sha256'] for r in rows}; urls={r['url_imagem'] for r in rows}
    def save():
        with manifest.open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=FIELDS); w.writeheader(); w.writerows(rows)
    for cat,items in CAT.items():
        for name,slug,term in items:
            count=sum(r['produto_esperado']==name for r in rows)
            print(f'{name}: {count}/3',flush=True)
            if count>=3: continue
            try:
                for url,page,author,license_,desc,source in (commons(term) if cat=='frutas' else off(term)):
                    if not url or url in urls: continue
                    try:
                        time.sleep(1)
                        raw=get(url).content
                        with Image.open(io.BytesIO(raw)) as im:
                            im=im.convert('RGB'); im.thumbnail((1000,1000)); buf=io.BytesIO(); im.save(buf,format='JPEG',quality=92)
                        b=buf.getvalue(); digest=hashlib.sha256(b).hexdigest()
                        if digest in seen: continue
                        rel=Path('imagens')/cat/f'{slug}_{count+1:02}.jpg'; dst=ROOT/rel; dst.parent.mkdir(parents=True,exist_ok=True); dst.write_bytes(b)
                        rows.append(dict(zip(FIELDS,[rel.as_posix(),name,cat,source,page,url,author,license_,desc,'PENDENTE_REVISAO',digest])))
                        seen.add(digest); urls.add(url); count+=1; save(); print('  OK:',rel,flush=True)
                        if count>=3: break
                    except Exception as e: print('  Imagem ignorada:',e,flush=True)
            except Exception as e: print('  Busca falhou:',e,flush=True)
    save()
    with (ROOT/'gabarito.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['arquivo','produto_esperado','status']); w.writeheader(); w.writerows([{k:r[k] for k in w.fieldnames} for r in rows])
    with (ROOT/'pendencias.csv').open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.writer(f); w.writerow(['produto','obtidas','faltantes']);
        for items in CAT.values():
            for name,_,_ in items:
                n=sum(r['produto_esperado']==name for r in rows); w.writerow([name,n,max(0,3-n)])
    (ROOT/'LEIA-ME.txt').write_text('Fotografias candidatas de fontes abertas. Revise cada imagem e confirme produto, marca e licença antes de usar. Não use imagens incorretas ou repetidas visualmente. O gabarito é provisório. Imagens redimensionadas e convertidas para JPEG. Preserve créditos e condições de licença. Open Food Facts: https://world.openfoodfacts.org/terms-of-use ; Wikimedia: consulte cada página de origem. Não altera SQLite nem app.py.\n',encoding='utf-8')
    z=ROOT.with_suffix('.zip')
    with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as f:
        for p in ROOT.rglob('*'):
            if p.is_file(): f.write(p,p.relative_to(ROOT))
    print(f'\n{len(rows)}/75 imagens candidatas. ZIP: {z}')
if __name__=='__main__': main()
