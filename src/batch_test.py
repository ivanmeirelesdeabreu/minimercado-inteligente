from pathlib import Path
from time import perf_counter
import pandas as pd
from PIL import Image


def read_dataset(root):
    df = pd.read_csv(root/'gabarito.csv', encoding='utf-8-sig', dtype=str, keep_default_na=False)
    required = {'arquivo','produto_esperado'}
    if not required <= set(df): raise ValueError('Colunas obrigatórias ausentes.')
    if df.empty or df.arquivo.duplicated().any() or (df[list(required)]=='').any().any():
        raise ValueError('Gabarito vazio, duplicado ou incompleto.')
    df['categoria'] = df.arquivo.map(lambda p: Path(p.replace('\\','/')).parent.name)
    return df


def evaluate(root, manifest, prompts, classify, progress=lambda n,t: None):
    rows=[]
    for i, row in enumerate(manifest.itertuples(index=False),1):
        out=dict(arquivo=row.arquivo, real=row.produto_esperado, categoria=row.categoria, previsto=None, score=None, margem=None, tempo_ms=None, acerto=None, erro='')
        try:
            path=(root/row.arquivo.replace('\\','/')).resolve()
            if not path.is_relative_to(root.resolve()): raise ValueError('Caminho fora do conjunto de teste')
            with Image.open(path) as img: image=img.convert('RGB')
            start=perf_counter()
            pred, score, margin, _ = classify(image, prompts)
            out.update(previsto=pred, score=score, margem=margin, tempo_ms=(perf_counter()-start)*1000, acerto=pred==row.produto_esperado)
        except Exception as exc:
            out['erro']=str(exc)
        rows.append(out); progress(i,len(manifest))
    return pd.DataFrame(rows)


def summarize(result, prompts):
    valid=result[result.erro==''].copy()
    valid['acerto']=valid.acerto.astype(bool)
    groups={}
    for key in ['categoria','real']:
        groups[key]=valid.groupby(key).acerto.agg(total='size',acertos='sum',acuracia='mean')
    matrix=pd.crosstab(valid.real,valid.previsto).reindex(index=list(prompts),columns=list(prompts),fill_value=0)
    return valid,groups,matrix
