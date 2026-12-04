"""Coteja las tablas de la tesis con sus fuentes, sin modificar resultados."""
import argparse
import hashlib
import json
import re
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

HERE = Path(__file__).resolve().parent
THESIS = HERE.parent


def main(root):
    summary = json.loads((HERE / 'resumen.json').read_text())
    metrics = json.loads((root / 'reports/analisis_final_20261109/metricas.json').read_text())
    tex = (THESIS / 'Ch07_Results.tex').read_text()
    models = ['qwen3b_clips', 'qwen7b_clips', 'gpt_direct']
    checks = []

    def check(name, condition):
        if not condition:
            raise ValueError(f'No coincide: {name}')
        checks.append(name)

    def table(label, skip=1):
        start = tex.index('\\label{' + label + '}')
        body = tex[start:tex.index('\\end{table}', start)].split('\\midrule', 1)[1]
        result = []
        for row in body.split('\\\\'):
            if '&' not in row:
                continue
            values = []
            for cell in row.split('&')[skip:]:
                cell = cell.replace('\\,', '').replace('{,}', ',').replace('{', '').replace('}', '')
                values.extend(float(x.replace(',', '.')) for x in re.findall(r'-?\d+(?:,\d+)?', cell))
            result.append(values)
        return result

    def compare(label, expected, skip=1):
        actual = table(label, skip)
        check(label, len(actual) == len(expected) and all(
            len(a) == len(b) and all(abs(x-y) < 1e-8 for x, y in zip(a, b))
            for a, b in zip(actual, expected)))

    compare('tab:respuestas_cap7', [[r['plans'], r['clarifications'], r['rejections'], r['error']]
            for model in models for r in metrics['summary'] if r['model'] == model and r['block'] == 'all'])
    compare('tab:objetivos_cap7', [[r['goals_match'], r['goals_differ'], r['no_canonical_reference']]
            for r in metrics['valid_plan_goals']['summary'] if r['block'] == 'all'])
    expected = []
    for block in ['principal', 'composition', 'limits']:
        values = []
        for model in models:
            r = next(r for r in summary['rates'] if r['model'] == model and r['block'] == block)
            values.extend([r['fulfilled'], r['attempts'], float(Decimal(str(r['percentage'])).quantize(
                Decimal('.01'), rounding=ROUND_HALF_UP))])
        expected.append(values)
    compare('tab:cumplimiento_cap7', expected)
    compare('tab:intervalos_cap7', [[round(r[k], 2) for k in ['difference_pp', 'ci95_low_pp', 'ci95_high_pp']]
            for r in summary['intervals'] if r['block'] in ['principal', 'composition'] and r['cluster'] == 'scenario_id'], skip=2)
    compare('tab:robustez_cap7', [[r['canonical'], 300, r['lexical'], 300, r['syntactic'], 300,
            r['complete_triplets'], r['triplets'], r['sustained_scenarios'], r['scenarios']] for r in summary['robustness']])
    compare('tab:consistencia_cap7', [[r['response_variation'], 300, r['five_plans'], r['literal_variation'],
            r['five_plans'], r['operational_variation'], r['five_plans']] for r in summary['consistency_selected']])
    categories = ['missing_required_attribute', 'unsupported_argument', 'unsupported_goal', 'invalid_goal_syntax', 'sequence_incoherence']
    compare('tab:errores_cap7', [[next(r['primary_attempts'] for r in metrics['failure_category_counts']
            if r['model'] == model and r['block'] == 'all' and r['category'] == cat) for model in models[:2]]
            for cat in categories] + [[205, 130]])
    expected = []
    for model in models:
        r = next(r for r in metrics['latency'] if r['model'] == model and r['block'] == 'all'
                 and r['stage'] == 'total_ms' and r['selection'] == 'completed')
        p = next(r for r in metrics['latency'] if r['model'] == model and r['block'] == 'all'
                 and r['stage'] == 'total_ms' and r['selection'] == 'completed_plan')
        expected.append([r['n'], round(r['median'], 3), round(r['p95'], 3), round(p['median'], 3)])
    compare('tab:latencia_cap7', expected)
    expected = []
    for model in models:
        values = []
        for scope, metric in [('client', 'rss_peak_sampled_bytes'), ('model_internal', 'rss_peak_sampled_bytes'),
                              ('model_internal', 'gpu_allocated_peak'), ('model_internal', 'gpu_reserved_peak')]:
            r = next(r for r in metrics['resources'] if r['model'] == model and r['scope'] == scope and r['metric'] == metric)
            if r['median'] is not None:
                values.append(round(r['median'], 1))
        expected.append(values)
    compare('tab:recursos_cap7', expected)
    flat = lambda text: text.replace('\\,', '').replace('\\%', '%')
    abstract = flat((THESIS / 'TesisMaestria.tex').read_text())
    for fragment in ['93,89%', '100%', '98,67%', '99%', '75%', '70%', '300 órdenes', 'cinco repeticiones']:
        check('Resumen: ' + fragment, fragment in abstract)
    for key, value in summary['tokens_selected'].items():
        check('Tokens: ' + key, str(value) in flat(tex))
    check('Costos comunicado vigente e históricos', all(v in tex for v in ['10,75', '0,00717', '8,20', '10,45', '29,40']))
    check('Objetivos y recursos conservados', summary['goal_comparison_selected'] == metrics['valid_plan_goals']['summary']
          and summary['resources_selected'] == metrics['resources'])
    manifest = json.loads((HERE / 'manifest_fuentes.json').read_text())
    changed = []
    for rel, old in manifest['sources'].items():
        new = hashlib.sha256((root / rel).read_bytes()).hexdigest()
        if new != old:
            changed.append(dict(source=rel, previous_sha256=old, current_sha256=new))
    for rel, digest in manifest['outputs'].items():
        check('Producto sin cambios: ' + rel, hashlib.sha256((THESIS / rel).read_bytes()).hexdigest() == digest)
    output = dict(estado='verificado', comprobaciones=checks, fuentes=str(root), diferencias_huellas_fuentes=changed,
                  alcance='Cotejo numérico de nueve tablas, cifras del resumen, tokens, costos y productos. La interpretación de discusión y conclusiones requiere revisión editorial adicional.')
    print(json.dumps(output, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fuentes', type=Path, default=Path('/home/sergio/Qwen2.5-7B'))
    main(parser.parse_args().fuentes)
