"""Diagramas vectoriales de la metodología; ejecutar con python3.

Representan el procedimiento y la función de los datos, no resultados nuevos.
La comprobación con CLIPS se limita al subconjunto configurado; su cobertura
requiere registros. La partición común de ambos entrenamientos no se certifica
mediante este esquema. La consolidación identifica las revisiones de campaña.
"""
from generar_figuras_conceptuales_cap2_cap3 import (
    canvas, box, arrow, save, INK, DET, PRODUCT, CONFIG, NEURAL,
)


def construccion_dataset():
    fig, ax = canvas((8.7, 7.2))
    box(ax, .35, .925, .54, .105,
        'Fuentes del dominio\nCatálogos y estructuras de tareas GPSR', CONFIG, 12)
    box(ax, .35, .755, .54, .13,
        'Selección y contexto compartido\nCategoría, familia, firma y entidades\nSelección según cuotas de balance', DET, 12)
    box(ax, .35, .555, .54, .15,
        'Construcción de una propuesta\nOrden $x$ + objetivos $G_{\\mathrm{etq}}$\nMetadatos de procedencia', PRODUCT, 12)
    box(ax, .35, .34, .54, .15,
        'Aceptación de la muestra\nValidación de objetivos y unicidad textual\nReintentos si la propuesta se rechaza', DET, 11.7)
    box(ax, .35, .135, .54, .12,
        'Conjunto de datos: 40 000 muestras\nCuotas y redistribución ante saturación\nPersistencia de órdenes, objetivos y metadatos', PRODUCT, 11)
    for y1, y2 in ((.865, .83), (.682, .637), (.473, .422), (.258, .202)):
        arrow(ax, (.35, y1), (.35, y2))
    # El retorno se limita a la generación, antes de escribir el conjunto.
    for a, b in [((.072, .34), (.025, .34)), ((.025, .34), (.025, .755))]:
        ax.plot([a[0], b[0]], [a[1], b[1]], color=INK,
                linewidth=1.1, linestyle=(0, (4, 3)))
    arrow(ax, (.025, .755), (.072, .755), dashed=True)
    ax.text(.012, .55, 'Nuevo intento', rotation=90, ha='center',
            va='center', fontsize=10.5, color=INK)
    box(ax, .825, .34, .27, .20,
        'Comprobación\nde expansión CLIPS\nSubconjunto de secuencias\nsegún configuración', DET, 10.8)
    arrow(ax, (.628, .34), (.683, .34), dashed=True)
    ax.text(.825, .53, 'Revisión adicional', ha='center', va='center',
            fontsize=11.2, color=INK)
    ax.text(.825, .17, 'Cobertura efectiva:\nsegún el reporte\nde validación', ha='center',
            va='center', fontsize=10.5, color=INK, linespacing=1.3)
    ax.text(.5, .015, 'La expansión comprobada en un subconjunto no acredita la fidelidad de todas las etiquetas.',
            ha='center', va='center', fontsize=10.2, color=INK)
    save(fig, 'construccion_dataset_cap4')


def separacion_conjuntos():
    fig, ax = canvas((8.7, 7.0))
    ax.text(.03, .965, '1. Corpus de ajuste', fontsize=13,
            color=INK, weight='bold', va='center')
    box(ax, .5, .875, .62, .09, '40 000 muestras con etiquetas semánticas', PRODUCT, 12)
    box(ax, .255, .70, .43, .13,
        'Entrenamiento: 36 000\nAjustar los adaptadores QLoRA', NEURAL, 12)
    box(ax, .745, .70, .43, .13,
        'Validación: 4 000\nSeleccionar el checkpoint por pérdida', CONFIG, 11.4)
    ax.plot([.5, .5], [.823, .795], color=INK, linewidth=1.2)
    ax.plot([.255, .745], [.795, .795], color=INK, linewidth=1.2)
    arrow(ax, (.255, .795), (.255, .773))
    arrow(ax, (.745, .795), (.745, .773))
    ax.text(.03, .565, '2. Pruebas de desarrollo', fontsize=13,
            color=INK, weight='bold', va='center')
    box(ax, .255, .465, .43, .13,
        'Comprobaciones funcionales y piloto\nCasos utilizados durante el desarrollo', PRODUCT, 11.1)
    box(ax, .745, .465, .43, .13,
        'Diagnóstico y correcciones\nModelos, reglas, adaptador y prompt', DET, 11.4)
    arrow(ax, (.478, .465), (.522, .465))
    ax.plot([.03, .97], [.35, .35], color=INK, linewidth=1.1,
            linestyle=(0, (4, 3)))
    ax.text(.5, .325, 'Versiones de campaña y revisiones documentadas',
            fontsize=11.5, color=INK, ha='center', va='center',
            bbox=dict(facecolor='white', edgecolor='none', pad=2))
    ax.text(.03, .255, '3. Evaluación final y consolidación', fontsize=13,
            color=INK, weight='bold', va='center')
    box(ax, .255, .145, .43, .14,
        '300 órdenes en cuatro bloques\nReferencias y criterios identificados\nRevisiones con procedencia conservada', CONFIG, 10.9)
    box(ax, .745, .145, .43, .14,
        'Tres configuraciones · cinco repeticiones\nPrimeros intentos y recuperación aparte\nAnálisis por bloque y escenario', PRODUCT, 10.9)
    arrow(ax, (.478, .145), (.522, .145))
    ax.text(.5, .015, 'La consolidación distingue las revisiones posteriores a observar salidas.',
            ha='center', va='center', fontsize=10.4, color=INK)
    save(fig, 'separacion_conjuntos_cap4')


if __name__ == '__main__':
    construccion_dataset()
    separacion_conjuntos()
