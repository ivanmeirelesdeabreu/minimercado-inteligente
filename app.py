import streamlit as st
import pandas as pd
from PIL import Image
from src.core import ROOT, BRANDS, init_db, status, save, history, catalog, register_product, shelves
from src.clip_model import classify, classify_ensemble, ensemble_prompts
st.set_page_config(page_title='Minimercado Inteligente', page_icon='🛒', layout='wide', menu_items={'Get Help': None, 'Report a bug': None, 'About': 'Minimercado Inteligente — Projeto Integrador IV | IESB'})
st.markdown("""<style>
#MainMenu, [data-testid="stMainMenu"], [data-testid="stToolbar"], footer {display:none !important;}
.block-container {padding-top:2rem; max-width:1400px;}
[data-testid="stMetric"] {border:1px solid rgba(128,128,128,.25); border-radius:12px; padding:12px;}
</style>""", unsafe_allow_html=True)
init_db()
pages = ['Reconhecimento', 'Painel de indicadores', 'Experimento anterior', 'Cadastro de produtos', 'Teste em lote', 'Fotografias de teste']
if 'pagina' not in st.session_state:
    st.session_state.pagina = pages[0]
header, menu = st.columns([5, 1])
with header:
    st.title('🛒 Minimercado Inteligente')
    st.caption('Projeto Integrador IV • IESB • versão 2.5')
with menu:
    if hasattr(st, 'popover'):
        with st.popover('☰ Menu', use_container_width=True):
            st.radio('Navegação', pages, key='pagina')
            if st.button('Atualizar aplicação'):
                st.rerun()
            st.caption('Sobre o projeto: CLIP zero-shot, SQLite e planograma. Professora Simone de Araújo Góes Assis.')
    else:
        st.selectbox('Menu', pages, key='pagina')
        if st.button('Atualizar aplicação'):
            st.rerun()
products = catalog()
mode = st.radio('Método CLIP', ['Prompt único (referência)', 'Múltiplos prompts (2.5)'], horizontal=True, index=1)
used_prompts = ensemble_prompts(products) if mode.startswith('Múltiplos') else products
classifier = classify_ensemble if mode.startswith('Múltiplos') else classify
st.caption(f'Catálogo: {len(products)} produtos | Banco SQLite acessível | CLIP carregado sob demanda')
st.divider()
st.subheader(st.session_state.pagina)
if st.session_state.pagina == pages[0]:
    source=st.radio('Origem',['Imagem recuperada','Enviar arquivo','Câmera'])
    if source=='Imagem recuperada':
        paths=sorted(p for p in (ROOT/'fotografias_75_produtos'/'imagens').rglob('*') if p.suffix.lower() in {'.jpg','.jpeg','.png'})
        paths=[p for p in paths if 'prateleira_original' not in p.name]
        selected=st.selectbox('Imagem',paths,format_func=lambda p:str(p.relative_to(ROOT / "fotografias_75_produtos")))
    elif source=='Enviar arquivo': selected=st.file_uploader('Imagem de um produto',type=['jpg','jpeg','png'])
    else: selected=st.camera_input('Capturar um produto')
    shelf=st.selectbox('Contexto',shelves()+['isolado'])
    real=st.selectbox('Rótulo real (opcional)',['Não informado']+list(products))
    if selected is not None:
        image=Image.open(selected).convert('RGB'); st.image(image,width=240)
        if st.button('Classificar e registrar'):
            try:
                with st.spinner('Executando CLIP...'):
                    pred,score,margin,scores=classifier(image, used_prompts)
                row=dict(arquivo=selected.name,real=None if real=='Não informado' else real,previsto=pred,score=score,margem=margin,prateleira=shelf,status=status(pred,shelf))
                save(row); (st.warning if row['status']=='Anomalia' else st.success)(f'{pred} | pontuação relativa {score:.2%} | {row["status"]}')
                st.write(f'Margem: {margin:.2%}'); st.bar_chart(pd.Series(scores))
            except Exception as e: st.error(f'Falha na classificação: {e}')
