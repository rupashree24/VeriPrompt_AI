"""Shared file-backed data helpers for the Streamlit research dashboard."""
from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / 'data'
STAGE3 = DATA / 'stage3_generated'
RESULTS = ROOT / 'results'
SETTINGS_FILE = DATA / 'dashboard_settings.json'
QUESTION_FILE = DATA / 'stage4_5_candidates_v2' / 'stage04_question_candidates_v2.json'
CLAIM_FILE = DATA / 'stage4_5_candidates_v4' / 'stage05_claim_candidates_v4.json'
REVIEW_DIR = DATA / 'manual_reviews'


def load_json(path: Path, default=None):
    if not path.is_file():
        return default
    try:
        return json.loads(path.read_text(encoding='utf-8'))
    except (OSError, json.JSONDecodeError):
        return default


def save_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path.with_suffix(path.suffix + '.tmp')
    temp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding='utf-8')
    temp.replace(path)


def load_settings():
    try:
        from dotenv import load_dotenv
        load_dotenv(ROOT / '.env')
    except ImportError:
        pass
    stored = load_json(SETTINGS_FILE, {}) or {}
    index_config = load_json(STAGE3 / 'index_config.json', {}) or {}
    chunk_size=max(40,min(1000,int(stored.get('chunk_size',120))))
    return {
        'model_name': stored.get('model_name') or os.getenv('GEMINI_MODEL', 'gemini-3.5-flash-lite'),
        'embedding_model':stored.get('embedding_model') or index_config.get('model','sentence-transformers/all-MiniLM-L6-v2'),
        'top_k': max(1,min(20,int(stored.get('top_k',5)))),
        'chunk_size': chunk_size,
        'chunk_overlap': max(0,min(chunk_size-1,int(stored.get('chunk_overlap',25)))),
        'nli_threshold': max(.5,min(.99,float(stored.get('nli_threshold',.8)))),
        'prompt_templates': stored.get('prompt_templates', {}),
        'fast_mode': bool(stored.get('fast_mode', True)),
    }


def load_candidates():
    return load_json(QUESTION_FILE, []) or [], load_json(CLAIM_FILE, []) or []


def load_stage3():
    chunks = load_json(STAGE3 / 'chunks.json', []) or []
    facts = load_json(STAGE3 / 'facts.json', []) or []
    schemes = load_json(STAGE3 / 'schemes.json', []) or []
    report = load_json(STAGE3 / 'validation_report.json', {}) or {}
    return chunks, facts, schemes, report


def load_manual_reviews(kind):
    if kind not in {'questions', 'claims'}:
        raise ValueError('Unsupported review type')
    rows = load_json(REVIEW_DIR / f'{kind}.json', []) or []
    return {str(row.get('record_id')): row for row in rows if row.get('record_id')}


def save_manual_review(kind, record_id, decision, reviewer, notes):
    current = load_manual_reviews(kind)
    current[str(record_id)] = {
        'record_id': str(record_id),
        'decision': decision,
        'reviewer': reviewer.strip(),
        'notes': notes.strip(),
        'updated_at_utc': datetime.now(timezone.utc).isoformat(),
    }
    save_json(REVIEW_DIR / f'{kind}.json', list(current.values()))


def load_experiment_runs():
    runs = []
    if not RESULTS.exists():
        return runs
    for config_path in RESULTS.rglob('experiment_config.json'):
        config = load_json(config_path, {}) or {}
        run_dir = config_path.parent
        result_path = run_dir / 'evaluation_results.csv'
        rows = None
        if result_path.is_file():
            try:
                rows = pd.read_csv(result_path)
            except Exception:
                rows = None
        runs.append({
            'name': run_dir.name,
            'path': run_dir,
            'created_at': config.get('created_at_utc', ''),
            'model': config.get('generator_model', 'Unknown'),
            'strategies': config.get('strategies', []),
            'config': config,
            'results': rows,
        })
    for result_path in RESULTS.rglob('evaluation_results.csv'):
        if any(run['path'] == result_path.parent for run in runs):
            continue
        try:
            rows = pd.read_csv(result_path)
        except Exception:
            rows = None
        runs.append({'name': result_path.parent.name, 'path': result_path.parent,
                     'created_at': '', 'model': 'Not recorded', 'strategies': [],
                     'config': {}, 'results': rows})
    return sorted(runs, key=lambda run: run['created_at'], reverse=True)


def load_source_tables():
    catalog_path = ROOT / 'dataset_builder' / 'scheme_catalog.csv'
    review_path = ROOT / 'stage3_pipeline' / 'review.csv'
    manifest_path = DATA / 'scheme_collection' / 'manifest.json'
    catalog = pd.read_csv(catalog_path) if catalog_path.is_file() else pd.DataFrame()
    review = pd.read_csv(review_path, keep_default_na=False) if review_path.is_file() else pd.DataFrame()
    manifest = pd.DataFrame(load_json(manifest_path, []) or [])
    return catalog, review, manifest
