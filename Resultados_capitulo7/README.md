# Datos derivados del capítulo 7

Este directorio permite reproducir las tasas, los intervalos y la robustez usados en [el capítulo 7](../Ch07_Results.tex), sin consultar modelos ni alterar los registros originales.

```bash
python3 Resultados_capitulo7/generar_resultados.py --fuentes /home/sergio/Qwen2.5-7B
```

Se requieren `numpy` y `matplotlib`. La fuente es el consolidado de noviembre de 2026 del repositorio experimental. [El manifiesto](manifest_fuentes.json) identifica los archivos leídos mediante SHA-256 y verifica que sus huellas permanecen iguales tras el cálculo.

- [Cumplimiento](cumplimiento.csv): tasas por bloque para primeros intentos Qwen y GPT v1.9.
- [Intervalos](intervalos.csv): diferencias emparejadas, 10 000 remuestreos, semilla 20261109; agrupamiento por escenario y sensibilidad por intención o familia. Se omiten agrupamientos con una sola familia.
- [Robustez](robustez.csv): cumplimiento por formulación, tripletas completas, escenarios 15/15 y órdenes 5/5 del principal.
- [Resumen](resumen.json): métricas derivadas y valores de consulta del reporte fuente para objetivos, recursos y consistencia.

La selección conserva los 3 000 primeros intentos Qwen originales y las 1 500 inferencias originales GPT de la campaña del 25 de noviembre con prompt `1.9-trash-destinations`. El programa comprueba los identificadores, el primer intento y la terminación de las consultas GPT. Las campañas GPT anteriores y sus recuperaciones o ediciones de objetivos quedan excluidas. No se imputan firmas humanas ni se realizan nuevas revisiones semánticas al generar estos archivos.

Los intervalos recalculados por escenario reproducen el CSV fuente. La interpretación utiliza objetivos originales de GPT v1.9; el diagnóstico de objetivos se restringe a los 1 206 planes con contrato válido, distinguiéndolos de los 1 207 planes producidos. Los dictámenes proceden del cierre asistido del 26 de noviembre y mantienen las limitaciones de revisión descritas en la tesis. Consistencia, latencia y figuras corresponden a la misma selección final sin recuperaciones.

La figura de cumplimiento se genera con primeros intentos. Las figuras de tipos de respuesta y latencia son copias de los PDF del reporte de tesis; sus fuentes quedan identificadas en el manifiesto. Los resultados no implican ejecución física.
