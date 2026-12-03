from src.core import init_db, catalog, register_product
import csv
from pathlib import Path
ROOT=Path(__file__).resolve().parent
with (ROOT/'catalogo25.csv').open(encoding='utf-8-sig',newline='') as f:
    rows=list(csv.DictReader(f,delimiter=';'))
init_db()
existing={n.casefold() for n in catalog()}
for row in rows:
    if row['nome'].casefold() not in existing:
        register_product(row['nome'],row['prompt'],row['prateleira'])
        existing.add(row['nome'].casefold())
        print('Cadastrado:',row['nome'])
print('Total no banco:',len(catalog()))
print('Imagens disponíveis:',len(list((ROOT/'imagens'/'testes_25').glob('*.jpg'))))
