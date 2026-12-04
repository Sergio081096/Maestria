"""Genera el recorrido de evaluación del capítulo 6 en PDF y SVG.

Ejecutar desde la raíz: python3 Figures/generar_figura_evaluacion_cap6.py
La figura resume criterios de evaluación; no muestra resultados experimentales.
"""
from generar_figuras_conceptuales_cap2_cap3 import (
    canvas, box, arrow, save, INK, DET, PRODUCT, CONFIG, NEURAL,
)


def generar():
    fig, ax = canvas((9.4, 7.5))
    box(ax, .5, .94, .70, .075,
        'Orden y ficha de evaluación\nContexto, requisitos y respuestas admisibles', CONFIG, 11.5)
    box(ax, .5, .815, .70, .085,
        'Ejecución de la configuración\nPrimer intento registrado, incluida cualquier incidencia', NEURAL, 11.5)
    arrow(ax, (.5, .895), (.5, .865))
    box(ax, .5, .68, .70, .09,
        'Comprobación técnica, de formato y de contrato\nLa aceptación formal no acredita cumplimiento', DET, 11.5)
    arrow(ax, (.5, .765), (.5, .733))

    # Tres recorridos: todos conservan su registro y su categoría.
    for x in (.17, .5, .83):
        arrow(ax, (x, .628), (x, .525))
    for x, label in ((.17, 'Fallo o salida inválida'),
                     (.5, 'Plan formalmente válido'), (.83, 'Respuesta sin plan')):
        ax.text(x, .575, label, ha='center', va='center',
                fontsize=10.4, color=INK,
                bbox=dict(facecolor='white', edgecolor='none', pad=2))

    box(ax, .17, .42, .285, .19,
        'Diagnóstico del fallo\nError de contrato,\ntransporte o tiempo agotado\nSe conserva su causa', PRODUCT, 10.8)
    box(ax, .5, .42, .285, .19,
        'Revisión del plan\nSubtareas y restricciones\nArgumentos y referentes\nDependencias', CONFIG, 10.8)
    box(ax, .83, .42, .285, .19,
        'Revisión de respuesta\nRechazo: adecuación\nAclaración: se registra\nDiálogo fuera de alcance', PRODUCT, 10.8)

    for x in (.17, .5, .83):
        arrow(ax, (x, .317), (x, .247))
    box(ax, .5, .135, .945, .20,
        'Registro de dictámenes y cálculo de métricas\n'
        'En una tarea que exige plan, solo el cumplimiento completo cuenta como éxito.\n'
        'Errores, tiempos agotados y respuestas sin cumplimiento permanecen en el denominador.\n'
        'La recuperación se informa aparte del primer intento.', DET, 11)
    save(fig, 'recorrido_evaluacion_cap6')


if __name__ == '__main__':
    generar()
