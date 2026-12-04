
from src.core import init_db, catalog, register_product
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent

# Carregar o catálogo de produtos
with (ROOT / 'catalogo25.csv').open(
    encoding='utf-8-sig', newline=''
) as f:
    rows = list(csv.DictReader(f, delimiter=';'))

# Inicializar o banco de dados
init_db()

# Preservar os produtos já cadastrados
existing = {n.casefold() for n in catalog()}

for row in rows:
    if row['nome'].casefold() not in existing:
        register_product(
            row['nome'],
            row['prompt'],
            row['prateleira']
        )
        existing.add(row['nome'].casefold())
        print('Cadastrado:', row['nome'])

produtos = set(catalog())

print('\n' + '=' * 50)
print('MINIMERCADO INTELIGENTE - VERSAO 2.5')
print('=' * 50)
print('Produtos no CSV:', len(rows))
print('Produtos no banco:', len(produtos))

# Carregar o gabarito experimental
dataset = ROOT / 'fotografias_75_produtos'
gabarito = dataset / 'gabarito.csv'

if gabarito.exists():

    with gabarito.open(
        encoding='utf-8-sig', newline=''
    ) as f:
        fotos = list(csv.DictReader(f))

    avaliados = {
        row['produto_esperado'].strip()
        for row in fotos
    }

    disponiveis = sum(
        (dataset / row['arquivo']).is_file()
        for row in fotos
    )

    sem_fotos = produtos - avaliados

    print('Produtos no gabarito:', len(avaliados))
    print('Fotografias no gabarito:', len(fotos))
    print('Fotografias disponiveis:', disponiveis)
    print('Produtos sem fotos no gabarito:', len(sem_fotos))

    for nome in sorted(sem_fotos):
        print(' -', nome)

else:
    print('Gabarito experimental nao localizado.')
    print('Consulte as instrucoes do README.md.')

print('=' * 50)
