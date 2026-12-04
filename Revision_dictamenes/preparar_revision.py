"""Prepara una hoja de revisión sin aprobar dictámenes ni alterar las fuentes."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = Path('/home/sergio/Qwen2.5-7B')
SOURCE = ROOT / 'reports/revision_semantica_20261111/dictamenes_sergio.csv'
OUTPUT = HERE / 'revision_autor.csv'

if OUTPUT.exists():
    raise SystemExit('La hoja ya existe; se conserva para no sobrescribir revisiones personales.')

with SOURCE.open(encoding='utf-8-sig', newline='') as f:
    original = list(csv.DictReader(f))
fields = ['group_id','case_id','block','models','records','run_ids',
          'plan_verdict','observed_plan_verdict','response_adequacy','evidence',
          'decision_origin','scenario_confirmation_by',
          'estado_revision_autor','dictamen_plan_autor','adecuacion_respuesta_autor',
          'nombre_revisor_autor','fecha_revision_autor','observaciones_autor']
rows = []
for row in original:
    item = {key:row.get(key,'') for key in fields}
    item['estado_revision_autor'] = 'sin_confirmacion_registrada'
    rows.append(item)
assert len(rows) == 979
assert sum(int(r['records']) for r in rows) == 4500
ids = [identifier for r in rows for identifier in r['run_ids'].split('|')]
assert len(ids) == len(set(ids)) == 4500
with OUTPUT.open('w',encoding='utf-8-sig',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=fields)
    writer.writeheader();writer.writerows(rows)
manifest = dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                groups=len(rows),represented_results=len(ids),
                human_approvals_added=0,policy='Preparación documental; sin aprobación atribuida al autor.')
(HERE/'manifest_revision.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(manifest,ensure_ascii=False))
