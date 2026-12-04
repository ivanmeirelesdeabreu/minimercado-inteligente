# Minimercado Inteligente — v2.5

**Projeto Integrador IV | Ciência de Dados e Inteligência Artificial | Centro Universitário IESB | 2026/2**

Autor: Ivan Meireles de Abreu  
Professora: Simone de Araújo Góes Assis

## Objetivo

Investigar o reconhecimento de produtos em prateleiras por meio do CLIP zero-shot, sem treinamento adicional, associado à validação contextual por planograma. O protótipo classifica um produto por imagem e verifica se a classe prevista é permitida na prateleira selecionada.

## Arquitetura

```mermaid
flowchart LR
    A[Imagem] --> B[CLIP]
    C[Catálogo e prompts] --> B
    B --> D[Classe prevista e score]
    D --> E[Validação pelo planograma]
    F[(SQLite)] --> E
    E --> G[Streamlit e indicadores]
```

Modelo: `openai/clip-vit-base-patch32`. Tecnologias: Python, PyTorch, Transformers, Pillow, pandas, Matplotlib, SQLite, Streamlit e Jupyter.

## Resultados experimentais

| Indicador | v2.4 — prompt único | v2.5 — múltiplos prompts |
|---|---:|---:|
| Classes candidatas | 26 | 26 |
| Descrições textuais | 26 | 78 |
| Fotografias | 72 | 72 |
| Acertos | 47 | 47 |
| Erros | 25 | 25 |
| Falhas técnicas | 0 | 0 |
| Acurácia | 65,28% | 65,28% |
| Tempo médio original | 342,01 ms | 1.052,16 ms |
| Tempo médio na reprodução | 350,28 ms | 1.045,21 ms |

Os resultados agregados foram reproduzidos mediante 144 novas classificações no notebook. A comparação usa as mesmas 72 fotografias de 24 produtos; Guaraná Antarctica e Chinelo Havaianas são classes candidatas sem fotografias experimentais próprias. A estratégia de múltiplos prompts não aumentou a acurácia global e elevou a latência. Os experimentos históricos P1 (9/9) e P2 (40/40) correspondem a outro conjunto de imagens e não são diretamente comparáveis ao conjunto ampliado.

## Instalação — Windows (CMD)

Recomenda-se Python 3.12 (ambiente validado: 3.12.10), Git e acesso à internet para o download inicial do modelo.

```cmd
git clone https://github.com/ivanmeirelesdeabreu/minimercado-inteligente.git
cd minimercado-inteligente
py -3.12 -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
python catalogo25.py
python -m streamlit run app.py
```

A aplicação abre normalmente em http://localhost:8501. O banco SQLite é criado localmente em `banco/produtos.db`. O cadastro não sobrescreve produtos existentes; a inicialização inclui prompts padrão das quatro marcas históricas. A equivalência dos prompts operacionais com o CSV em uma instalação limpa deve ser conferida. Para reproduzir os experimentos, o notebook utiliza os prompts arquivados de cada versão.

O primeiro carregamento do CLIP baixa os pesos do Hugging Face. O cache e o ambiente virtual não integram o repositório. Depois de baixar o modelo, é possível tentar execução offline com `set HF_HUB_OFFLINE=1` no CMD.

## Fotografias e dados

O conjunto experimental contém 72 fotografias de 24 produtos, provenientes de Open Food Facts e Wikimedia Commons, aprovadas visualmente pelo autor. Os metadados registram origem, autoria, licença informada e SHA-256. A aprovação visual não equivale à autorização de redistribuição.

Para executar integralmente o notebook, inclusive com `EXECUTAR_CLIP = False`, é necessário obter a cópia exata do conjunto experimental utilizado no artigo, por meio do autor, respeitando as condições de acesso e licenças. Extraia o conteúdo do ZIP experimental para `fotografias_75_produtos/`, de modo que `gabarito.csv` e `imagens/` estejam diretamente dentro dessa pasta. Não confunda as imagens históricas com o conjunto experimental.

O script `baixar_fotos.py` permite coletar fotografias candidatas, mas uma nova coleta não garante as mesmas imagens, hashes ou resultados. Não execute esse coletor sobre o conjunto original preservado. Consulte os metadados e as páginas de origem antes de redistribuir qualquer imagem.

Fontes: [Open Food Facts — termos de uso](https://world.openfoodfacts.org/terms-of-use) e [Wikimedia Commons](https://commons.wikimedia.org/). As licenças individuais ainda precisam de conferência antes da publicação dos arquivos de imagem.

## Notebook científico

```cmd
python -m jupyter notebook
```

Abra `notebooks/reproducao_clip.ipynb` e selecione o kernel do ambiente virtual. Também é possível utilizar o VS Code com suporte a Jupyter.

- `EXECUTAR_CLIP = False`: verifica os dados e recalcula indicadores e matrizes dos resultados arquivados.
- `EXECUTAR_CLIP = True`: realiza novamente as 144 classificações e apresenta os novos resultados sem sobrescrever os CSVs originais.

Execute as células em ordem (Run All). Os tempos podem variar conforme o equipamento e a carga do sistema. A execução inclui análise exploratória, integridade das imagens, resultados históricos, comparação pareada, matrizes de confusão e demonstração do planograma em banco temporário.

## Dashboard

A interface Streamlit permite reconhecimento por imagem, seleção do método CLIP, consulta de indicadores, experimentos históricos, cadastro de produtos, teste em lote e gerenciamento das fotografias de teste. A prateleira A permite Coca-Cola, Pepsi e Sprite; Fanta é uma anomalia contextual. O planograma não corrige a previsão visual.

## Testes automatizados

```cmd
python -m pip install -r requirements-dev.txt
python -m pytest -v
```

Os dois testes funcionais de cadastro e planograma foram aprovados no ambiente local. Eles não substituem a avaliação experimental do CLIP.

## Organização do projeto

```text
app.py                         # Interface Streamlit
catalogo25.csv                 # Catálogo de 26 produtos
catalogo25.py                  # Cadastro e indicadores do conjunto experimental
baixar_fotos.py                # Coleta de imagens candidatas
src/                           # CLIP, SQLite, teste em lote e edição de dados
notebooks/reproducao_clip.ipynb # Notebook científico
resultados/baseline_v24/        # Resultados originais de prompt único
resultados/experimento_v25/     # Resultados originais de múltiplos prompts
resultados/p1_historico.csv     # Registros históricos P1
resultados/p2_resumo_historico.csv
fotografias_75_produtos/        # Metadados e conjunto experimental local
tests/                         # Testes funcionais
```

## Limitações e integridade científica

O estudo é exploratório, com poucas fotografias por produto e sem validação independente em novas imagens. Os prompts foram ajustados após observação de erros; portanto, a comparação não constitui teste independente de generalização. O score softmax é relativo às classes candidatas, não uma probabilidade calibrada. O protótipo não detecta automaticamente múltiplos produtos, quantidades, posições geométricas ou retiradas contínuas em vídeo. A reprodução da acurácia agregada não implica identidade de todas as previsões individuais.

O artigo e a apresentação integram a entrega acadêmica. O uso de IA como apoio à elaboração e implementação é declarado no artigo; a responsabilidade pela verificação dos resultados é do autor.

## Referência principal

Radford et al. (2021). *Learning Transferable Visual Models From Natural Language Supervision*. ICML, PMLR 139, 8748–8763. https://proceedings.mlr.press/v139/radford21a.html
