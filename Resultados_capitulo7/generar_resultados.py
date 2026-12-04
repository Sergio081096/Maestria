"""Deriva métricas del capítulo 7 sin consultar modelos ni alterar fuentes.

Uso: python3 Resultados_capitulo7/generar_resultados.py
Requiere numpy y matplotlib. --fuentes permite indicar otra copia del repositorio.
"""
from pathlib import Path
from collections import defaultdict, Counter
import argparse
import csv
import hashlib
import itertools
import json
import shutil
from decimal import Decimal, ROUND_HALF_UP

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
FIG = HERE.parent / 'Figures'
MODELS = ['qwen3b_clips', 'qwen7b_clips', 'gpt_direct']
LABELS = ['Qwen 3B–CLIPS', 'Qwen 7B–CLIPS', 'GPT']
BLOCKS = ['principal', 'composition', 'limits']
COLORS = ['#167c80', '#7259bd', '#d47725']


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def save_csv(name, rows):
    with (HERE / name).open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def fulfilled(row):
    return row['task_outcome'] == 'plan_cumple'


def rates(rows, policy):
    out = []
    for model in MODELS:
        for block in BLOCKS:
            subset = [r for r in rows if r['model'] == model and r['block'] == block
                      and r['task_evaluable'] == 'True']
            n = len(subset)
            wins = sum(fulfilled(r) for r in subset)
            out.append(dict(policy=policy, model=model, block=block,
                            fulfilled=wins, attempts=n, percentage=100*wins/n))
    return out


def intervals(rows, cases, policy):
    out = []
    for block in BLOCKS:
        base = [r for r in rows if r['block'] == block and r['task_evaluable'] == 'True']
        for cluster in ['scenario_id', 'intent_id', 'family_id']:
            keys = sorted({cases[r['case_id']][cluster] for r in base})
            # Una familia única no permite estimar variación entre familias.
            if len(keys) < 2:
                continue
            pos = {key:i for i,key in enumerate(keys)}
            num = np.zeros((3,len(keys))); den = np.zeros_like(num)
            for r in base:
                i = MODELS.index(r['model']); j = pos[cases[r['case_id']][cluster]]
                num[i,j] += fulfilled(r); den[i,j] += 1
            assert np.array_equal(den[0], den[1]) and np.array_equal(den[0], den[2])
            draws = np.random.default_rng(20261109).integers(0,len(keys),size=(10000,len(keys)))
            sampled = num[:,draws].sum(axis=2)/den[:,draws].sum(axis=2)
            point = num.sum(axis=1)/den.sum(axis=1)
            for i,j in itertools.combinations(range(3),2):
                low, high = np.quantile(100*(sampled[i]-sampled[j]), [.025,.975])
                out.append(dict(policy=policy,block=block,cluster=cluster,clusters=len(keys),
                                model_a=MODELS[i],model_b=MODELS[j],
                                difference_pp=float(100*(point[i]-point[j])),
                                ci95_low_pp=float(low),ci95_high_pp=float(high),
                                replications=10000,seed=20261109))
    return out


def robustness(rows, cases, policy):
    output = []
    for model in MODELS:
        base = [r for r in rows if r['model'] == model and r['block'] == 'principal']
        forms = {}
        for form in ['canonical','lexical','syntactic']:
            group = [r for r in base if cases[r['case_id']]['formulation'] == form]
            assert len(group) == 300
            forms[form] = sum(fulfilled(r) for r in group)
        rounds = defaultdict(list); scenarios = defaultdict(list); orders = defaultdict(list)
        for r in base:
            scenario = cases[r['case_id']]['scenario_id']
            rounds[(scenario,r['repetition'])].append(r)
            scenarios[scenario].append(r)
            orders[r['case_id']].append(r)
        assert len(rounds)==300 and all(len(rs)==3 for rs in rounds.values())
        assert len(scenarios)==60 and all(len(rs)==15 for rs in scenarios.values())
        assert len(orders)==180 and all(len(rs)==5 for rs in orders.values())
        output.append(dict(policy=policy,model=model,**forms,per_form_denominator=300,
                           complete_triplets=sum(all(map(fulfilled,rs))for rs in rounds.values()),
                           triplets=300,
                           sustained_scenarios=sum(all(map(fulfilled,rs))for rs in scenarios.values()),
                           scenarios=60,
                           sustained_orders=sum(all(map(fulfilled,rs))for rs in orders.values()),
                           orders=180))
    return output


