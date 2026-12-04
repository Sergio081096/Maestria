#!/usr/bin/env python3
"""Valida y resume una revisión personal sin modificar el experimento."""
import argparse
import csv
import hashlib
import json
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent

def validate(sample_path, record_path):
    sample = json.loads(sample_path.read_text())
    record = json.loads(record_path.read_text())
    fingerprint = hashlib.sha256(sample_path.read_bytes()).hexdigest()
    if record.get('schema') != sample['schema'] or record.get('sample_sha256') != fingerprint:
        raise ValueError('El registro no corresponde a esta muestra.')
    decisions = record.get('decisions')
    if not isinstance(decisions, dict):
        raise ValueError('Formato de decisiones inválido.')
    cases = {c['run_id']: c for c in sample['cases']}
    output = []
    for run, d in decisions.items():
        if run not in cases or not isinstance(d, dict):
            raise ValueError('Ejecución desconocida o decisión inválida.')
        c = cases[run]
        allowed = {'cumple', 'incumple', 'no_determinable'} if c['kind'] == 'plan' else {'adecuada', 'inadecuada', 'no_determinable'}
        if d.get('case_id') != c['case_id']:
            raise ValueError('No coincide el caso.')
        for item in [d, d.get('first_decision', {})]:
            if item.get('decision') not in allowed:
                raise ValueError('Dictamen inválido.')
            if not all(isinstance(item.get(k), str) and item[k].strip() for k in ['notes', 'reviewer', 'reviewed_at']):
                raise ValueError('Faltan motivo, nombre o fecha.')
            date = datetime.fromisoformat(item['reviewed_at'].replace('Z', '+00:00'))
            if date.tzinfo is None:
                raise ValueError('La fecha debe incluir zona horaria.')
        first = d['first_decision']
        output.append({
            'run_id': run, 'case_id': c['case_id'], 'group_id': c['group_id'],
            'model': c['model'], 'block': c['block'], 'repetition': c['repetition'],
            'previous': c['previous'], 'decision': d['decision'],
            'comparison': 'pendiente' if d['decision'] == 'no_determinable' else ('coincide' if d['decision'] == c['previous'] else 'discrepa'),
            'reviewer': d['reviewer'], 'reviewed_at': d['reviewed_at'], 'notes': d['notes'],
            'first_decision': first['decision'], 'first_notes': first['notes'],
            'first_reviewed_at': first['reviewed_at'], 'first_reviewer': first['reviewer'],
        })
    # Comprueba que las fuentes actuales siguen siendo las que recibió el revisor.
    for source in sample['sources'].values():
        p = Path(source['path'])
        if not p.exists() or hashlib.sha256(p.read_bytes()).hexdigest() != source['sha256']:
            raise ValueError(f'Fuente ausente o modificada: {p}')
    return sample, output

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('registro', type=Path)
    parser.add_argument('--salida', required=True, type=Path, help='Directorio nuevo para conservar el registro y su resumen.')
    parser.add_argument('--ignorar-motivos', action='store_true', help='Conserva las notas solo en el original; las excluye de la comparación y del CSV.')
    args = parser.parse_args()
    try:
        sample, rows = validate(HERE / 'muestra.json', args.registro)
        if args.ignorar_motivos:
            for row in rows:
                row.pop('notes')
                row.pop('first_notes')
        if args.salida.exists():
            raise ValueError('La salida ya existe; elige otro directorio.')
        args.salida.mkdir(parents=True)
        (args.salida / 'registro_original.json').write_bytes(args.registro.read_bytes())
        if rows:
            with (args.salida / 'decisiones.csv').open('w', newline='', encoding='utf-8-sig') as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
        summary = {
            'total_muestra': len(sample['cases']), 'revisadas': len(rows),
            'sin_revisar': len(sample['cases']) - len(rows),
            'coinciden': sum(r['comparison'] == 'coincide' for r in rows),
            'discrepan': sum(r['comparison'] == 'discrepa' for r in rows),
            'no_determinables': sum(r['comparison'] == 'pendiente' for r in rows),
            'primera_valoracion_coincide': sum(r['first_decision'] == r['previous'] for r in rows),
            'alcance': sample['scope'],
            'estado': 'Muestra pendiente de completar o resolver' if len(rows) != 24 or any(r['comparison'] != 'coincide' for r in rows) else 'Muestra revisada sin discrepancias registradas; documentar alcance en metodología',
            'registro_sha256': hashlib.sha256(args.registro.read_bytes()).hexdigest(),
            'tratamiento_motivos': 'Excluidos de la comparación y del CSV por indicación del autor; conservados sin interpretar en el registro original.' if args.ignorar_motivos else 'Conservados en el CSV; la comparación utiliza únicamente las decisiones.',
        }
        (args.salida / 'resumen.json').write_text(json.dumps(summary, ensure_ascii=False, indent=2) + '\n')
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    except (ValueError, KeyError, TypeError) as e:
        parser.error(str(e))

if __name__ == '__main__':
    main()