if st.session_state.pagina == pages[1]:
    df=history(); filter_status=st.multiselect('Status',sorted(df.status.unique()),default=sorted(df.status.unique()))
    df=df[df.status.isin(filter_status)]
    labeled=df[df.real.notna()]; x,y,z=st.columns(3)
    x.metric('Análises',len(df)); y.metric('Anomalias',int((df.status=='Anomalia').sum())); z.metric('Acurácia rotulada',f'{(labeled.real==labeled.previsto).mean():.1%}' if len(labeled) else 'N/D')
    if len(df): st.bar_chart(df.previsto.value_counts())
    if len(labeled): st.dataframe(pd.crosstab(labeled.real,labeled.previsto).reindex(index=sorted(set(products)|set(labeled.real)),columns=sorted(set(products)|set(labeled.previsto)),fill_value=0))
    st.dataframe(df); st.download_button('Exportar CSV',df.to_csv(index=False).encode('utf-8-sig'),'analises.csv','text/csv')
if st.session_state.pagina == pages[2]:
    st.info('Resultados históricos transcritos do relatório; não são novas inferências.')
    for filename in ['p2_resumo_historico.csv', 'p1_historico.csv']:
        path = ROOT/'resultados'/filename
        if path.exists(): st.dataframe(pd.read_csv(path))
        else: st.warning(f'Arquivo histórico não encontrado: {filename}')

if st.session_state.pagina == pages[3]:
    st.subheader('Cadastrar produto')
    st.caption('O cadastro não exige download do CLIP. A descrição textual será usada na próxima classificação.')
    with st.form('cadastro', clear_on_submit=True):
        nome = st.text_input('Nome do produto', placeholder='Chinelo Havaianas')
        prompt = st.text_input('Descrição visual para o CLIP (preferencialmente em inglês)', placeholder='a photo of Havaianas rubber flip-flops')
        shelf_new = st.text_input('Prateleira esperada (opcional)', placeholder='B')
        submitted = st.form_submit_button('Cadastrar produto')
    if submitted:
        try:
            register_product(nome, prompt, shelf_new)
            st.session_state['cadastro_ok'] = nome
            st.rerun()
        except ValueError as e:
            st.error(str(e))
    if 'cadastro_ok' in st.session_state:
        st.success('Produto cadastrado: ' + st.session_state.pop('cadastro_ok'))
    st.metric('Produtos cadastrados', len(products))
    st.dataframe(pd.DataFrame(list(products.items()), columns=['Produto','Descrição CLIP']), hide_index=True)
    st.warning('O CLIP compara apenas as classes cadastradas. Pontuação relativa não comprova identidade ou marca; valide com imagens reais.')

    from src.core import update_product, product_shelves
    st.subheader('Editar produto')
    chosen = st.selectbox('Produto a editar', list(products))
    with st.form('editar_'+chosen):
        new_prompt = st.text_area('Descrição visual', products[chosen])
        new_shelves = st.text_input('Prateleiras (separadas por vírgula)', ', '.join(product_shelves(chosen)))
        if st.form_submit_button('Salvar alterações'):
            try:
                update_product(chosen,new_prompt,new_shelves.split(','))
                st.session_state['cadastro_ok']=chosen
                st.rerun()
            except ValueError as exc: st.error(str(exc))