def main(root):
    sources = {}
    def source(rel):
        p = root / rel; sources[rel] = sha(p); return p
    def load(rel):return json.loads(source(rel).read_text())
    with source('reports/analisis_final_20261109/resultados_semanticos_por_intento.csv').open(encoding='utf-8-sig')as f:
        selected = list(csv.DictReader(f))
    cases = {r['id']:r for r in map(json.loads,source('data/final_v1_20261108/indice_casos.jsonl').read_text().splitlines())}
    metrics = load('reports/analisis_final_20261109/metricas.json')
    selection = load('reports/analisis_final_20261109/seleccion_resultados_vigentes.json')
    training = load('reports/reporte_tesis_20261112/evidencia_entrenamiento.json')
    with source('reports/analisis_final_20261109/gpt_perfil_por_respuesta.csv').open(encoding='utf-8-sig')as f:
        token_rows = list(csv.DictReader(f))
    assert len(selected)==4500 and len({r['run_id']for r in selected})==4500
    assert len(cases)==300 and Counter(r['model']for r in selected)==dict.fromkeys(MODELS,1500)
    assert selection['recovered_run_ids']==[]
    assert selection['gpt_prompt_version']=='1.9-trash-destinations'
    assert selection['manual_output_correction']['affected_records']==0
    # La selección vigente conserva las inferencias originales de v1.9.
    campaign = source('reports/promt 1.9/resultados.jsonl')
    original = [json.loads(line) for line in campaign.read_text().splitlines() if line.strip()]
    assert len(original)==1500
    assert all(r['attempt']==1 and r['execution_status']=='completed' for r in original)
    assert {r['run_id'] for r in original}=={r['run_id'] for r in selected if r['model']=='gpt_direct'}
    source('reports/promt 1.9/manifest.json')
    source('reports/revision_semantica_gpt_v19_20261126/dictamenes_vigentes.csv')
    source('reports/revision_semantica_gpt_v19_20261126/cierre_semantico_20261126.json')
    all_rates = rates(selected,'primer_intento')
    all_intervals = intervals(selected,cases,'primer_intento')
    all_robustness = robustness(selected,cases,'primer_intento')
    # Los intervalos recalculados deben reproducir la fuente por escenario.
    with source('reports/analisis_final_20261109/diferencias_semanticas_emparejadas.csv').open(encoding='utf-8-sig')as f:
        frozen = list(csv.DictReader(f))
    for row in all_intervals:
        if row['cluster']!='scenario_id':continue
        old = next(r for r in frozen if all(r[k]==row[k]for k in ['block','cluster','model_a','model_b']))
        for k in ['difference_pp','ci95_low_pp','ci95_high_pp']:
            assert np.isclose(row[k],float(old[k]))
    consistency = []
    for model in MODELS:
        cs = [r for r in metrics['consistency']if r['model']==model]
        consistency.append(dict(model=model,orders=len(cs),
            response_variation=sum(r['response_variants']>1 for r in cs),
            five_plans=sum(r['all_five_are_plans']for r in cs),
            literal_variation=sum(r['varying_plan_among_five_plans']for r in cs),
            operational_variation=sum(r['varying_operational_among_five_plans']for r in cs)))
    tokens = {k:sum(int(r[k])for r in token_rows)for k in
              ['input_tokens_known','output_tokens_known','cached_input_tokens_known']}
    result = dict(policy='Primeros intentos Qwen originales y campaña GPT v1.9 sin correcciones ni recuperaciones.',
                  selected_results=4500,first_attempts=4500,
                  rates=all_rates,intervals=all_intervals,robustness=all_robustness,
                  consistency_selected=consistency,training=training,tokens_selected=tokens,
                  goal_comparison_selected=metrics['valid_plan_goals']['summary'],
                  resources_selected=metrics['resources'])
    (HERE/'resumen.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
    save_csv('cumplimiento.csv',all_rates);save_csv('intervalos.csv',all_intervals)
    save_csv('robustez.csv',all_robustness)
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'pdf.fonttype':42,'svg.fonttype':'none'})
    fig, ax = plt.subplots(figsize=(8.7,4.2));x=np.arange(3);width=.24
    for i,(model,label,color) in enumerate(zip(MODELS,LABELS,COLORS)):
        values=[next(r['percentage']for r in all_rates if r['policy']=='primer_intento'and r['model']==model and r['block']==b)for b in BLOCKS]
        bars=ax.bar(x+(i-1)*width,values,width,label=label,color=color)
        ax.bar_label(bars,labels=[str(Decimal(str(v)).quantize(Decimal('0.1'),rounding=ROUND_HALF_UP)).replace('.',',')+' %'for v in values],fontsize=9,padding=3)
    ax.set_xticks(x,['Principal\n900 intentos por sistema','Composición\n200 intentos por sistema','Límites: tarea evaluable\n160 intentos por sistema'])
    ax.set_ylabel('Cumplimiento simbólico completo (%)');ax.set_ylim(0,119)
    ax.set_yticks(np.arange(0,101,20));ax.spines[['top','right']].set_visible(False)
    ax.grid(axis='y',alpha=.2);ax.set_axisbelow(True)
    ax.legend(loc='upper center',bbox_to_anchor=(.5,1.12),ncol=3,frameon=False)
    fig.tight_layout()
    for ext in ['pdf','svg']:fig.savefig(FIG/f'cumplimiento_primer_intento_cap7.{ext}',bbox_inches='tight')
    fig.savefig('/tmp/cumplimiento_primer_intento_cap7.png',dpi=150,bbox_inches='tight');plt.close(fig)
    for src,dest in [('01_respuestas_por_bloque.pdf','respuestas_por_bloque_cap7.pdf'),
                     ('06_latencia_planes.pdf','latencia_planes_cap7.pdf')]:
        shutil.copyfile(source('reports/reporte_tesis_20261112/figuras/'+src),FIG/dest)
    (HERE/'manifest_fuentes.json').write_text(json.dumps(dict(
        sources=sources,outputs={str(p.relative_to(HERE.parent)):sha(p)for p in
            [HERE/'resumen.json',HERE/'cumplimiento.csv',HERE/'intervalos.csv',HERE/'robustez.csv',
             FIG/'cumplimiento_primer_intento_cap7.pdf',FIG/'respuestas_por_bloque_cap7.pdf',FIG/'latencia_planes_cap7.pdf']},
        original_sources_unchanged=all(sha(root/rel)==digest for rel,digest in sources.items())),indent=2)+'\n')
    print(json.dumps(dict(rates=all_rates,robustness=all_robustness,
                         main_intervals=[r for r in all_intervals if r['block']=='principal'and r['cluster']=='scenario_id'],
                         tokens=tokens),ensure_ascii=False,indent=2))


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--fuentes',type=Path,default=Path('/home/sergio/Qwen2.5-7B'))
    main(parser.parse_args().fuentes)
