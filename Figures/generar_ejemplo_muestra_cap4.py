"""Figura vectorial de construcción de muestras a partir del corpus real.

Lee dos filas, verifica sus plantillas y la función semántica, y dibuja
la procedencia compartida de texto y etiqueta. No genera predicciones ni planes.
Ejecutar: python3 Figures/generar_ejemplo_muestra_cap4.py
"""
from pathlib import Path
import ast
import hashlib
import json
import sys
from generar_figuras_conceptuales_cap2_cap3 import canvas, box, arrow, save, INK, DET, PRODUCT, CONFIG

ROOT = Path(__file__).resolve().parent
REPO = Path('/home/sergio/Qwen2.5-7B')
sys.path.insert(0, str(REPO))
from qwen_gpsr.domain.command_constants import TEMPLATE_VARIANTS
from qwen_gpsr.domain.goal_schema import validate_goals

dataset = REPO/'data/datasets/dataset_gpsr.jsonl'
selected = {}
for line_number, line in enumerate(dataset.open(), 1):
    if line_number in (34962, 408):
        selected[line_number] = json.loads(line)
rows = [selected[n] for n in (34962, 408)]
family = 'bringMeObjFromPlcmt'
ctx = {'obj':'apple', 'plcmtLoc':'sofa', 'art':'an', 'fromLocPrep':'from',
       'bringVerb':'give', 'takeVerb':'take'}
assert all(row['meta']['family'] == family for row in rows)
for i, row in enumerate(rows):
    assert TEMPLATE_VARIANTS[family][i].format(**ctx) == row['input']
    assert not validate_goals(row['goals'])
assert rows[0]['goals'] == rows[1]['goals']
# Ejecuta únicamente la función semántica de esta familia, sin construir modelos.
source = REPO/'qwen_gpsr/generation/command_goals.py'
tree = ast.parse(source.read_text())
method = next(n for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
              and n.name == '_goals_bringMeObjFromPlcmt')
namespace = {}
exec(compile(ast.Module(body=[method], type_ignores=[]), str(source), 'exec'), namespace)
assert namespace[method.name](None, ctx) == rows[0]['goals']
record = {
    'scope':'Ejemplo reconstruido de dos filas reales, con plantillas y función semántica verificadas. Sin inferencia ni expansión CLIPS.',
    'dataset':str(dataset), 'dataset_sha256':hashlib.sha256(dataset.read_bytes()).hexdigest(),
    'examples':[{'line':n,**selected[n]} for n in (34962,408)],
    'generation_fields':ctx,
    'semantic_function':method.name,
    'sources':[{ 'path':str(p), 'sha256':hashlib.sha256(p.read_bytes()).hexdigest() }
               for p in (source,REPO/'qwen_gpsr/domain/command_constants.py')],
}
(ROOT/'ejemplo_muestra_cap4_fuente.json').write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n')

fig, ax = canvas((8.7, 6.8))
box(ax,.5,.915,.93,.13,
    'Campos compartidos de generación\nObjeto: apple  ·  Origen: sofa\nDestinatario: me (fijado por la familia)',CONFIG,12)
ax.plot([.5,.5],[.842,.805],color=INK,linewidth=1.2)
ax.plot([.245,.755],[.805,.805],color=INK,linewidth=1.2)
arrow(ax,(.245,.805),(.245,.777))
arrow(ax,(.755,.805),(.755,.777))
box(ax,.245,.705,.42,.125,'Generación lingüística\nPlantillas de la familia\nVariantes v1 y v2',DET,12)
box(ax,.755,.705,.42,.125,'Generación semántica\nFunción asociada con la familia\nMismos campos de contenido',DET,11.6)
arrow(ax,(.245,.635),(.245,.579))
arrow(ax,(.755,.635),(.755,.579))
box(ax,.245,.43,.42,.28,color=PRODUCT)
ax.text(.245,.535,'Dos formulaciones',ha='center',va='center',fontsize=12,weight='bold',color=INK)
ax.text(.245,.465,'$x_1$: “give me an apple\nfrom the sofa”',ha='center',va='center',fontsize=11.7,color=INK,linespacing=1.35)
ax.text(.245,.355,'$x_2$: “take an apple from the sofa\nand bring it to me”',ha='center',va='center',fontsize=11.2,color=INK,linespacing=1.35)
box(ax,.755,.43,.42,.28,color=PRODUCT)
ax.text(.755,.535,r'Una etiqueta común $G_{\mathrm{etq}}$',ha='center',va='center',fontsize=12,weight='bold',color=INK)
ax.text(.755,.42,'\n'.join(rows[0]['goals']),ha='center',va='center',fontsize=12,color=INK,linespacing=1.7)
arrow(ax,(.245,.282),(.245,.225))
arrow(ax,(.755,.282),(.755,.225))
box(ax,.5,.13,.93,.17,color=CONFIG)
ax.text(.5,.185,'Dos muestras: cada orden se guarda con la etiqueta y sus metadatos',
        ha='center',va='center',fontsize=11.8,weight='bold',color=INK)
ax.text(.5,.125,'Familia: bringMeObjFromPlcmt  ·  Variante: v1 para $x_1$; v2 para $x_2$',
        ha='center',va='center',fontsize=11.1,color=INK)
ax.text(.5,.073,'Firma compartida: go → find → take → deliver',ha='center',va='center',fontsize=11.8,color=INK)
ax.text(.5,.008,'Texto y etiqueta se construyen desde el contexto; la etiqueta no se obtiene consultando a Qwen.',
        ha='center',va='center',fontsize=10.2,color=INK)
save(fig,'ejemplo_construccion_muestra_cap4')
print('Verificadas plantillas v1/v2, función semántica y etiquetas de las dos filas del corpus.')
