# Tesis de maestría — versión final 1

**Estado:** versión final 1 del contenido, preparada para revisión de jueces.
Los elementos institucionales se completarán después de esa revisión.

El documento es [TesisMaestria.pdf](./TesisMaestria.pdf). La versión del
documento y sus fuentes se identifica en [VERSION_FINAL_1.json](./VERSION_FINAL_1.json).
El commit de referencia es `d8127f9` (`final v1`). La limpieza posterior
organiza el repositorio y sus herramientas sin cambiar el contenido de la tesis.

## Compilación

Desde esta carpeta, con una distribución TeX que incluya los paquetes utilizados:

```bash
latexmk -pdf -interaction=nonstopmode -halt-on-error TesisMaestria.tex
```

Para retirar los archivos auxiliares sin borrar el PDF:

```bash
latexmk -c TesisMaestria.tex
```

## Organización

- [TesisMaestria.tex](./TesisMaestria.tex): documento principal y resumen.
- Los archivos `Ch01_Introduction.tex` a `Ch09_Conclusions.tex`: nueve capítulos.
- [Appendix_Operation.tex](./Appendix_Operation.tex): operación, procedencia y reproducibilidad.
- [referencias.bib](./referencias.bib): bibliografía.
- [Figures/](./Figures/): figuras utilizadas, fuentes editables, programas y registros de generación.
- [Resultados_capitulo7/](./Resultados_capitulo7/README.md): cálculo y comprobación de resultados.
- [Revision_dictamenes/](./Revision_dictamenes/README.md): registros de revisión, incluida la muestra personal.
- [Auditoria_capitulo4/](./Auditoria_capitulo4/): auditoría del corpus y notas de procedencia históricas.
- [Revision_implementacion_cap3/](./Revision_implementacion_cap3/): comprobaciones documentales de implementación.
- [Lector_tesis/](./Lector_tesis/README.md): lector de PDF con voz y precarga de audio.
- [PortadaTesis.pdf](./PortadaTesis.pdf): material institucional conservado para la preparación de entrega.

## Material experimental complementario

El repositorio experimental local es `../Qwen2.5-7B/`. Sus campañas y pesos
no se duplican aquí. El material de entrega está descrito en el apéndice y en
`../Qwen2.5-7B/reproducibilidad/README.md`.

El análisis de solapamiento se conserva en
`../Qwen2.5-7B/reports/analisis_solapamiento_tesis/`. Para recalcularlo desde
la raíz del repositorio experimental:

```bash
python3 reports/analisis_solapamiento_tesis/analizar.py
```

## Lector

```bash
python3 Lector_tesis/control.py iniciar
python3 Lector_tesis/control.py estado
python3 Lector_tesis/control.py detener
```

Abrir <http://127.0.0.1:8765>. El HTML del lector y sus cachés se regeneran;
el avance y los audios se conservan fuera del control de versiones.

## Limpieza de la versión final 1

Se retiraron archivos de compilación y cachés de Python. Las figuras
reemplazadas, notas antiguas y utilidades de lectura anteriores se guardaron
en un respaldo fuera de este repositorio. Las fuentes de la tesis, figuras
activas, resultados, registros de revisión y portada institucional se conservaron.
El historial de Git permanece intacto.
