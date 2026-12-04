"""Genera dos diagramas conceptuales originales en PDF y SVG.

Ejecutar: python3 Figures/generar_figuras_conceptuales_cap2_cap3.py
El ciclo de CLIPS se basa en el Basic Programming Guide 6.4.2,
secciones 5.2, 5.3 y 13.7. Los tres casos de validez son ilustrativos,
no predicciones de un modelo ni trazas de la implementación de Justina.
"""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parent
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 12,
                     'pdf.fonttype': 42, 'svg.fonttype': 'none'})
INK = '#24364B'
DET = '#FFF0C7'
PRODUCT = '#F1F4F7'
CONFIG = '#E8EFEA'
NEURAL = '#DCEBFA'
YES = '#23583C'
NO = '#923B35'


def canvas(size):
    fig, ax = plt.subplots(figsize=size)
    fig.subplots_adjust(left=.015, right=.985, bottom=.015, top=.985)
    ax.set(xlim=(0, 1), ylim=(0, 1))
    ax.axis('off')
    return fig, ax


def box(ax, x, y, w, h, text='', color=PRODUCT, size=12):
    ax.add_patch(FancyBboxPatch(
        (x-w/2, y-h/2), w, h,
        boxstyle='round,pad=0.007,rounding_size=0.012',
        facecolor=color, edgecolor=INK, linewidth=1.05))
    if text:
        ax.text(x, y, text, ha='center', va='center', color=INK,
                fontsize=size, linespacing=1.35)


def arrow(ax, start, end, dashed=False):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle='-|>',
        mutation_scale=14, linewidth=1.2, color=INK,
        linestyle=(0, (4, 3)) if dashed else '-'))


def save(fig, name):
    for ext in ('pdf', 'svg'):
        fig.savefig(ROOT / f'{name}.{ext}', bbox_inches='tight', pad_inches=.10)
    fig.savefig(Path('/tmp') / f'{name}.png', bbox_inches='tight',
                pad_inches=.10, dpi=150)
    plt.close(fig)


def ciclo_clips():
    fig, ax = canvas((8.7, 4.8))
    box(ax, .49, .91, .32, .12, 'Base de reglas\nCondiciones y operaciones', CONFIG, 11.5)
    box(ax, .15, .66, .26, .18, 'Hechos disponibles\nEstado de la\nmemoria de trabajo', PRODUCT)
    box(ax, .49, .66, .27, .18, 'Evaluación de\ncondiciones\nHechos frente a reglas', DET, 11.5)
    box(ax, .84, .66, .27, .18, 'Agenda\nActivaciones de reglas\nordenadas por prioridad', PRODUCT, 11.5)
    box(ax, .84, .29, .27, .20, 'Selección\nPrioridad (salience) y\nestrategia de resolución\nde conflictos', DET, 11)
    box(ax, .49, .29, .27, .20, 'Ejecución\nOperaciones de la\nregla seleccionada', DET, 12)
    box(ax, .15, .29, .26, .20, 'Actualización\nAñadir, modificar\no retirar hechos', PRODUCT, 12)
    arrow(ax, (.29, .66), (.345, .66))
    arrow(ax, (.635, .66), (.695, .66))
    arrow(ax, (.84, .56), (.84, .40))
    arrow(ax, (.695, .29), (.635, .29))
    arrow(ax, (.345, .29), (.29, .29))
    arrow(ax, (.15, .40), (.15, .56))
    arrow(ax, (.49, .84), (.49, .76), dashed=True)
    ax.text(.5, .07, 'El ciclo continúa mientras haya activaciones disponibles y no se detenga la ejecución.',
            ha='center', va='center', fontsize=10.5, color=INK)
    ax.text(.5, .015, 'El esquema resume el motor de reglas; no representa por sí mismo un planificador robótico.',
            ha='center', va='center', fontsize=10.3, color=INK)
    save(fig, 'ciclo_produccion_clips_cap2')


def casos_validez():
    fig, ax = canvas((8.7, 7.5))
    box(ax, .5, .94, .95, .085,
        'Orden común: “Go to the kitchen and find an apple.”', PRODUCT, 13)
    ax.text(.5, .855, 'Contexto: inicio fuera de la cocina; la búsqueda debe realizarse allí.',
            ha='center', va='center', fontsize=11.2, color=INK)
    ax.text(.185, .785, r'Objetivos interpretados $G_{\mathrm{pred}}$',
            ha='center', va='center', fontsize=11.5, color=INK)
    ax.text(.525, .785, 'Acciones de tarea del plan $P$',
            ha='center', va='center', fontsize=11.5, color=INK)
    ax.text(.86, .785, 'Evaluación', ha='center', va='center',
            fontsize=11.5, color=INK)
    cases = [
        ('1. Objetivos incompletos; plan coherente con ellos',
         .74, .635, 'go(kitchen)', 'Ir a la cocina.', (False, True, False)),
        ('2. Interpretación correcta; plan incompleto',
         .51, .405, 'go(kitchen)\nfind(apple, kind=object)', 'Ir a la cocina.\nSe omite la búsqueda.', (True, False, False)),
        ('3. Interpretación y plan correctos para la tarea',
         .28, .175, 'go(kitchen)\nfind(apple, kind=object)', 'Ir a la cocina.\nBuscar una manzana allí.', (True, True, True)),
    ]
    for title, title_y, y, goals, plan, verdicts in cases:
        ax.text(.03, title_y, title, ha='left', va='center',
                fontsize=11.8, weight='bold', color=INK)
        box(ax, .185, y, .31, .13, goals, NEURAL, 10.8)
        box(ax, .525, y, .31, .13, plan, PRODUCT, 11.3)
        box(ax, .86, y, .23, .15, color='white')
        for offset, label, valid in zip((.042, 0, -.042),
                ('Fidelidad', 'Coherencia', 'Cumplimiento'), verdicts):
            ax.text(.756, y+offset, f'{label}: {"sí" if valid else "no"}',
                    ha='left', va='center', fontsize=10.9,
                    color=YES if valid else NO)
    ax.text(.5, .045, 'Casos conceptuales: las acciones se muestran de forma esquemática.',
            ha='center', va='center', fontsize=10.5, color=INK)
    ax.text(.5, .012, 'Se omiten anuncios, retorno y cierre, supuestos satisfechos por igual en los tres casos.',
            ha='center', va='center', fontsize=10.1, color=INK)
    save(fig, 'casos_fidelidad_coherencia_cumplimiento_cap3')


if __name__ == '__main__':
    ciclo_clips()
    casos_validez()
