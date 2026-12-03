# Minimercado inteligente
Projeto Integrador IV — IESB — 2026/2. Protótipo de classificação CLIP zero-shot e validação por planograma, com Streamlit e SQLite.

## Windows / VS Code
Abra o terminal PowerShell na raiz do projeto. Python 3.11 recomendado.

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

O primeiro reconhecimento baixa os pesos CLIP do Hugging Face; exige internet e espaço em disco. O banco é criado automaticamente. Para o notebook, selecione o interpretador da venv no VS Code e execute as células em ordem.

## Escopo e metodologia
Quatro marcas candidatas, classificação de um produto por imagem, sem treinamento. A prateleira A espera Coca-Cola, Pepsi e Sprite; Fanta é anomalia contextual. O planograma não altera a classificação. Score softmax é relativo às classes, não probabilidade calibrada. Câmera é captura pontual, não detecção de retirada em vídeo. Não há detecção automática de múltiplos produtos.

## Proveniência
- docs: PDF e PPTX recuperados sem alterações.
- imagens: dez imagens extraídas das figuras do PDF (nove classificáveis e uma cena), regravadas em JPEG. Não são os arquivos originais nem as 40 imagens da P2.
- resultados: P1 individual e P2 agregado transcritos do PDF. Não representam execução deste código.
- notebook e aplicação: reconstruções novas, não fontes originais recuperados.
- A expansão para 25 produtos depende de cadastro, prompts e imagens rotuladas adicionais; não está implementada.
- Não foi recuperado o enunciado original, o LaTeX, o notebook original ou o CSV individual P2.

## Testes
`python -m unittest discover -s tests` na raiz. A inferência CLIP e a interface precisam ser validadas no ambiente local após instalar dependências.

## Próximos passos
Recuperar as 40 imagens e CSV originais; executar notebook e dashboard; avaliar imagens reais independentes; revisar artigo e apresentação com resultados efetivamente obtidos. Confirmar autorização de publicação das imagens e documentos antes de tornar o GitHub público.
