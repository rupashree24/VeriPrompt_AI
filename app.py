"""VeriPrompt AI research dashboard: retrieval, verification, datasets and experiments."""
from __future__ import annotations

import csv
import html
import hashlib
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from main import Engine
from modules.dashboard_data import (
    DATA, ROOT, RESULTS, REVIEW_DIR, SETTINGS_FILE, STAGE3,
    load_candidates, load_experiment_runs, load_json, load_manual_reviews,
    load_settings, load_source_tables, load_stage3, save_json,
    save_manual_review,
)
from modules.prompts import PROMPT_TEMPLATES, RAG_STRATEGIES, STRATEGIES
from modules.retriever import Stage3Retriever


st.set_page_config(page_title='VeriPrompt AI', page_icon='🔎', layout='wide', initial_sidebar_state='expanded')
PAGES = [
    '⌂  Overview', '✦  Ask & Verify', '⇄  Prompt Comparison Lab', '⌕  Evidence Explorer',
    '✓  Claim Verification', '▤  Dataset Manager', '▣  Knowledge Base Manager',
    '◷  Experiment History', '⚙  Settings & About',
]
DISPLAY_STRATEGIES = {
    'Zero-shot': 'Zero-shot', 'Few-shot': 'Few-shot', 'Reasoning-based': 'CoT-style',
    'Standard RAG': 'Standard RAG', 'Evidence-Constrained RAG': 'Evidence-constrained RAG',
    'Self-Verification RAG': 'Self-verification RAG',
}
INTERNAL_TO_DISPLAY = {v: k for k, v in DISPLAY_STRATEGIES.items()}
STRATEGY_DISPLAY_ORDER = list(DISPLAY_STRATEGIES)
CHART_COLORS = ['#5EA8FF', '#58D6C3', '#F3B65B', '#FF718B', '#A892FF', '#55C6E8']
PLOTLY_TEMPLATE = 'plotly_dark'


