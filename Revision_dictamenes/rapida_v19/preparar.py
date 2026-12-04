#!/usr/bin/env python3
"""Prepara una muestra fija; nunca registra decisiones personales."""
import csv
import hashlib
import json
import random
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/sergio/Qwen2.5-7B')
SEED = 20261129

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def main():
    if (HERE / 'muestra.json').exists():
        raise SystemExit('La muestra ya existe. No se sobrescribe una revisión preparada.')
    paths = {
        'dictamenes': ROOT / 'reports/analisis_final_20261109/resultados_semanticos_por_intento.csv',
        'referencias': ROOT / 'data/final_v1_20261108/referencias.jsonl',
        '3b': ROOT / 'reports/experiments/final_tesis_v1_20261108/resultados.jsonl',
        '7b': ROOT / 'reports/experiments/final_tesis_v2_20261108/resultados.jsonl',
        'gpt': ROOT / 'reports/promt 1.9/resultados.jsonl',
        'contexto': ROOT / 'docs/experiment/Contexto_y_contrato_final_v01.md',
        'confirmaciones': ROOT / 'reports/revision_semantica_20261111/confirmaciones_escenario_ejecutor_20261112.json',
    }
    rows = list(csv.DictReader(paths['dictamenes'].open(encoding='utf-8-sig')))
    refs = {r['case_id']: r for r in map(json.loads, paths['referencias'].read_text().splitlines())}
    raw = {}
    for key, model in [('3b', 'qwen3b_clips'), ('7b', 'qwen7b_clips'), ('gpt', 'gpt_direct')]:
        for line in paths[key].open():
            r = json.loads(line)
            if r['condition_label'] == model:
                assert r['run_id'] not in raw
                raw[r['run_id']] = r
    assert len(rows) == len(raw) == 4500
    rng = random.Random(SEED)
    chosen = []

    def pick(model, block, n, family=False, case=None, kind='plan'):
        pool = [r for r in rows if r['model'] == model and r['block'] == block
                and r['kind'] == kind and (case is None or r['case_id'] == case)]
        # Una respuesta por caso; las cinco repeticiones no se cuentan como tareas nuevas.
        buckets = {}
        for r in sorted(pool, key=lambda r: r['run_id']):
            ref = refs[r['case_id']]
            key = ref['family_id'] if family else r['case_id']
            buckets.setdefault(key, []).append(r)
        for key in rng.sample(sorted(buckets), n):
            chosen.append(rng.choice(buckets[key]))

    pick('qwen7b_clips', 'principal', 12, family=True)
    for model in ['qwen3b_clips', 'gpt_direct']:
        pick(model, 'principal', 2)
    for model in ['qwen3b_clips', 'qwen7b_clips', 'gpt_direct']:
        pick(model, 'composition', 2)
    pick('qwen7b_clips', 'limits', 1, case='LIM-033')
    pick('gpt_direct', 'limits', 1, kind='rejected')
    rng.shuffle(chosen)
    cases = []
    for s in chosen:
        r, ref = raw[s['run_id']], refs[s['case_id']]
        assert r['case_id'] == s['case_id']
        cases.append({
            'run_id': r['run_id'], 'group_id': s['group_id'], 'case_id': r['case_id'],
            'model': s['model'], 'block': s['block'], 'repetition': r['repetition'],
            'family': ref.get('family_id'), 'kind': s['kind'],
            'input': r['input_original'], 'input_es': ref.get('input_es', ''),
            'requirements': ref.get('required_subtasks', []),
            'admissible': ref.get('admissible_response_classes', []),
            'constraints': ref.get('constraints', []),
            'initial_conditions': ref.get('initial_conditions', {}),
            'plan': r.get('plan'), 'message': r.get('message'),
            'goals': r.get('goals_pred'),
            'previous': s['plan_semantic_verdict'] if s['kind'] == 'plan' else s['response_adequacy'],
            'previous_evidence': s['evidence'],
        })
    assert len(cases) == len({c['run_id'] for c in cases}) == 24
    manifest = {
        'schema': 'revision-personal-muestra-v1', 'seed': SEED,
        'selection': '12 familias distintas de 7B principal, elegidas al azar; 2 casos por configuración/bloque en 3B y GPT principal y las tres composiciones; LIM-033 de 7B dirigido; 1 rechazo GPT límites aleatorio. Una ejecución aleatoria por estrato elegido. Sin filtrar por dictamen. Orden barajado.',
        'scope': '24 respuestas individuales, sin extrapolar aprobación al grupo ni a las 4500 ejecuciones. Auditoría descriptiva; no estimación representativa ni segunda revisión independiente.',
        'sources': {k: {'path': str(p), 'sha256': digest(p)} for k, p in paths.items()},
        'cases': cases,
    }
    data = json.dumps(manifest, ensure_ascii=False, indent=2) + '\n'
    (HERE / 'muestra.json').write_text(data)
    html = (HERE / 'plantilla.html').read_text().replace('__DATA__', data.replace('<', '\\u003c'))
    html = html.replace('__HASH__', hashlib.sha256(data.encode()).hexdigest())
    (HERE / 'revision.html').write_text(html)
    print(f'Muestra preparada: {len(cases)} respuestas; ninguna decisión registrada.')

if __name__ == '__main__':
    main()
