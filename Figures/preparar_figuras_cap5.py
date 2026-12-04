"""Prepara la gráfica del artículo y el esquema de despliegue del capítulo 5.

La gráfica conserva el PDF vectorial original: se reubica la etiqueta de 7B y se añaden líneas a ambos marcadores.
Requiere matplotlib y pymupdf (para la corrección del PDF).
Ejemplo: PYTHONPATH=/tmp/tesis_pdf_tools python3 Figures/preparar_figuras_cap5.py
"""
from pathlib import Path
import argparse
import hashlib
import json
import matplotlib.font_manager as fm
from generar_figuras_conceptuales_cap2_cap3 import (
    canvas, box, arrow, save, INK, DET, PRODUCT, CONFIG, NEURAL,
)

HERE = Path(__file__).resolve().parent


def corregir_grafica(source):
    import pymupdf
    output = HERE / 'entrenamiento_comparado_es.pdf'
    assert source.resolve() != output.resolve()
    with pymupdf.open(source) as doc:
        page = doc[0]
        spans = [s for b in page.get_text('dict')['blocks']
                 for line in b.get('lines', []) for s in line['spans']
                 if s['text'] == '7B: 5,000']
        if len(spans) != 1:
            raise ValueError('No se encontró una etiqueta única 7B: 5,000')
        span = spans[0]
        # Borrar solo el texto, conservando trazos, cuadrícula y transparencia.
        page.add_redact_annot(pymupdf.Rect(span['bbox']), fill=False)
        page.apply_redactions(images=0, graphics=0, text=0)
        color = tuple(((span['color'] >> shift) & 255) / 255
                      for shift in (16, 8, 0))
        page.insert_font(fontname='etiqueta', fontfile=fm.findfont('DejaVu Sans'))
        page.insert_text((610, 45), span['text'], fontsize=span['size'],
                         fontname='etiqueta', color=color)
        page.draw_line((608, 49), (590, 64), color=color, width=.65)
        blue = [s for b in page.get_text('dict')['blocks']
                for line in b.get('lines', []) for s in line['spans']
                if s['text'] == '3B: 7,000']
        if len(blue) != 1:
            raise ValueError('No se encontró una etiqueta única 3B: 7,000')
        blue_color = tuple(((blue[0]['color'] >> shift) & 255) / 255
                           for shift in (16, 8, 0))
        page.draw_line((650, 171), (662, 177), color=blue_color, width=.65)
        doc.save(output, garbage=4, deflate=True)
    with pymupdf.open(output) as check:
        assert len(check[0].search_for('7B: 5,000')) == 1
        check[0].get_pixmap(matrix=pymupdf.Matrix(2, 2)).save(
            '/tmp/entrenamiento_comparado_es_cap5.png')
    (HERE / 'entrenamiento_comparado_es_procedencia.json').write_text(
        json.dumps({'origen': str(source),
                    'sha256_origen': hashlib.sha256(source.read_bytes()).hexdigest(),
                    'cambio': 'Reubicación de 7B: 5,000 y líneas indicadoras de 7B y 3B; curvas sin cambios.',
                    'salida': output.name}, ensure_ascii=False, indent=2) + '\n')


def despliegue():
    fig, ax = canvas((8.7, 7.6))
    # Zona de inferencia: puede compartir equipo con ROS o ser remota.
    box(ax, .5, .89, .94, .17, '', NEURAL)
    ax.text(.5, .946, 'Proceso de inferencia · equipo con GPU (local o remoto)',
            ha='center', va='center', fontsize=11.7, weight='bold', color=INK)
    box(ax, .5, .867, .75, .075,
        'Servidor HTTP · Qwen base + adaptador 3B o 7B', PRODUCT, 11.5)

    box(ax, .5, .405, .96, .735, '', CONFIG)
    ax.text(.5, .75, 'Justina · servicios y tópico bajo /planning',
            ha='center', va='center', fontsize=12.2, weight='bold', color=INK)
    box(ax, .235, .635, .35, .115,
        'Nodo semántico\nServicio Parser · cliente HTTP', PRODUCT, 11)
    box(ax, .235, .405, .35, .135,
        'Cliente coordinador\nqwen_to_plan.py\nLlama servicios y recibe el plan', DET, 10.5)
    box(ax, .735, .635, .35, .115,
        'Adaptador de objetivos\ngoals_to_clips_node', DET, 11)
    box(ax, .735, .405, .35, .135,
        'Nodo CLIPS\nCola y trabajador único\nReglas → plan', DET, 11)
    box(ax, .735, .145, .35, .11,
        'Gestor de instrucciones\nplan_manager_node', PRODUCT, 11)

    # Petición de interpretación y devolución de objetivos al coordinador.
    arrow(ax, (.175, .481), (.175, .57))
    arrow(ax, (.295, .57), (.295, .481))
    ax.text(.105, .525, 'Orden', ha='center', va='center', fontsize=10, color=INK)
    ax.text(.37, .525, 'Objetivos', ha='center', va='center', fontsize=10, color=INK)
    # HTTP solicitud / respuesta.
    arrow(ax, (.19, .70), (.19, .818))
    arrow(ax, (.29, .818), (.29, .70))
    ax.text(.095, .792, 'HTTP', ha='center', va='center', fontsize=10, color=INK)
    ax.text(.365, .792, 'JSON', ha='center', va='center', fontsize=10, color=INK)
    # Coordinador entrega los objetivos al conversor; no hay llamada parser→CLIPS.
    ax.plot([.417, .49, .49], [.445, .445, .635], color=INK, linewidth=1.2)
    arrow(ax, (.49, .635), (.552, .635))
    ax.text(.468, .545, 'JSON de objetivos', rotation=90,
            ha='center', va='center', fontsize=9.8, color=INK)
    arrow(ax, (.735, .57), (.735, .481))
    ax.text(.735, .525, 'Hechos + inicio', ha='center', va='center', fontsize=10,
            color=INK, bbox=dict(facecolor=CONFIG, edgecolor='none', pad=1))
    # La misma publicación la observan el cliente y el gestor.
    arrow(ax, (.552, .365), (.417, .365))
    ax.text(.484, .335, 'Plan', ha='center', va='center', fontsize=10, color=INK)
    arrow(ax, (.735, .33), (.735, .209))
    ax.text(.735, .27, '/planning/clips/results', ha='center', va='center',
            fontsize=10.5, color=INK,
            bbox=dict(facecolor=CONFIG, edgecolor='none', pad=1))
    ax.text(.235, .19, 'Inicio del gestor por separado\ncon remapeos de nombres.\nCada petición obtiene una instrucción.',
            ha='center', va='center', fontsize=10.5, color=INK, linespacing=1.4)
    ax.text(.5, .012, 'La entrega de instrucciones no confirma su ejecución física.',
            ha='center', va='center', fontsize=11, color=INK)
    save(fig, 'despliegue_integracion_cap5')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--origen', type=Path, default=Path(
        '/home/sergio/Articulo Espanol/figures/entrenamiento_comparado_es.pdf'))
    args = parser.parse_args()
    corregir_grafica(args.origen)
    despliegue()