if st.session_state.pagina == pages[4]:
    from src.batch_test import read_dataset, evaluate, summarize
    st.subheader('Teste em lote — experimento ampliado')
    st.caption('Avaliação isolada, sem planograma. Resultados separados do histórico operacional.')
    dataset = ROOT / 'fotografias_75_produtos'
    try:
        manifest = read_dataset(dataset)
    except Exception as exc:
        st.error(f'Não foi possível ler o gabarito: {exc}')
        manifest = None
    if manifest is not None:
        x,y,z = st.columns(3)
        x.metric('Imagens no gabarito', len(manifest))
        y.metric('Produtos com imagens', manifest.produto_esperado.nunique())
        z.metric('Classes no catálogo', len(products))
        missing = sorted(set(manifest.produto_esperado)-set(products))
        if missing:
            st.error('Cadastre primeiro: '+', '.join(missing))
        st.write('Classes sem imagens de teste:', ', '.join(sorted(set(products)-set(manifest.produto_esperado))) or 'Nenhuma')
        st.dataframe(manifest.groupby('produto_esperado').size().rename('Fotos'))
        approved = st.checkbox('Confirmo que revisei e aprovei todas as imagens deste gabarito.')
        if st.button('Iniciar teste automatizado', disabled=not approved or bool(missing) or len(products)<2):
            st.session_state.pop('batch_result', None)
            try:
                from src.clip_model import load_model
                with st.spinner('Carregando CLIP (fora da medição por imagem)...'):
                    load_model()
                bar = st.progress(0.0)
                result = evaluate(dataset, manifest, used_prompts, classifier, lambda n,total: bar.progress(n/total))
                st.session_state['batch_result'] = (result, dict(used_prompts), mode)
            except Exception as exc:
                st.error(f'Falha no teste: {exc}')
        if 'batch_result' in st.session_state:
            result, used, tested_mode = st.session_state['batch_result']
            st.write('Método executado: '+tested_mode)
            if used != used_prompts:
                st.warning('O catálogo mudou desde o teste. Execute novamente para avaliar as classes atuais.')
            valid, groups, matrix = summarize(result, used)
            n = len(valid); correct = int(valid.acerto.sum())
            x,y,z,w = st.columns(4)
            x.metric('Acurácia (classificadas)', f'{correct/n:.2%}' if n else 'N/D')
            y.metric('Acertos', correct)
            z.metric('Erros de classificação', n-correct)
            w.metric('Tempo médio por imagem', f'{valid.tempo_ms.mean():.1f} ms' if n else 'N/D')
            st.write(f'Processadas: {n}/{len(result)} | Falhas técnicas: {len(result)-n} | Classes utilizadas: {len(used)}')
            if len(result)!=n: st.warning('Falhas técnicas excluídas da acurácia; consulte a tabela de resultados.')
            st.subheader('Acurácia por categoria e produto')
            for key, table in groups.items():
                st.write({'categoria':'Por categoria','real':'Por produto'}[key]); st.dataframe(table)
                if len(table): st.bar_chart(table['acuracia'])
            st.subheader('Matriz de confusão — linhas reais, colunas previstas')
            st.dataframe(matrix.style.background_gradient(cmap='Blues', axis=None) if __import__('importlib').util.find_spec('matplotlib') else matrix)
            st.dataframe(result)
            st.download_button('Exportar resultados do lote', result.to_csv(index=False).encode('utf-8-sig'), 'teste_lote_v25.csv','text/csv')
            st.download_button('Exportar matriz de confusão', matrix.to_csv().encode('utf-8-sig'), 'matriz_confusao_v25.csv','text/csv')
            st.download_button('Exportar classes e prompts utilizados', pd.DataFrame(list(used.items()),columns=['produto','prompt']).to_csv(index=False).encode('utf-8-sig'), 'classes_experimento_v25.csv','text/csv')

if st.session_state.pagina == pages[5]:
    from src.batch_test import read_dataset
    from src.dataset_edit import add_guarana
    dataset=ROOT/'fotografias_75_produtos'
    try:
        manifest=read_dataset(dataset)
        name=st.selectbox('Produto',sorted(manifest.produto_esperado.unique()))
        for row in manifest[manifest.produto_esperado==name].itertuples():
            path=(dataset/row.arquivo.replace('\\','/')).resolve()
            if path.is_relative_to(dataset.resolve()) and path.is_file(): st.image(str(path),caption=row.arquivo,width=220)
        st.subheader('Completar fotografias de Guaraná Antarctica')
        st.write(f"Fotos existentes: {sum(manifest.produto_esperado=='Guaraná Antarctica')}/3")
        with st.form('foto_manual',clear_on_submit=True):
            photo=st.file_uploader('Fotografia real',type=['jpg','jpeg','png'])
            origin=st.text_input('Origem, autor e licença (ou fotografia própria)')
            approved=st.checkbox('Confirmei o produto e a autorização de uso.')
            if st.form_submit_button('Adicionar fotografia'):
                if photo is None or not approved: st.error('Envie a fotografia e confirme a revisão.')
                else:
                    add_guarana(dataset,photo.getvalue(),origin)
                    st.session_state.pop('batch_result',None)
                    st.rerun()
    except Exception as exc: st.error(str(exc))

st.divider()
st.caption('IESB | Ciência de Dados e Inteligência Artificial | Projeto Integrador IV — 2026')