def inject_theme():
    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');
    :root { --navy:#07111f; --panel:#0e1b2d; --panel2:#12243a; --line:#203550; --blue:#5ea8ff; --muted:#8fa6c1; --text:#e8f0fb; --teal:#58d6c3; }
    html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
    .stApp { background: radial-gradient(ellipse at 75% -10%, #173457 0%, #0a1728 38%, #07111f 76%); color:var(--text); }
    [data-testid="stSidebar"] { background:linear-gradient(180deg,#0b192b,#081321); border-right:1px solid var(--line); }
    [data-testid="stSidebar"] h1,[data-testid="stSidebar"] h2,[data-testid="stSidebar"] h3 { font-family:'Space Grotesk',sans-serif; }
    h1,h2,h3 { font-family:'Space Grotesk',sans-serif; letter-spacing:-.025em; }
    h1 { font-size:2.15rem !important; }
    [data-testid="stMetric"] { background:linear-gradient(145deg,rgba(18,36,58,.96),rgba(12,26,43,.96)); border:1px solid #213953; padding:18px 20px; border-radius:15px; box-shadow:0 8px 24px rgba(0,0,0,.14); }
    [data-testid="stMetricLabel"] { color:#a9bdd5 !important; font-size:.82rem; }
    [data-testid="stMetricValue"] { color:#f4f8ff !important; font-family:'Space Grotesk',sans-serif; }
    [data-testid="stMetricDelta"] { font-size:.78rem; }
    div[data-testid="stVerticalBlockBorderWrapper"] { border-color:#203550 !important; border-radius:15px; }
    .stButton button, .stDownloadButton button, [data-testid="stFormSubmitButton"] button { border-radius:10px; border:1px solid #3976b8; background:linear-gradient(120deg,#2467ad,#328ed1); color:white; font-weight:600; transition:filter .15s ease; }
    .stButton button:hover, .stDownloadButton button:hover { filter:brightness(1.12); border-color:#79b9ff; }
    [data-baseweb="input"] input, [data-baseweb="textarea"] textarea, [data-baseweb="select"] > div { background:#0c1a2b; border-color:#29425f; }
    [data-testid="stDataFrame"] { border:1px solid #203550; border-radius:12px; overflow:hidden; }
    [data-testid="stAlert"] { border-radius:12px; }
    .vp-eyebrow { color:#72b5ff; font-size:.76rem; letter-spacing:.13em; text-transform:uppercase; font-weight:700; margin-bottom:.35rem; }
    .vp-muted { color:#9db1ca; }
    .vp-card { border:1px solid #203550; border-radius:15px; padding:18px 20px; background:linear-gradient(145deg,rgba(18,36,58,.88),rgba(10,24,40,.94)); }
    .vp-pill { display:inline-block; border:1px solid #2d5278; color:#9ecaff; background:#102744; border-radius:99px; padding:3px 10px; font-size:.76rem; margin-right:6px; }
    hr { border-color:#203550 !important; }
    </style>
    """, unsafe_allow_html=True)


def read_tables():
    chunks, facts, schemes, validation = load_stage3()
    catalog, source_review, manifest = load_source_tables()
    questions, claims = load_candidates()
    runs = load_experiment_runs()
    return chunks, facts, schemes, validation, catalog, source_review, manifest, questions, claims, runs


@st.cache_resource
def cached_engine(offline_mode, corpus_mode, folder, model_name, embedding_model, top_k, chunk_size, chunk_overlap, nli_threshold):
    stage3 = corpus_mode == 'Government scheme knowledge base'
    return Engine(
        demo=offline_mode, folder=folder, stage3=stage3, model_name=model_name,embedding_model=embedding_model,
        top_k=top_k, chunk_size=chunk_size, chunk_overlap=chunk_overlap,
        nli_threshold=nli_threshold,
    )


@st.cache_resource
def cached_stage3_retriever(embedding_model):
    return Stage3Retriever(STAGE3,embedding_model)


def get_engine(settings, offline_mode, corpus_mode, folder):
    return cached_engine(
        offline_mode, corpus_mode, str(folder), settings['model_name'],settings['embedding_model'],settings['top_k'],
        settings['chunk_size'], settings['chunk_overlap'], settings['nli_threshold'],
    )


def format_percent(frame, column):
    if frame is None or frame.empty or column not in frame:
        return 'N/A'
    values = pd.to_numeric(frame[column], errors='coerce').dropna()
    return f'{values.mean():.1f}%' if len(values) else 'N/A'


def all_result_rows(runs):
    parts = [run['results'] for run in runs if isinstance(run.get('results'), pd.DataFrame) and not run['results'].empty]
    return pd.concat(parts, ignore_index=True) if parts else pd.DataFrame()


def style_plot(fig, height=340):
    fig.update_layout(
        template=PLOTLY_TEMPLATE, height=height,
        paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
        font={'family':'DM Sans, sans-serif','color':'#d8e5f5'},
        margin={'l':18,'r':18,'t':42,'b':18},
        legend={'bgcolor':'rgba(0,0,0,0)'},
    )
    fig.update_xaxes(gridcolor='rgba(117,148,183,.14)', zerolinecolor='rgba(117,148,183,.14)')
    fig.update_yaxes(gridcolor='rgba(117,148,183,.14)', zerolinecolor='rgba(117,148,183,.14)')
    return fig


def metric_row(items):
    cols = st.columns(len(items))
    for col, (label, value, help_text) in zip(cols, items):
        col.metric(label, value, help=help_text)


def available_scheme_options(chunks, catalog):
    pairs = {}
    for row in chunks:
        sid = row.get('scheme_id')
        if sid:
            pairs[str(sid)] = row.get('scheme_name', sid)
    if not pairs and not catalog.empty and {'scheme_id','scheme_name'}.issubset(catalog.columns):
        pairs = dict(zip(catalog['scheme_id'].astype(str), catalog['scheme_name'].astype(str)))
    return pairs


def save_exploratory_run(results, question, scheme_id, settings, run_kind='comparison', corpus_mode='Government scheme knowledge base', verification_depth='Fast'):
    created = datetime.now(timezone.utc)
    run_id = created.strftime('%Y%m%dT%H%M%SZ')
    out = RESULTS / f'{run_kind}_{run_id}'
    out.mkdir(parents=True, exist_ok=False)
    rows = []
    for result in results:
        rows.append({
            'question': question, 'scheme_id': scheme_id or '',
            'strategy': INTERNAL_TO_DISPLAY.get(result['strategy'], result['strategy']),
            **result['metrics'], 'answer': result['answer'],
        })
    pd.DataFrame(rows).to_csv(out / 'evaluation_results.csv', index=False)
    (out / 'details.json').write_text(json.dumps(results, ensure_ascii=False, indent=2, default=str), encoding='utf-8')
    config = {
        'run_type': run_kind, 'created_at_utc': created.isoformat(),
        'generator_model': settings['model_name'], 'scheme_id': scheme_id,
        'question': question, 'strategies': [r['strategy'] for r in results],
        'corpus_mode':corpus_mode,'verification_depth':verification_depth,
        'retrieval_top_k': settings['top_k'], 'chunk_words': settings['chunk_size'],
        'chunk_overlap_words': settings['chunk_overlap'], 'nli_threshold': settings['nli_threshold'],
        'dataset_status': 'exploratory; current bundled sources and labels are candidates',
    }
    (out / 'experiment_config.json').write_text(json.dumps(config, indent=2), encoding='utf-8')
    return out


def render_overview(data, settings):
    chunks, facts, schemes, validation, catalog, source_review, manifest, questions, claims, runs = data
    st.markdown('<div class="vp-eyebrow">Research workspace</div>', unsafe_allow_html=True)
    st.title('VeriPrompt AI')
    st.caption('LLM fact-checking and hallucination evaluation using retrieval-augmented generation and comparative prompting.')
    result_rows = all_result_rows(runs)
    scheme_count = int(catalog['scheme_id'].nunique()) if not catalog.empty and 'scheme_id' in catalog else 0
    indexed_docs = len({str(row.get('sha256')) for row in chunks if row.get('sha256')})
    metric_row([
        ('Schemes in catalogue', f'{scheme_count:,}', 'Actual records in dataset_builder/scheme_catalog.csv.'),
        ('Indexed documents', f'{indexed_docs:,}', 'Distinct source hashes represented in Stage 3 chunks.'),
        ('Question candidates', f'{len(questions):,}', 'Candidate questions in the repository; not all are approved.'),
        ('Claim candidates', f'{len(claims):,}', 'Candidate claim records; not human ground truth.'),
    ])
    metric_row([
        ('Faithfulness', format_percent(result_rows, 'faithfulness'), 'Mean from saved experiment result rows; N/A until runs are saved.'),
        ('Hallucination proxy', format_percent(result_rows, 'hallucination'), 'Contradiction proxy from saved runs; N/A until results exist.'),
        ('Knowledge base', 'Ready' if validation.get('structural_pass') else 'Needs review', 'Structural validation does not establish source approval.'),
        ('Saved experiments', f'{len(runs):,}', 'Run folders found under results/.'),
    ])
    st.divider()
    left, right = st.columns([1.15, .85])
    with left:
        st.subheader('Hallucination rate by strategy')
        if not result_rows.empty and 'strategy' in result_rows and 'hallucination' in result_rows:
            frame = result_rows.copy()
            frame['strategy'] = frame['strategy'].map(lambda x: INTERNAL_TO_DISPLAY.get(x, x))
            summary = frame.groupby('strategy', as_index=False)['hallucination'].mean()
            fig = px.bar(summary, x='strategy', y='hallucination', color='strategy', color_discrete_sequence=CHART_COLORS, labels={'hallucination':'Contradiction proxy (%)','strategy':''})
            st.plotly_chart(style_plot(fig), width='stretch')
        else:
            st.info('No completed experiment results are saved. This chart will appear after a real run; no sample scores are displayed.')
    with right:
        st.subheader('Claim candidate labels')
        if claims and 'candidate_label' in claims[0]:
            labels = pd.Series([r.get('candidate_label','Unlabeled') for r in claims]).value_counts().rename_axis('Candidate recommendation').reset_index(name='Records')
            fig = px.pie(labels, names='Candidate recommendation', values='Records', hole=.64, color_discrete_sequence=CHART_COLORS)
            st.plotly_chart(style_plot(fig), width='stretch')
            st.caption('Candidate recommendations only; these are not measured verifier outcomes.')
        else:
            st.info('No claim label data is available.')
    st.subheader('Knowledge base status')
    approvals = source_review['decision'].fillna('').str.lower().isin(['approved','historical_approved']).sum() if not source_review.empty and 'decision' in source_review else 0
    metric_row([
        ('Stage 3 chunks', f'{len(chunks):,}', 'Chunks in the generated Stage 3 metadata.'),
        ('Candidate facts', f'{len(facts):,}', 'Extracted evidence candidates from the Stage 3 pipeline.'),
        ('Human-approved sources', f'{int(approvals):,}', 'Decision entries currently marked approved in the source review ledger.'),
        ('Structural check', 'Pass' if validation.get('structural_pass') else 'Unavailable', 'Hash and index checks only.'),
    ])
    st.subheader('Recent experiments')
    if runs:
        st.dataframe(pd.DataFrame([{'Run':r['name'],'Created (UTC)':r['created_at'] or 'Not recorded','Model':r['model'],'Rows':len(r['results']) if isinstance(r['results'],pd.DataFrame) else 'Unavailable'} for r in runs[:5]]), width='stretch', hide_index=True)
    else:
        st.caption('No experiment history has been recorded yet.')


def render_ask_verify(data, settings, offline, corpus_mode, folder):
    chunks, _, _, _, catalog, *_ = data
    st.markdown('<div class="vp-eyebrow">Question answering</div>', unsafe_allow_html=True)
    st.title('Ask & Verify')
    scheme_options = available_scheme_options(chunks, catalog)
    scheme_labels = {'All schemes': None}
    scheme_labels.update({f'{name} ({sid})': sid for sid,name in scheme_options.items()})
    with st.form('ask_verify_form'):
        question = st.text_area('Question', placeholder='Ask a question about eligibility, benefits, required documents, deadlines…', height=90)
        selected_scheme = st.selectbox('Government scheme', list(scheme_labels)) if scheme_labels else 'All schemes'
        model_caption = 'Offline local baseline' if offline else settings['model_name']
        st.caption(f'Answer model: **{model_caption}** · Prompt strategies use the repository pipeline.')
        st.selectbox('LLM', ['Offline local baseline' if offline else f"Gemini API · {settings['model_name']}"], disabled=True)
        strategy_display = st.selectbox('Prompt strategy', STRATEGY_DISPLAY_ORDER, index=4)
        speed = st.radio('Verification depth', ['Fast','Thorough'], index=0 if settings.get('fast_mode',True) else 1, horizontal=True, help='Fast uses local claim splitting and three evidence passages. Thorough uses Gemini claim extraction and five passages.')
        custom_answer = st.text_area('Optional answer to check', placeholder='Paste an answer here to skip answer generation. In offline mode, an answer is required.', height=110)
        submitted = st.form_submit_button('Generate and verify' if not custom_answer else 'Verify answer', type='primary')
    if speed == 'Fast':
        st.caption('Fast mode can miss compound or nuanced claims. Select Thorough for a more complete check.')
    if submitted:
        if not question.strip():
            st.warning('Enter a question first.')
        elif offline and not custom_answer.strip():
            st.warning('Offline mode cannot generate answers. Paste an answer to verify, or turn off Offline mode to use Gemini.')
        else:
            try:
                with st.status('Preparing the fact checker…', expanded=True) as status:
                    status.update(label='Loading configured retrieval and verification models…')
                    e = get_engine(settings, offline, corpus_mode, folder)
                    result = e.run(
                        question.strip(), DISPLAY_STRATEGIES[strategy_display],
                        custom_answer.strip() or None,
                        progress_callback=lambda message: status.update(label=message),
                        fast_mode=speed=='Fast', scheme_id=scheme_labels.get(selected_scheme),
                        template_overrides=settings.get('prompt_templates'),
                    )
                    status.update(label='Fact check complete', state='complete')
                st.session_state['last_verification'] = result
                st.session_state['last_question'] = question.strip()
                st.session_state['last_scheme_id'] = scheme_labels.get(selected_scheme)
            except Exception as exc:
                st.error(f'Fact check failed: {type(exc).__name__}: {exc}')
    result = st.session_state.get('last_verification')
    if result:
        st.markdown('### Latest saved answer')
        st.caption(f"Question: {st.session_state.get('last_question', 'Not recorded')}")
        st.markdown('<div class="vp-card">', unsafe_allow_html=True)
        st.write(result['answer'])
        st.markdown('</div>', unsafe_allow_html=True)
        summary = result['verification']['summary']
        st.caption(f"Overall status: **{result['verification']['status']}** · {summary.get('claim_count',0)} claims checked")
        st.caption(f"Strategy: {INTERNAL_TO_DISPLAY.get(result.get('strategy'), result.get('strategy','Not recorded'))}")
        metric_row([
            ('Faithfulness', f"{result['metrics']['faithfulness']:.1f}%" if result['metrics']['faithfulness'] is not None else 'N/A','Supported claims / extracted claims.'),
            ('Contradiction proxy', f"{result['metrics']['contradiction_rate']:.1f}%" if result['metrics']['contradiction_rate'] is not None else 'N/A','Contradicted claims / extracted claims.'),
            ('Citation coverage', f"{result['metrics']['citation_coverage']:.1f}%" if result['metrics']['citation_coverage'] is not None else 'N/A','Claims with at least one citation.'),
            ('Latency', f"{result['metrics']['latency_seconds']:.1f}s",'Includes the answer pipeline and verification.'),
        ])
        st.subheader('Claim results')
        for i, claim in enumerate(result['claims'],1):
            label = claim['label']
            icon = '🟢' if label=='Supported' else '🔴' if label in {'Contradicted','Unsupported'} else '🟠'
            with st.expander(f'{icon} Claim {i} · {label} · {claim["claim"]}', expanded=i==1):
                st.write(f"Citation status: **{claim['citation_status']}** · Conflict: **{'Yes' if claim['conflict'] else 'No'}**")
                st.dataframe(pd.DataFrame(claim['evidence']), width='stretch', hide_index=True)
        with st.expander('Retrieved passages and provenance'):
            st.dataframe(pd.DataFrame(result['retrieved_evidence']), width='stretch', hide_index=True)
            st.caption('For RAG strategies, these passages were supplied to answer generation. Other strategies retrieve only for independent verification.')
        st.download_button('Download verification report (JSON)', json.dumps(result,ensure_ascii=False,indent=2,default=str), 'veriprompt_verification.json', 'application/json')


def render_comparison(data, settings, offline, corpus_mode, folder):
    chunks, _, _, _, catalog, *_ = data
    st.markdown('<div class="vp-eyebrow">Controlled prompt study</div>', unsafe_allow_html=True)
    st.title('Prompt Comparison Lab')
    st.caption('Run the same question across all six implemented strategies. Exploratory runs are not research findings unless the approved Stage 6 benchmark is used.')
    if offline:
        st.warning('Turn off Offline mode in the sidebar to compare generated answers. Offline fixture mode does not compare real prompts.')
    scheme_options = available_scheme_options(chunks,catalog)
    scheme_labels = {'All schemes': None, **{f'{name} ({sid})':sid for sid,name in scheme_options.items()}}
    question = st.text_area('Shared research question', key='comparison_question', placeholder='Enter one question for all six strategies')
    selected_scheme = st.selectbox('Scheme scope', list(scheme_labels), key='comparison_scheme')
    depth = st.selectbox('Verification depth', ['Fast','Thorough'], help='Fast skips Gemini claim extraction and uses three evidence passages; Thorough uses Gemini extraction and five passages.')
    submitted = st.button('Run six-strategy comparison', type='primary', disabled=offline)
    if submitted:
        if not question.strip(): st.warning('Enter a comparison question.')
        else:
            try:
                e = get_engine(settings,offline,corpus_mode,folder)
                status = st.status('Running comparison…', expanded=True)
                results=[]
                progress=st.progress(0)
                for idx, display_name in enumerate(STRATEGY_DISPLAY_ORDER,1):
                    status.update(label=f'{idx}/6 · {display_name}: generating and verifying')
                    results.append(e.run(
                        question.strip(),DISPLAY_STRATEGIES[display_name],fast_mode=depth=='Fast',
                        scheme_id=scheme_labels.get(selected_scheme),template_overrides=settings.get('prompt_templates'),
                    ))
                    progress.progress(idx/len(STRATEGY_DISPLAY_ORDER))
                status.update(label='All strategies completed',state='complete')
                st.session_state['comparison_results']=results
                st.session_state['comparison_question_value']=question.strip()
                st.session_state['comparison_scheme_id']=scheme_labels.get(selected_scheme)
            except Exception as exc:
                st.error(f'Comparison failed: {type(exc).__name__}: {exc}')
    results = st.session_state.get('comparison_results')
    if results:
        question_value = st.session_state.get('comparison_question_value','')
        scheme_id = st.session_state.get('comparison_scheme_id')
        rows=[]
        for result in results:
            m=result['metrics']; rows.append({
                'Strategy':INTERNAL_TO_DISPLAY.get(result['strategy'],result['strategy']),
                'Faithfulness (%)':m.get('faithfulness'), 'Hallucination proxy (%)':m.get('hallucination'),
                'Citation validity (%)':m.get('valid_citation_coverage'), 'Latency (s)':m.get('latency_seconds'),
                'Tokens':m.get('tokens'), 'Claims':m.get('claim_count'),
            })
        frame=pd.DataFrame(rows)
        st.subheader('Strategy scorecard')
        st.dataframe(frame,width='stretch',hide_index=True)
        cols=st.columns(2)
        with cols[0]:
            f=px.bar(frame,x='Strategy',y='Faithfulness (%)',color='Strategy',color_discrete_sequence=CHART_COLORS)
            st.plotly_chart(style_plot(f),width='stretch')
        with cols[1]:
            f=px.bar(frame,x='Strategy',y='Latency (s)',color='Strategy',color_discrete_sequence=CHART_COLORS)
            st.plotly_chart(style_plot(f),width='stretch')
        st.subheader('Responses')
        for start in range(0,len(results),2):
            pair=results[start:start+2]
            response_cols=st.columns(len(pair))
            for col,result in zip(response_cols,pair):
                with col:
                    st.markdown(f"#### {INTERNAL_TO_DISPLAY.get(result['strategy'],result['strategy'])}")
                    st.markdown('<div class="vp-card">',unsafe_allow_html=True); st.write(result['answer']); st.markdown('</div>',unsafe_allow_html=True)
                    st.caption(f"Faithfulness {result['metrics']['faithfulness'] if result['metrics']['faithfulness'] is not None else 'N/A'} · {result['metrics']['latency_seconds']:.1f}s · tokens {result['metrics']['tokens'] if result['metrics']['tokens'] is not None else 'N/A'}")
        st.download_button('Export comparison CSV',frame.to_csv(index=False).encode('utf-8'),'prompt_comparison.csv','text/csv')
        with st.expander('Save this run to Experiment History'):
            st.write('Saving records the actual responses and configuration under results/.')
            if st.button('Save experiment run',key='save_comparison_run'):
                out=save_exploratory_run(results,question_value,scheme_id,settings,corpus_mode=corpus_mode,verification_depth=depth)
                st.success(f'Saved run: {out.relative_to(ROOT)}')


def render_evidence_explorer(data, settings, corpus_mode, folder):
    chunks, _, _, _, catalog, *_ = data
    st.markdown('<div class="vp-eyebrow">Source-grounded retrieval</div>',unsafe_allow_html=True)
    st.title('Evidence Explorer')
    query=st.text_input('Search evidence chunks',placeholder='Search a policy rule, age limit, benefit or required document',key='evidence_search_input')
    scheme_options=available_scheme_options(chunks,catalog)
    scheme_labels={'All schemes':None,**{f'{name} ({sid})':sid for sid,name in scheme_options.items()}}
    selected_scheme=st.selectbox('Scheme filter',list(scheme_labels),key='evidence_scheme')
    k=st.slider('Top evidence passages',1,15,settings['top_k'])
    use_semantic=corpus_mode=='Government scheme knowledge base' and st.checkbox('Use existing semantic FAISS index',value=True)
    if st.button('Search evidence',type='primary'):
        if not query.strip(): st.warning('Enter a search query.')
        else:
            try:
                if use_semantic:
                    retriever=cached_stage3_retriever(settings['embedding_model'])
                    hits=retriever.search(query.strip(),k,scheme_id=scheme_labels.get(selected_scheme))
                elif corpus_mode=='Government scheme knowledge base':
                    e=get_engine(settings,True,corpus_mode,folder); hits=e.retriever.search(query.strip(),k,scheme_id=scheme_labels.get(selected_scheme))
                else:
                    e=get_engine(settings,True,corpus_mode,folder); hits=e.retriever.search(query.strip(),k)
                st.session_state['evidence_search_results']=hits
                st.session_state['evidence_search_query']=query.strip()
            except Exception as exc: st.error(f'Evidence search failed: {type(exc).__name__}: {exc}')
    hits=st.session_state.get('evidence_search_results',[])
    last=st.session_state.get('last_verification')
    valid_ids={e.get('chunk_id') for e in (last or {}).get('generation_evidence',[])}
    source_manifest=load_json(DATA/'scheme_collection'/'manifest.json',[]) or []
    for rank,hit in enumerate(hits,1):
        score=hit.get('similarity',hit.get('score'))
        source_hash=hit.get('sha256')
        source_meta=next((r for r in source_manifest if r.get('sha256')==source_hash),{})
        source_url=hit.get('source_url') or source_meta.get('final_url')
        document_name=source_meta.get('filename') or (Path(source_url).name if source_url else '') or hit.get('source') or hit.get('source_chunk_id') or 'Not recorded'
        with st.container(border=True):
            top=st.columns([.08,.58,.17,.17])
            top[0].markdown(f'**{rank:02d}**')
            top[1].markdown(f"**{hit.get('scheme_name') or hit.get('source','Source')}** · page {hit.get('page','?')}")
            top[2].metric('Similarity',f'{score:.3f}' if isinstance(score,(int,float)) else 'N/A')
            top[3].metric('Citation in last answer','Yes' if hit.get('chunk_id') in valid_ids else '—')
            passage=html.escape(str(hit.get('text','')))
            search_terms=[term for term in st.session_state.get('evidence_search_query','').split() if len(term)>1]
            for term in search_terms:
                passage=re.sub(re.escape(html.escape(term)),lambda match:f'<mark style="background:#245a85;color:#fff;border-radius:3px;padding:0 2px">{match.group(0)}</mark>',passage,flags=re.IGNORECASE)
            st.markdown(passage,unsafe_allow_html=True)
            meta=st.columns(3)
            meta[0].caption(f'Document: {document_name}')
            meta[1].caption(f"SHA-256: {hit.get('sha256','Not recorded')}")
            url=source_url
            if isinstance(url,str) and url.startswith(('https://','http://')):
                meta[2].markdown(f'[Open source]({url})')
            else:
                meta[2].caption(f"Source URL: {url or 'Not recorded'}")
            source_format=source_meta.get('format')
            if source_hash and source_format:
                path=DATA/'scheme_collection'/'raw'/f'{source_hash}.{source_format}'
                if path.is_file():
                    st.download_button('Download captured source',path.read_bytes(),path.name,key=f'download_{rank}_{source_hash}')
    if not hits and query.strip(): st.info('No results yet. Click Search evidence to retrieve passages.')
    if last:
        with st.expander('Last verification citation audit'):
            st.dataframe(pd.DataFrame([{'Claim':c['claim'],'Citation status':c['citation_status'],'Citation valid':c['citation_valid']} for c in last.get('claims',[])]),width='stretch',hide_index=True)


def render_claim_verification():
    st.markdown('<div class="vp-eyebrow">Claim-level evidence judgments</div>',unsafe_allow_html=True)
    st.title('Claim Verification')
    result=st.session_state.get('last_verification')
    if not result:
        st.info('Run Ask & Verify first. The latest claim report will appear here for review.')
        return
    claims=result.get('claims',[])
    if not claims:
        st.info('No factual claims were extracted from the last answer.')
        return
    filter_label=st.selectbox('Filter by verifier label',['All','Supported','Contradicted','Insufficient evidence','Conflicting evidence'])
    manual=load_manual_reviews('claims')
    shown=[]
    for i,claim in enumerate(claims,1):
        if filter_label!='All' and claim['label']!=filter_label: continue
        strongest=max((e.get('confidence',0.0) for e in claim.get('evidence',[])),default=0.0)
        record_id=f"{st.session_state.get('last_question','')[:48]}::{i}"
        review=manual.get(record_id,{})
        shown.append({'Claim #':i,'Claim':claim['claim'],'Label':claim['label'],'Best pair score':strongest,'Citation':claim['citation_status'],'Manual review':review.get('decision','Pending')})
        with st.expander(f"{claim['label']} · {claim['claim']}"):
            st.write(f"Verifier score (strongest evidence pair): **{strongest:.3f}**. This model score is a heuristic, not calibrated confidence.")
            st.write(f"Citation check: **{claim['citation_status']}**. Conflict detected: **{claim['conflict']}**.")
            if claim.get('evidence'):
                st.dataframe(pd.DataFrame([{
                    'Judgment':e['label'],'Score':e.get('confidence'),'Scheme':e.get('scheme_name'),
                    'Source':e.get('source'),'Page':e.get('page'),'URL':e.get('source_url'),
                    'Passage':e.get('text'),
                } for e in claim['evidence']]),width='stretch',hide_index=True)
            reviewer=st.text_input('Reviewer name',key=f'claim_reviewer_{i}',value=review.get('reviewer',''))
            decision=st.selectbox('Manual decision',['Needs review','Agree','Disagree','Insufficient source'],key=f'claim_decision_{i}',index=['Needs review','Agree','Disagree','Insufficient source'].index(review.get('decision','Needs review')) if review.get('decision','Needs review') in ['Needs review','Agree','Disagree','Insufficient source'] else 0)
            notes=st.text_area('Review notes',key=f'claim_notes_{i}',value=review.get('notes',''))
            if st.button('Save manual review',key=f'save_claim_{i}'):
                if not reviewer.strip(): st.warning('Enter the reviewer name.')
                else:
                    save_manual_review('claims',record_id,decision,reviewer,notes)
                    st.success('Manual review saved separately from candidate labels.')
    st.subheader('Claim summary')
    st.dataframe(pd.DataFrame(shown),width='stretch',hide_index=True)


def render_dataset_manager(data):
    _,_,_,_,catalog,_,_,questions,claims,_=data
    st.markdown('<div class="vp-eyebrow">Review and annotation workspace</div>',unsafe_allow_html=True)
    st.title('Dataset Manager')
    tabs=st.tabs(['Evaluation questions','Claim labels'])
    qreviews=load_manual_reviews('questions'); creviews=load_manual_reviews('claims')
    schemes=sorted({str(q.get('scheme_id','')) for q in questions if q.get('scheme_id')})
    with tabs[0]:
        st.subheader('Stage 4 question candidates')
        f1,f2,f3=st.columns(3)
        scheme=f1.selectbox('Scheme', ['All',*schemes],key='dataset_q_scheme')
        topics=sorted({str(q.get('topic','')) for q in questions if q.get('topic')})
        topic=f2.selectbox('Category', ['All',*topics],key='dataset_q_topic')
        search=f3.text_input('Search question/evidence',key='dataset_q_search')
        qrows=[]
        for row in questions:
            rid=str(row.get('question_id',''))
            review=qreviews.get(rid,{})
            combined=' '.join([str(row.get(k,'')) for k in ('question','reference_answer','evidence','topic')]).lower()
            if scheme!='All' and str(row.get('scheme_id'))!=scheme: continue
            if topic!='All' and str(row.get('topic'))!=topic: continue
            if search and search.lower() not in combined: continue
            qrows.append({**row,'manual_review_decision':review.get('decision','Pending'),'manual_reviewer':review.get('reviewer',''),'manual_notes':review.get('notes','')})
        qframe=pd.DataFrame(qrows)
        st.dataframe(qframe,width='stretch',hide_index=True)
        if not qframe.empty:
            st.download_button('Export filtered questions CSV',qframe.to_csv(index=False).encode('utf-8'),'question_candidates.csv','text/csv',key='download_qcsv')
            st.download_button('Export filtered questions JSON',qframe.to_json(orient='records',force_ascii=False,indent=2),'question_candidates.json','application/json',key='download_qjson')
            rid=st.selectbox('Select question to annotate',qframe['question_id'].astype(str).tolist(),key='q_review_id')
            record=next(q for q in qrows if str(q.get('question_id'))==rid)
            existing=qreviews.get(rid,{})
            with st.form('question_review_form'):
                st.write('**Question:**',record.get('question'))
                st.write('**Reference answer candidate:**',record.get('reference_answer'))
                st.write('**Evidence candidate:**',record.get('evidence'))
                reviewer=st.text_input('Reviewer',existing.get('reviewer',''))
                decision=st.selectbox('Decision',['Needs review','Approve candidate','Reject','Needs revision'],index=['Needs review','Approve candidate','Reject','Needs revision'].index(existing.get('decision','Needs review')) if existing.get('decision','Needs review') in ['Needs review','Approve candidate','Reject','Needs revision'] else 0)
                notes=st.text_area('Annotation notes',existing.get('notes',''))
                if st.form_submit_button('Save annotation'):
                    if not reviewer.strip(): st.error('Enter a reviewer name.')
                    else:
                        save_manual_review('questions',rid,decision,reviewer,notes); st.success('Saved to the separate manual review file.')
    with tabs[1]:
        st.subheader('Stage 5 claim candidates')
        cf1,cf2,cf3=st.columns(3)
        cscheme=cf1.selectbox('Scheme', ['All',*schemes],key='dataset_c_scheme')
        labels=sorted({str(c.get('candidate_label','')) for c in claims if c.get('candidate_label')})
        clabel=cf2.selectbox('Candidate label', ['All',*labels],key='dataset_c_label')
        csearch=cf3.text_input('Search claim/evidence',key='dataset_c_search')
        crows=[]
        for row in claims:
            rid=str(row.get('claim_id','')); review=creviews.get(rid,{})
            combined=' '.join([str(row.get(k,'')) for k in ('claim','evidence','candidate_label','reason_for_candidate')]).lower()
            if cscheme!='All' and str(row.get('scheme_id'))!=cscheme: continue
            if clabel!='All' and str(row.get('candidate_label'))!=clabel: continue
            if csearch and csearch.lower() not in combined: continue
            crows.append({**row,'manual_review_decision':review.get('decision','Pending'),'manual_reviewer':review.get('reviewer',''),'manual_notes':review.get('notes','')})
        cframe=pd.DataFrame(crows)
        st.dataframe(cframe,width='stretch',hide_index=True)
        if not cframe.empty:
            st.download_button('Export filtered claims CSV',cframe.to_csv(index=False).encode('utf-8'),'claim_candidates.csv','text/csv',key='download_ccsv')
            st.download_button('Export filtered claims JSON',cframe.to_json(orient='records',force_ascii=False,indent=2),'claim_candidates.json','application/json',key='download_cjson')
            rid=st.selectbox('Select claim to annotate',cframe['claim_id'].astype(str).tolist(),key='c_review_id')
            record=next(c for c in crows if str(c.get('claim_id'))==rid); existing=creviews.get(rid,{})
            with st.form('claim_dataset_review_form'):
                st.write('**Claim:**',record.get('claim'))
                st.write('**Candidate label:**',record.get('candidate_label'),'· **Evidence:**',record.get('evidence'))
                reviewer=st.text_input('Reviewer',existing.get('reviewer',''),key='dataset_claim_reviewer')
                decision=st.selectbox('Decision',['Needs review','Supported','Unsupported','Contradicted','Insufficient evidence'],index=['Needs review','Supported','Unsupported','Contradicted','Insufficient evidence'].index(existing.get('decision','Needs review')) if existing.get('decision','Needs review') in ['Needs review','Supported','Unsupported','Contradicted','Insufficient evidence'] else 0,key='dataset_claim_decision')
                notes=st.text_area('Annotation rationale',existing.get('notes',''),key='dataset_claim_notes')
                if st.form_submit_button('Save claim annotation'):
                    if not reviewer.strip(): st.error('Enter a reviewer name.')
                    else:
                        save_manual_review('claims',rid,decision,reviewer,notes); st.success('Saved separately from the candidate label.')


def render_knowledge_manager(data):
    chunks,facts,schemes,validation,catalog,source_review,manifest,*_=data
    st.markdown('<div class="vp-eyebrow">Source governance and indexing</div>',unsafe_allow_html=True)
    st.title('Knowledge Base Manager')
    st.caption('Uploaded files are stored as pending review. They are not indexed as approved evidence until a human records the required source decision and rebuilds Stage 3.')
    scheme_options=available_scheme_options(chunks,catalog)
    if not catalog.empty and {'scheme_id','scheme_name'}.issubset(catalog.columns):
        for sid,name in zip(catalog['scheme_id'].astype(str),catalog['scheme_name'].astype(str)):
            scheme_options.setdefault(sid,name)
    with st.expander('Upload a source document',expanded=False):
        with st.form('upload_source_form'):
            scheme_label=st.selectbox('Scheme', [f'{name} ({sid})' for sid,name in scheme_options.items()])
            uploaded=st.file_uploader('PDF, TXT or Markdown',type=['pdf','txt','md'])
            source_url=st.text_input('Official source URL (or leave blank for uploaded://filename)')
            policy_date=st.text_input('Policy/effective date, if known')
            save_upload=st.form_submit_button('Save as pending review',type='primary')
        if save_upload:
            if not uploaded: st.error('Choose a PDF, TXT or Markdown document.')
            else:
                try:
                    sid=re.search(r'\(([^()]+)\)$',scheme_label).group(1)
                    scheme_name=scheme_options[sid]
                    raw=uploaded.getvalue(); digest=hashlib.sha256(raw).hexdigest()
                    ext=Path(uploaded.name).suffix.lower().lstrip('.')
                    final_url=source_url.strip() or f'uploaded://{Path(uploaded.name).name}'
                    if any(row.get('sha256')==digest for row in manifest.to_dict('records')):
                        st.info('This exact file hash is already present in the collection.')
                    else:
                        raw_dir=DATA/'scheme_collection'/'raw'; raw_dir.mkdir(parents=True,exist_ok=True)
                        (raw_dir/f'{digest}.{ext}').write_bytes(raw)
                        rows=load_json(DATA/'scheme_collection'/'manifest.json',[]) or []
                        rows.append({'scheme_id':sid,'scheme_name':scheme_name,'filename':Path(uploaded.name).name,'requested_url':final_url,'final_url':final_url,'retrieved_at':datetime.now(timezone.utc).isoformat(),'sha256':digest,'format':ext,'characters':None,'status':'pending_review'})
                        save_json(DATA/'scheme_collection'/'manifest.json',rows)
                        review_path=ROOT/'stage3_pipeline'/'review.csv'
                        if review_path.is_file():
                            current=pd.read_csv(review_path,keep_default_na=False)
                        else:
                            current=pd.DataFrame(columns=['scheme_id','sha256','final_url','decision','effective_date','reviewer','notes'])
                        current=pd.concat([current,pd.DataFrame([{'scheme_id':sid,'sha256':digest,'final_url':final_url,'decision':'','effective_date':policy_date.strip(),'reviewer':'','notes':''}])],ignore_index=True)
                        current.to_csv(review_path,index=False,encoding='utf-8')
                        st.success(f'Saved {Path(uploaded.name).name} as pending review. SHA-256: {digest}')
                        st.rerun()
                except Exception as exc: st.error(f'Upload failed: {type(exc).__name__}: {exc}')
    st.subheader('Documents and approvals')
    if not source_review.empty:
        edited=st.data_editor(
            source_review,
            width='stretch',hide_index=True,
            column_config={'decision':st.column_config.SelectboxColumn('decision',options=['','hold','candidate_accept','approved','historical_approved'],required=False)},
            key='source_review_editor',
        )
        if st.button('Save source review decisions'):
            ai=edited['reviewer'].astype(str).str.lower().str.startswith('ai ')
            invalid=edited[(edited['decision'].isin(['approved','historical_approved'])) & ((edited['reviewer'].astype(str).str.strip()=='') | (edited['notes'].astype(str).str.strip()=='') | (edited['effective_date'].astype(str).str.strip()=='') | ai)]
            if not invalid.empty: st.error('Approval requires an effective date, human reviewer name and review notes. AI preliminary review cannot approve a source.')
            else:
                edited.to_csv(ROOT/'stage3_pipeline'/'review.csv',index=False,encoding='utf-8'); st.success('Source review ledger saved.')
    else: st.info('No source review rows were found.')
    if not manifest.empty: st.dataframe(manifest,width='stretch',hide_index=True)
    st.subheader('Stage 3 content')
    clean_pages=load_json(STAGE3/'clean_pages.json',[]) or []
    if clean_pages:
        page_options=[f"{row.get('scheme_name')} · {row.get('source')} · page {row.get('page')}" for row in clean_pages]
        selected_page=st.selectbox('Inspect extracted source page',page_options)
        page_index=page_options.index(selected_page)
        st.text_area('Extracted page text',clean_pages[page_index].get('text',''),height=230,disabled=True)
    if chunks:
        schemes_here=sorted({str(c.get('scheme_name','')) for c in chunks})
        scheme_filter=st.selectbox('Inspect chunks for', ['All',*schemes_here],key='kb_chunk_scheme')
        visible=chunks if scheme_filter=='All' else [c for c in chunks if c.get('scheme_name')==scheme_filter]
        st.dataframe(pd.DataFrame(visible),width='stretch',hide_index=True)
    with st.expander('Extracted fact candidates'):
        if facts: st.dataframe(pd.DataFrame(facts),width='stretch',hide_index=True)
        else: st.info('No extracted fact records are available.')
    st.subheader('Rebuild Stage 3 knowledge base')
    st.warning('Rebuilding replaces generated Stage 3 outputs. Strict mode indexes only reviewed and approved pages; ensure pending review decisions are complete first.')
    historical=st.checkbox('Include historical approvals',value=False)
    if st.button('Rebuild Stage 3 extraction and FAISS index',type='primary'):
        command=[sys.executable,str(ROOT/'run_stage3.py'),'--chunk-size',str(settings['chunk_size']),'--chunk-overlap',str(settings['chunk_overlap']),'--embedding-model',settings['embedding_model']]+(['--historical'] if historical else [])
        try:
            with st.spinner('Cleaning sources, applying review gates, extracting candidates and building the index…'):
                completed=subprocess.run(command,cwd=ROOT,capture_output=True,text=True,timeout=3600)
            if completed.returncode==0:
                st.success('Stage 3 rebuild completed.'); st.code(completed.stdout[-5000:] or 'Completed.')
                st.cache_resource.clear(); st.rerun()
            else:
                st.error('Stage 3 rebuild did not complete. Check the output below; pending or low-quality sources may have left no eligible pages.')
                st.code((completed.stdout+'\n'+completed.stderr)[-8000:])
        except Exception as exc: st.error(f'Rebuild failed: {type(exc).__name__}: {exc}')


def render_history(runs):
    st.markdown('<div class="vp-eyebrow">Reproducibility archive</div>',unsafe_allow_html=True)
    st.title('Experiment History')
    if not runs:
        st.info('No experiment runs are saved under results/ yet. Exploratory comparisons can be saved from Prompt Comparison Lab.')
        return
    summary=pd.DataFrame([{'Run':r['name'],'Created UTC':r['created_at'] or 'Not recorded','Model':r['model'],'Result rows':len(r['results']) if isinstance(r.get('results'),pd.DataFrame) else 'Unavailable','Path':str(r['path'].relative_to(ROOT))} for r in runs])
    st.dataframe(summary,width='stretch',hide_index=True)
    labels={r['name']:r for r in runs}
    selected=st.multiselect('Compare saved runs',list(labels),default=list(labels)[:min(2,len(labels))])
    frames=[]
    for name in selected:
        df=labels[name].get('results')
        if isinstance(df,pd.DataFrame) and not df.empty:
            df=df.copy(); df['run']=name
            if 'strategy' in df: df['strategy']=df['strategy'].map(lambda x:INTERNAL_TO_DISPLAY.get(x,x))
            frames.append(df)
    if frames:
        combined=pd.concat(frames,ignore_index=True)
        if 'strategy' in combined and 'faithfulness' in combined:
            metric='hallucination' if 'hallucination' in combined else 'faithfulness'
            st.plotly_chart(style_plot(px.bar(combined,x='strategy',y=metric,color='run',barmode='group',color_discrete_sequence=CHART_COLORS)),width='stretch')
        st.dataframe(combined,width='stretch',hide_index=True)
    for name in selected:
        run=labels[name]
        with st.expander(f"Configuration · {name}"):
            st.json(run['config'])
            config_path=run['path']/'experiment_config.json'
            if config_path.is_file():
                st.download_button('Download run configuration',config_path.read_bytes(),'experiment_config.json','application/json',key=f'config_{name}')
            details_path=run['path']/'details.json'
            if details_path.is_file(): st.download_button('Download full report',details_path.read_bytes(),'details.json','application/json',key=f'details_{name}')


def render_settings(settings):
    st.markdown('<div class="vp-eyebrow">Configuration and methodology</div>',unsafe_allow_html=True)
    st.title('Settings & About')
    st.subheader('Runtime settings')
    st.caption('Settings are stored in data/dashboard_settings.json. API credentials stay in .env and are never saved here.')
    with st.form('settings_form'):
        st.selectbox('LLM provider',['Gemini API'],disabled=True,help='Gemini is the only implemented provider.')
        model=st.text_input('Gemini model ID',settings['model_name'],help='Set a model ID available to your API key. Restart the dashboard after changing .env if the API key is not configured.')
        embedding=st.text_input('Embedding model ID',settings['embedding_model'],help='Changing the model requires rebuilding the FAISS index in Knowledge Base Manager.')
        c1,c2,c3=st.columns(3)
        top_k=c1.number_input('Retrieval Top-K',min_value=1,max_value=20,value=settings['top_k'])
        chunk_size=c2.number_input('Chunk size (words)',min_value=40,max_value=1000,value=settings['chunk_size'])
        overlap=c3.number_input('Chunk overlap (words)',min_value=0,max_value=500,value=settings['chunk_overlap'])
        threshold=st.slider('NLI support/contradiction threshold',.5,.99,settings['nli_threshold'],.01,help='Heuristic confidence threshold; it is not calibrated.')
        fast_default=st.checkbox('Default Fact checker to Fast mode',value=settings.get('fast_mode',True))
        st.markdown('#### Prompt instruction templates')
        overrides={}
        current={**PROMPT_TEMPLATES,**settings.get('prompt_templates',{})}
        template_cols=st.columns(2)
        for idx,(name,template) in enumerate(current.items()):
            with template_cols[idx%2]:
                overrides[name]=st.text_area(name,template,height=120,key=f'template_{idx}')
        submitted=st.form_submit_button('Save settings',type='primary')
    if submitted:
        if overlap>=chunk_size: st.error('Chunk overlap must be smaller than chunk size.')
        elif not model.strip(): st.error('Enter a Gemini model ID.')
        else:
            new_settings={
                'model_name':model.strip(),'embedding_model':embedding.strip(),'top_k':int(top_k),'chunk_size':int(chunk_size),
                'chunk_overlap':int(overlap),'nli_threshold':float(threshold),
                'fast_mode':bool(fast_default),'prompt_templates':overrides,
            }
            save_json(SETTINGS_FILE,new_settings); st.session_state['settings']=new_settings; st.cache_resource.clear()
            st.success('Settings saved. They will apply to the next run.')
    st.divider()
    st.subheader('Gemini credentials')
    st.markdown('Add `GEMINI_API_KEY` to the repository-root `.env` file. Keep the key private; `.env` is ignored by Git. The current model setting is `GEMINI_MODEL`.')
    st.code('GEMINI_API_KEY=your_key_here\nGEMINI_MODEL=gemini-3.5-flash-lite',language='dotenv')
    st.subheader('Architecture and methodology')
    st.markdown('**Documents → page extraction and overlapping chunks → MiniLM embeddings and FAISS → top-K retrieval → Gemini answer strategies → atomic claim extraction → claim-specific retrieval → DeBERTa NLI → citation checks → metrics and benchmark.**')
    st.markdown('**Stack:** Python, Streamlit, Gemini API, Sentence Transformers, FAISS, Transformers/DeBERTa, pandas and Plotly.')
    st.markdown('**Research contribution:** compare six prompting/grounding strategies and evaluate claim-level support, contradiction, evidence insufficiency and citation validity with traceable sources.')
    st.markdown('**Limitations:** bundled sources and labels are candidates; policy currency and human approval are pending; the NLI threshold is uncalibrated; automatic faithfulness/hallucination metrics are proxies; no formal Stage 6 results or Stage 7 accuracy scores are bundled.')
    st.caption('Method notes: README.md · STAGE1_3_AUDIT.md · STAGE4_7_README.md · STAGE1_7_COMPLETION_REPORT.md')


def render_sidebar(settings, offline):
    with st.sidebar:
        st.markdown('<div style="padding:8px 2px 18px"><div style="font-size:.72rem;letter-spacing:.15em;color:#72b5ff;font-weight:700">VERIPROMPT AI</div><div style="font:600 1.05rem Space Grotesk;color:#eef5ff;margin-top:6px">Research Console</div></div>',unsafe_allow_html=True)
        page=st.radio('WORKSPACE',PAGES,label_visibility='collapsed')
        st.divider()
        source=st.radio('KNOWLEDGE BASE',['Government scheme knowledge base','My document folder'],index=0)
        local_folder='tests/fixtures'
        if source=='My document folder': local_folder=st.text_input('Corpus folder', 'tests/fixtures')
        offline_mode=st.toggle('Offline mode',value=offline,help='Uses lexical retrieval and local rule-based checks; no Gemini answers.')
        st.caption(f"Generator · {'Offline baseline' if offline_mode else settings['model_name']}")
        st.divider()
        st.caption('Source approvals are separate from technical index validation.')
    return page,source,local_folder,offline_mode


def main():
    inject_theme()
    if 'settings' not in st.session_state: st.session_state['settings']=load_settings()
    settings=st.session_state['settings']
    offline_default=st.session_state.get('offline_mode',True)
    page,corpus_mode,folder,offline=render_sidebar(settings,offline_default)
    st.session_state['offline_mode']=offline
    data=read_tables()
    try:
        if page==PAGES[0]: render_overview(data,settings)
        elif page==PAGES[1]: render_ask_verify(data,settings,offline,corpus_mode,folder)
        elif page==PAGES[2]: render_comparison(data,settings,offline,corpus_mode,folder)
        elif page==PAGES[3]: render_evidence_explorer(data,settings,corpus_mode,folder)
        elif page==PAGES[4]: render_claim_verification()
        elif page==PAGES[5]: render_dataset_manager(data)
        elif page==PAGES[6]: render_knowledge_manager(data)
        elif page==PAGES[7]: render_history(data[-1])
        else: render_settings(settings)
    except Exception as exc:
        st.error(f'Dashboard page failed: {type(exc).__name__}: {exc}')


def read_tables():
    chunks, facts, schemes, validation = load_stage3()
    catalog, source_review, manifest = load_source_tables()
    questions, claims = load_candidates()
    runs = load_experiment_runs()
    return chunks, facts, schemes, validation, catalog, source_review, manifest, questions, claims, runs


main()
