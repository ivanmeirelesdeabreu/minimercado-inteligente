from pathlib import Path
import sqlite3
from contextlib import closing
ROOT = Path(__file__).resolve().parents[1]
DB = ROOT / 'banco' / 'produtos.db'
BRANDS = ['Coca-Cola', 'Fanta', 'Pepsi', 'Sprite']
PROMPTS = {b: f'a photo of a {b} can' for b in BRANDS}

def init_db(path=DB):
    path = Path(path); path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as c, c:
        c.executescript('''CREATE TABLE IF NOT EXISTS produtos (nome TEXT PRIMARY KEY, prompt TEXT NOT NULL);
        CREATE TABLE IF NOT EXISTS planograma (prateleira TEXT, produto TEXT REFERENCES produtos(nome), PRIMARY KEY(prateleira, produto));
        CREATE TABLE IF NOT EXISTS analises (id INTEGER PRIMARY KEY, data TEXT DEFAULT CURRENT_TIMESTAMP, arquivo TEXT, real TEXT, previsto TEXT, score REAL, margem REAL, prateleira TEXT, status TEXT);''')
        c.executemany('INSERT OR IGNORE INTO produtos VALUES (?,?)', PROMPTS.items())
        c.executemany('INSERT OR IGNORE INTO planograma VALUES (?,?)', [('A', b) for b in BRANDS if b != 'Fanta'])

def status(produto, prateleira='A', path=DB):
    if prateleira == 'isolado': return 'Não aplicável'
    with closing(sqlite3.connect(path)) as c:
        expected = {r[0] for r in c.execute('SELECT produto FROM planograma WHERE prateleira=?',(prateleira,))}
    if not expected: return 'Sem planograma'
    return 'Conforme' if produto in expected else 'Anomalia'

def save(row, path=DB):
    with closing(sqlite3.connect(path)) as c, c:
        c.execute('INSERT INTO analises (arquivo,real,previsto,score,margem,prateleira,status) VALUES (?,?,?,?,?,?,?)', tuple(row[k] for k in ['arquivo','real','previsto','score','margem','prateleira','status']))

def history(path=DB):
    import pandas as pd
    with closing(sqlite3.connect(path)) as c:
        return pd.read_sql_query('SELECT * FROM analises ORDER BY id DESC',c)


def catalog(path=DB):
    with closing(sqlite3.connect(path)) as c:
        return dict(c.execute('SELECT nome,prompt FROM produtos ORDER BY nome'))


def register_product(nome, prompt, prateleira='', path=DB):
    nome, prompt, prateleira = nome.strip(), prompt.strip(), prateleira.strip().upper()
    if not nome or not prompt:
        raise ValueError('Informe nome e descrição visual.')
    with closing(sqlite3.connect(path)) as c, c:
        if c.execute('SELECT 1 FROM produtos WHERE nome = ? COLLATE NOCASE', (nome,)).fetchone():
            raise ValueError('Produto já cadastrado.')
        c.execute('INSERT INTO produtos VALUES (?,?)', (nome,prompt))
        if prateleira:
            c.execute('INSERT INTO planograma VALUES (?,?)', (prateleira,nome))


def shelves(path=DB):
    with closing(sqlite3.connect(path)) as c:
        return [r[0] for r in c.execute('SELECT DISTINCT prateleira FROM planograma ORDER BY prateleira')]


def update_product(nome, prompt, prateleiras, path=DB):
    if not prompt.strip(): raise ValueError('Informe a descrição visual.')
    with closing(sqlite3.connect(path)) as c, c:
        if not c.execute('SELECT 1 FROM produtos WHERE nome=?',(nome,)).fetchone(): raise ValueError('Produto não encontrado.')
        c.execute('UPDATE produtos SET prompt=? WHERE nome=?',(prompt.strip(),nome))
        c.execute('DELETE FROM planograma WHERE produto=?',(nome,))
        c.executemany('INSERT INTO planograma VALUES (?,?)',[(s,nome) for s in sorted({x.strip().upper() for x in prateleiras if x.strip()})])

def product_shelves(nome,path=DB):
    with closing(sqlite3.connect(path)) as c:
        return [r[0] for r in c.execute('SELECT prateleira FROM planograma WHERE produto=? ORDER BY prateleira',(nome,))]
