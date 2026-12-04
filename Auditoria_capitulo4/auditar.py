"""Auditoría actual del capítulo 4; no ejecuta modelos ni reconstruye campañas.

python3 Auditoria_capitulo4/auditar.py
Verifica las 40 000 etiquetas, y expansión CLIPS de las primeras 200 válidas.
Guarda un reporte fechado con huellas; no modifica el repositorio de origen.
"""
from pathlib import Path
from datetime import datetime, timezone
from collections import Counter, defaultdict
from dataclasses import asdict
import hashlib
import json
import sys
import zipfile
import pickletools
import importlib.metadata

REPO = Path('/home/sergio/Qwen2.5-7B')
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(REPO))
from qwen_gpsr.evaluation.dataset_evaluation import ClipsPlanValidator, evaluate_dataset_rows, DEFAULT_CLIPS_RULES
from qwen_gpsr.domain.knowledge import parse_data
from qwen_gpsr.domain.catalog_validation import validate_catalogs
from qwen_gpsr.domain.command_constants import TEMPLATE_VARIANTS, validate_template_variants
from qwen_gpsr.paths import CATALOG_DIR


def sha(p):
    h = hashlib.sha256()
    with Path(p).open('rb') as f:
        for chunk in iter(lambda: f.read(4*1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def training_args(p):
    # Inspección de primitivas serializadas; no se deserializa pickle ejecutable.
    keys = {'per_device_train_batch_size', 'gradient_accumulation_steps',
            'num_train_epochs', 'learning_rate', 'seed', 'load_best_model_at_end',
            'metric_for_best_model', 'greater_is_better'}
    out = {}
    with zipfile.ZipFile(p) as z:
        name = next(n for n in z.namelist() if n.endswith('/data.pkl'))
        ops = list(pickletools.genops(z.read(name)))
    for i, (op, key, _) in enumerate(ops):
        if op.name not in ('SHORT_BINUNICODE', 'BINUNICODE') or key not in keys:
            continue
        for op2, val, _ in ops[i+1:]:
            if op2.name in ('MEMOIZE', 'BINPUT', 'LONG_BINPUT'):
                continue
            if op2.name == 'NEWTRUE': val = True
            elif op2.name == 'NEWFALSE': val = False
            out[key] = val
            break
    return out


dataset = REPO/'data/datasets/dataset_gpsr.jsonl'
rows = [json.loads(line) for line in dataset.read_text().splitlines() if line.strip()]
print('Auditando etiquetas y 200 expansiones CLIPS...', flush=True)
validator = ClipsPlanValidator(DEFAULT_CLIPS_RULES)
try:
    evaluation = evaluate_dataset_rows(rows, clips_validator=validator, max_clips_samples=200)
finally:
    validator.close()
normalized = [' '.join(row['input'].lower().split()) for row in rows]
categories = Counter(row['meta']['category'] for row in rows)
variants = defaultdict(set)
for row in rows:
    variants[row['meta']['family']].add(row['meta']['surface_template_id'])
report = {
    'audited_at_utc': datetime.now(timezone.utc).isoformat(),
    'scope': 'Auditoría actual; no acredita las ejecuciones históricas de generación o entrenamiento.',
    'dataset': {'path':str(dataset),'sha256':sha(dataset), 'categories':dict(categories),
                'normalized_duplicates':len(normalized)-len(set(normalized)),
                'observed_variants_per_family':{k:len(v) for k,v in sorted(variants.items())}},
    'validation': evaluation,
    'clips_selection': 'Primeras 200 secuencias válidas en orden de lectura; no muestra aleatoria.',
    'clips_rules': {'path':str(DEFAULT_CLIPS_RULES),'sha256':sha(DEFAULT_CLIPS_RULES)},
    'catalog_issues':[asdict(x) for x in validate_catalogs(parse_data(str(CATALOG_DIR)))],
    'templates': {'families':len(TEMPLATE_VARIANTS),'variants':sum(map(len,TEMPLATE_VARIANTS.values())),
                  'issues':validate_template_variants()},
    'training':{}, 'development':{},
}
for size, step in [('3b','7000'),('7b','5000')]:
    base = REPO/'models'/f'nl2cd_qwen{size}'
    config = json.loads((base/'adapter_config.json').read_text())
    state = json.loads((base/'checkpoint-9000/trainer_state.json').read_text())
    hashes = [sha(base/'adapter_model.safetensors'), sha(base/f'checkpoint-{step}/adapter_model.safetensors')]
    meta = REPO/f'reports/experiments/qwen{size}_repeticiones_60_20261023/assets/qwen_metadata_qwen_clips.json'
    report['training'][size] = {
        'base_model':config['base_model_name_or_path'],
        'best_checkpoint':state['best_model_checkpoint'],
        'best_metric':state['best_metric'],
        'saved_adapter_sha256':hashes[0], 'best_adapter_sha256':hashes[1],
        'saved_equals_best':hashes[0]==hashes[1],
        'args':training_args(base/'training_args.bin'),
        'recorded_inference_revision':json.loads(meta.read_text()).get('base_model_revision'),
        'revision_evidence':str(meta),
    }
bench = REPO/'data/benchmarks/model_evaluation_cases.jsonl'
dev = REPO/'data/development/desarrollo_60_entradas.jsonl'
refs = REPO/'data/development/desarrollo_60_referencias.jsonl'
read = lambda p:[json.loads(l) for l in p.read_text().splitlines() if l.strip()]
a,b,c = read(bench),read(dev),read(refs)
norm = lambda s:' '.join(s.lower().split())
report['development'] = {
    'benchmark_count':len(a), 'development_count':len(b),
    'normalized_overlap_count':len({norm(x['input']) for x in a}&{norm(x['input']) for x in b}),
    'reference_statuses':dict(Counter(x.get('reference_status') for x in c)),
    'files':[{ 'path':str(p),'sha256':sha(p)} for p in (bench,dev,refs)],
    'scope':'Versiones actuales; la ausencia de coincidencia textual no demuestra independencia semántica.',
}
sources = [REPO/'qwen_gpsr/evaluation/dataset_evaluation.py',
           REPO/'qwen_gpsr/domain/goal_schema.py', REPO/'qwen_gpsr/domain/command_constants.py',
           REPO/'qwen_gpsr/runtime/inference.py', REPO/'experiments/backends.py',
           REPO/'experiments/vendor/goal_adapter.py', REPO/'experiments/vendor/goals_planning.clp',
           REPO/'qwen_gpsr/training/train.py', REPO/'qwen_gpsr/training/train_3b.py']
sources += [p for p in sorted(CATALOG_DIR.rglob('*.md')) if p.is_file()]
report['sources'] = [{'path':str(p), 'sha256':sha(p)} for p in sources]
report['audit_script_sha256'] = sha(Path(__file__))
report['audit_packages'] = {name:importlib.metadata.version(name) for name in ['clipspy','PyYAML']}
(OUT/'resultados_auditoria.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'totals':evaluation['totals'],'clips_families':len(evaluation['clips_by_family']),
                  'catalog_issue_codes':[x['code'] for x in report['catalog_issues']], 'template_issues':report['templates']['issues']},ensure_ascii=False))
