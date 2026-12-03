import csv, hashlib, io, zipfile
from PIL import Image
from pathlib import Path

def add_guarana(root, data, origin):
    if not origin.strip(): raise ValueError('Informe a origem e os créditos da fotografia.')
    with Image.open(io.BytesIO(data)) as im:
        buf=io.BytesIO(); im.convert('RGB').save(buf,format='JPEG',quality=95)
    data=buf.getvalue(); digest=hashlib.sha256(data).hexdigest()
    def read(name):
        with (root/name).open(encoding='utf-8-sig',newline='') as f:
            r=csv.DictReader(f); return r.fieldnames,list(r)
    def write(name, fields, rows):
        p=root/name; tmp=p.with_suffix('.tmp')
        with tmp.open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
        tmp.replace(p)
    gf,g=read('gabarito.csv'); sf,s=read('fontes_imagens.csv'); pf,p=read('pendencias.csv')
    name='Guaraná Antarctica'; count=sum(r['produto_esperado']==name for r in g)
    if count>=3: raise ValueError('Já existem três imagens de Guaraná.')
    if any(r.get('sha256')==digest for r in s): raise ValueError('Imagem duplicada.')
    rel=next(f'imagens/bebidas/guarana_{i:02}.jpg' for i in range(1,100) if not (root/f'imagens/bebidas/guarana_{i:02}.jpg').exists())
    dst=root/rel; dst.parent.mkdir(parents=True,exist_ok=True); dst.write_bytes(data)
    row=dict(arquivo=rel,produto_esperado=name,categoria='bebidas',fonte='Inclusão manual',pagina_origem=origin,autor='Ver origem informada',licenca='Ver origem informada',status='APROVADA',sha256=digest)
    g.append({k:row.get(k,'') for k in gf}); s.append({k:row.get(k,'') for k in sf})
    for r in p:
        if r['produto']==name: r.update(obtidas=count+1,faltantes=2-count)
    write('gabarito.csv',gf,g); write('fontes_imagens.csv',sf,s); write('pendencias.csv',pf,p)
    with zipfile.ZipFile(root.with_suffix('.zip'),'w',zipfile.ZIP_DEFLATED) as z:
        for f in root.rglob('*'):
            if f.is_file(): z.write(f,f.relative_to(root))
