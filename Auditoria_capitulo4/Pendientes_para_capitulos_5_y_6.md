# Evidencia recuperada y pendientes para los capítulos 5 y 6

Auditoría del capítulo 4 realizada el 4 de noviembre de 2026. Este documento es una nota de trabajo externa a la tesis; no se incorpora mediante LaTeX. Centraliza los pendientes históricos y los detalles técnicos retirados del capítulo 4 para ubicarlos después en implementación, experimentación o limitaciones, según corresponda.

## Alcance de la auditoría del 4 de noviembre de 2026

Se ejecutó [auditar.py](./auditar.py), con resultados en [resultados_auditoria.json](./resultados_auditoria.json). No se entrenaron modelos, no se ejecutaron inferencias neuronales, no se llamó a GPT y no se modificaron el corpus, el código del repositorio de entrenamiento ni las campañas archivadas. Se analizaron las etiquetas existentes y se realizaron comprobaciones de expansión con CLIPS.

- Corpus actual: 40 000 filas, 20 000 `people` y 20 000 `objects`.
- SHA-256 del corpus: `0695f400370b93abbe97fc403a2acaa9f2d6bc8241667788bd466c6ad7c1c406`.
- Familias: 29. Se observaron tres variantes superficiales por familia; el código contiene 87 variantes y la comprobación de campos de plantilla no detectó incidencias.
- Duplicados por minúsculas y espacios normalizados: 0.
- Validación programada de objetivos: 40 000 válidas; 0 inválidas.
- CLIPS: primeras 200 secuencias válidas en orden de lectura; 200 terminaron conforme al validador, con cobertura de 25 familias. Es una selección no aleatoria.
- Las cifras anteriores describen esta auditoría actual. No certifican la cobertura de una validación realizada antes de entrenar ni la fidelidad semántica de cada par orden–etiqueta.
- Las huellas del corpus, fuentes de código, catálogos y reglas utilizados figuran en el JSON. La comprobación de expansión usa la conversión del validador del dataset: no equivale a ejecutar la cadena de inferencia ni al diagnóstico del adaptador de producción.

## Actualización de estado — 5 de noviembre de 2026

Se contrastó esta lista con el [capítulo 5 actualizado](../Ch05_Implementation.tex), el [capítulo 6 actual](../Ch06_Scenery.tex), los resultados de la auditoría y el [protocolo final propuesto](../../Qwen2.5-7B/docs/experiment/Protocolo_experimento_final_tesis.md). Esta actualización registra lo incorporado y lo que falta. Comprende las aclaraciones del capítulo 5 y la redacción del diseño experimental del capítulo 6; no se ejecutan entrenamientos, inferencias o campañas.

**Balance del capítulo 5:** 12 de 12 temas cerrados documentalmente —9 incorporados y 3 documentados con una limitación histórica explícita—. Se incorporaron las tres aclaraciones restantes sobre catálogos, conteo por vestimenta y origen del generador. Cerrar documentalmente una carencia no significa recuperar el registro ausente ni corregir la implementación. El capítulo 6 todavía requiere revisión: las propuestas externas no se consideran incorporadas ni aprobadas automáticamente.

Estados utilizados:

- **Incorporado:** el capítulo ya contiene la información necesaria para ese punto.
- **Documentado con limitación:** el capítulo describe lo comprobado y el límite de la evidencia; la documentación queda cerrada con ese alcance.
- **Parcial:** existe contenido, pero falta una parte concreta.
- **Pendiente:** falta incorporarlo al capítulo o cerrar la decisión experimental indicada.

## Capítulo 5: datos, entrenamiento e implementación

Los apartados citados corresponden a la organización actual del [capítulo 5](../Ch05_Implementation.tex).

| Tema | Estado | Evidencia incorporada y ubicación | Qué falta o cuál es el alcance del cierre |
|---|---|---|---|
| Corpus compartido | **Incorporado** | «Corpus de entrenamiento» y «Identidad de modelos, datos y recursos» explican la declaración del investigador, las 40 000 filas comunes a ambos ajustes y la huella actual. Fuentes: [declaración](../../Qwen2.5-7B/reports/auditoria_cobertura_20261018/declaracion_investigador.json) y [procedencia](../../Qwen2.5-7B/reports/auditoria_cobertura_20261018/PROCEDENCIA.md). | No se requiere otra confirmación del corpus compartido. La huella actual se distingue de un registro tomado durante cada entrenamiento. |
| Partición del corpus | **Incorporado** | «Corpus de entrenamiento» describe el procedimiento común de partición aleatoria por filas, fracción de validación 0.1, semilla 42 y tamaños 36 000/4 000. | Cerrado el punto documental. Por decisión del investigador, se omite la discusión sobre índices históricos y se describe el procedimiento utilizado. |
| Entrenamientos | **Incorporado** | «Preparación del modelo», «Configuración QLoRA» e «Hiperparámetros» incluyen ambas bases, formato completion-only y tabla comparativa: lotes 4×2 y 1×8, lote efectivo 8, dos épocas, 9 000 pasos y LoRA 32/64/0.05. Los valores están respaldados por los argumentos y configuraciones inspeccionados en [resultados_auditoria.json](./resultados_auditoria.json). | La información técnica del ajuste está incorporada. Los inventarios de entorno se delimitan según su evidencia; no se extrapolan sin registro a ambos entrenamientos. |
| Checkpoints seleccionados | **Incorporado** | «Selección y conservación del checkpoint» identifica 7000 para 3B y 5000 para 7B, pérdidas, restauración y coincidencia SHA-256 de los pesos exportados. La gráfica comparativa muestra ambos marcadores. | Cerrado para las corridas y artefactos comprobados; no se extiende a corridas anteriores. |
| Modelos base y revisiones | **Documentado con limitación** | «Identidad de modelos, datos y recursos» incluye ambas bases y revisiones observadas en inferencia: 3B `3aab1f1954e9cc14eb9509a215f9e5ca08227a9b`, 7B `d149729398750b98c0af14eb82c78cfe92750796`. Explica `revision: null`. | No se acredita una fijación explícita de esas revisiones durante los entrenamientos. Ese límite ya está declarado; no se presenta como comprobación recuperada. |
| Validación original del corpus | **Documentado con limitación** | «Validadores» fecha la auditoría del 4 de noviembre: 40 000 etiquetas válidas y primeras 200 secuencias aceptadas por CLIPS, en 25 familias. «Identidad de modelos, datos y recursos» declara que no se conservó el reporte original de generación. | La auditoría posterior no sustituye el registro previo al entrenamiento ni las 50 comprobaciones generativas de cada corrida. El capítulo ya expresa esta distinción. |
| Catálogos | **Incorporado** | «Catálogos y CompetitionTemplate» describe las fuentes y añade las advertencias de duplicados `bowl/cup/plate`, capitalización de `Water` y diferencias de nombres entre fuentes, sin presentarlas como errores bloqueantes. | Cerrado el punto documental. Fijar las versiones y el tratamiento de entidades de la campaña final sigue correspondiendo al capítulo 6. |
| Adaptador y reglas | **Incorporado** | «Conversión de objetivos a hechos», «Estado simbólico» y «Reglas de expansión» explican `kind` heurístico, prioridad de calificadores, destinos `to/at/on/in`, reparaciones y límites de alias. «Alcance de las comprobaciones de integración» documenta equivalencia con Justina en 57 secuencias. Fuentes: [provenance.json](../../Qwen2.5-7B/experiments/vendor/provenance.json) e [informe del adaptador](../Revision_implementacion_cap3/INFORME.md). | La conservación general de atributos o identidad no se afirma. La comprobación de equivalencia no es una prueba física ni una garantía para cualquier entrada. |
| Efectos y capacidades | **Incorporado** | El capítulo explica posesión única, precondiciones distintas de entrega y colocación, estado de soportes, seguimiento y aproximación de peso por tamaño. El conteo por vestimenta se incorpora como ejemplo de que una restricción representable necesita funciones capaces de aplicarla; la expansión actual puede generar un conteo general sin ese filtro. | Cerrado el punto documental. Describir estas limitaciones no las corrige ni acredita ejecución física; la evaluación debe juzgar el requisito solicitado. |
| Registro de productos | **Incorporado** | «Inferencia», «Productos y tratamiento de incidencias» y «Tiempos, recursos y conservación de evidencia» distinguen objetivos recibidos y adaptados, cuerpo HTTP y texto neuronal completo. La tabla de productos identifica etapas y finalidad. | Cerrado para la capacidad de registro descrita. No certifica por sí mismo integridad de campañas futuras ni conservación de generaciones completas que el servidor no expone. |
| Esquemas y validadores | **Incorporado** | «Validadores», «Finalización y organización del diálogo» y «Validación determinista» describen controles del esquema, del plan y del cierre. Se distingue aceptación técnica de cumplimiento semántico. | El capítulo no atribuye a JSON Schema ni a `GPSR_DONE` una garantía de corrección de la tarea. |
| Origen del generador | **Documentado con limitación** | «Generador de órdenes» atribuye el origen a RoboCupAtHome/CommandGenerator mediante la cita bibliográfica existente, distingue la adaptación local y declara la procedencia aportada por el investigador. Fuente: [procedencia archivada](../../Qwen2.5-7B/reports/auditoria_cobertura_20261018/PROCEDENCIA.md). | El commit externo histórico no se recuperó. La ausencia se declara y no se atribuyen modificaciones a una revisión externa exacta. |

## Capítulo 6: diseño experimental y criterios de evaluación

**Actualización del 5 de noviembre de 2026:** se redactó el [capítulo 6](../Ch06_Scenery.tex) con sus siete secciones y se actualizó su descripción en el capítulo 1. Los ocho temas de esta lista ya tienen tratamiento documental. La redacción no acredita construcción del conjunto final, aprobación de sus referencias, fijación definitiva de configuraciones ni ejecución de la campaña.

| Tema | Estado documental | Qué se incorporó | Qué falta para cerrar la evaluación final |
|---|---|---|---|
| Pruebas funcionales y piloto | **Incorporado** | Antecedentes realizados: 48 órdenes funcionales separadas del piloto de 60 órdenes, 28 intenciones y cinco repeticiones en tres configuraciones; 900 primeros intentos. Se distinguen 16 tripletas y 12 órdenes diagnósticas. Fuente: [informe consolidado](../../Qwen2.5-7B/reports/comparativo_escenario_20261024/INFORME.md). | Conservar versiones de campañas y dictámenes al presentar resultados históricos. No sumar los conjuntos como diversidad semántica ni atribuirlos a las reglas actuales. Este antecedente no requiere repetir el piloto para redactarlo. |
| Desarrollo y corpus | **Incorporado el antecedente y el procedimiento** | Se describen coincidencias normalizadas de desarrollo y la auditoría por cobertura literal, normalizada y estructural. Se distinguen versiones de las auditorías. Fuente: [informes de coincidencias](../../Qwen2.5-7B/reports/evaluation/). | Ejecutar y conservar la auditoría del conjunto final una vez construido, con la versión de corpus, normalizador, generadores y desarrollo efectivamente utilizados. |
| Referencias de desarrollo | **Incorporada la distinción de procedencias** | Se separan aprobación de referencia, aplicabilidad del control y aprobación del dictamen. El piloto no se presenta como revisión humana completa; se reconoce el apoyo de IA y las decisiones explícitas del investigador. Se define la ficha y su revisión previa. | Completar y aprobar las referencias finales, supuestos y respuestas admisibles antes de obtener las salidas. Conservar responsables y evidencia, sin trasladar aprobaciones históricas. |
| GPT utilizado en desarrollo | **Incorporado como antecedente** | La campaña de repeticiones con pausa identifica `gpt-5.6-terra`, prompt 1.6, salida máxima 8192 y `store=False`; esos valores se distinguen de la condición final. Fuente: [manifiesto histórico](../../Qwen2.5-7B/reports/experiments/gpt_repeticiones_60_pausa_20261023/manifest.json). | Fijar el modelo y parámetros finales; conservar prompt, esquema, huellas y metadatos efectivos. El identificador solicitado no acredita por sí solo un snapshot inmutable. |
| Prueba final y reformulaciones | **Diseño propuesto incorporado; datos en construcción** | Se sustituye la propuesta anterior de 870 órdenes y tres repeticiones por la propuesta externa: 300 órdenes, 180 principales y tres bloques de 40, cinco repeticiones y tres configuraciones. Se aclaran 4500 ejecuciones totales y 2700 del bloque principal; controles y reintentos aparte. | Confirmar tamaño y cuotas; terminar fichas y paráfrasis; revisar cobertura y equivalencia; aprobar las referencias. Las cifras se mantienen como propuesta hasta cerrar el conjunto. |
| Configuración definitiva | **Procedimiento incorporado; valores finales por fijar** | Se define el manifiesto y la identificación de modelos, adaptadores, recursos y contrato. El instrumento común sustituye las referencias al cliente individual como medio de campaña. El estado inicial fijo se distingue del estado manejado por las herramientas de Justina. | Fijar los artefactos y versiones efectivas de la campaña final, comprobar metadatos y guardar el manifiesto. La disponibilidad del software no acredita este cierre. |
| Métrica principal | **Definida e incorporada** | Cumplimiento binario por primer intento de cada ejecución iniciada del bloque principal. Se incluyen errores, timeouts y no verificables sin acreditarlos como éxito; se separan ejecuciones no iniciadas. Se define cumplimiento sostenido y se propone remuestreo pareado agrupado por escenario. | Fijar número de remuestreos, semilla y regla de interpretación de los contrastes. Completar la revisión semántica y los registros permitirá calcular las métricas; no se declaran resultados finales. |
| Condiciones de evaluación | **Procedimiento incorporado; valores operativos por fijar** | Consultas secuenciales, rondas y orden reproducible, calentamiento separado, control de disponibilidad tras timeout, primeros intentos y reintentos diferenciados. Se define revisión humana principal y segunda revisión del 20 % como medida propuesta. | Fijar tiempos, pausas, calendario, calentamiento, herramienta y ventana de recursos, responsables y alcance de revisión independiente. Comprobar el funcionamiento con desarrollo antes de iniciar la campaña reservada. |

## Acciones para cerrar datos y preparar la campaña final

Esta lista reúne decisiones y productos todavía necesarios; no son huecos que deban rellenarse con resultados supuestos en la tesis.

- [ ] Confirmar tamaño y cuotas. La propuesta actual es 60 escenarios principales con tres formulaciones cada uno, más 40 órdenes de composición, 40 de límites y 40 de ambigüedad o contradicción.
- [ ] Terminar las fichas en inglés, identificando orden, escenario, intención, familia, bloque y procedencia de cada formulación. Las traducciones españolas serán informativas.
- [ ] Revisar equivalencia de paráfrasis, subtareas, restricciones, dependencias, supuestos de identidad y ubicación y respuestas admisibles. Aprobar referencias antes de observar las respuestas finales.
- [ ] Auditar coincidencias y los cinco ejes de cobertura respecto del entrenamiento, desarrollo, generadores, esquema y capacidades. Conservar versiones y criterios de inclusión.
- [ ] Seleccionar y fijar modelos, adaptadores, prompt, esquema, normalizador, catálogos, reglas, validadores, contrato y entorno efectivos.
- [ ] Fijar repeticiones, orden, semilla de campaña, calentamiento, pausas, tiempos límite, recuperación, presupuesto y calendario.
- [ ] Identificar responsables de revisión y confirmar si habrá una segunda revisión independiente; fijar su muestra y tratamiento de discrepancias.
- [ ] Fijar parámetros del análisis estadístico y de la comparación de consistencia; conservar los scripts y las reglas antes de analizar salidas finales.
- [ ] Verificar con datos de desarrollo registro, recursos, recuperación y correspondencia de configuración; después guardar el conjunto y manifiesto definitivos e iniciar una campaña nueva.

## Cierre documental del capítulo 5 y siguiente etapa

El 5 de noviembre de 2026 se incorporaron las tres aclaraciones restantes al capítulo 5: advertencias de catálogos, conteo por vestimenta como ejemplo del límite entre representación y funciones disponibles, y atribución del generador con el alcance de la evidencia histórica. Los doce puntos de esta lista quedan cerrados documentalmente. Este cierre no equivale a corregir capacidades pendientes, recuperar registros históricos ausentes ni terminar la evaluación final.

El capítulo 6 ya incorpora el diseño del protocolo externo, con sus cifras identificadas como propuestas. La siguiente etapa es completar las fichas y cerrar los valores efectivos de la campaña según la lista anterior. La ejecución y los resultados finales siguen pendientes; las carencias históricas ya delimitadas no se convierten en nuevas condiciones para construir los datos.

## Criterio de incorporación

El capítulo 4 presenta el procedimiento, sus decisiones y límites metodológicos. Los inventarios, hashes, revisiones e incidencias técnicas corresponden al capítulo 5. Las aprobaciones del conjunto final, el protocolo de ejecución y la evaluación corresponden al 6. Las carencias históricas no recuperables se describirán como limitaciones de trazabilidad donde afecten una conclusión; no se convertirán en comprobaciones ejecutadas.

## Comentarios de trabajo trasladados del capítulo 4

Los comentarios siguientes se conservan como **archivo histórico**, no como lista de tareas activas. Incluyen puntos ya incorporados o cerrados con una limitación explícita. El estado vigente es el de las tablas anteriores, actualizado el 5 de noviembre de 2026. No volver a solicitar confirmación del corpus compartido ni presentar estas notas como pendientes dentro de la tesis.

```text
% TODO: Confirmar la versión común de los catálogos y la resolución de
% términos que pueden designar tanto destinos como soportes locales.

% TODO: Identificar en el capítulo 5 la versión del dataset utilizada por
% cada adaptador y el entrenamiento o checkpoint seleccionado.

% TODO: Verificar la alineación del prompt y del esquema utilizados en la
% evaluación con el vocabulario canónico y el dataset del experimento.

% TODO: Concretar en el capítulo 6 el origen, revisión y número de
% reformulaciones independientes. El párrafo anterior describe el diseño
% de evaluación; no afirma que este conjunto ya haya sido construido.
% TODO: Confirmar el número efectivo de variantes en command_constants.py
% para la versión del dataset. Las pruebas adjuntas admiten de tres a cinco
% por familia; por sí solas no demuestran que todas tengan exactamente tres.

% TODO: Identificar las listas y versiones de los 48 comandos funcionales y las 60 órdenes del piloto, y documentar su relación efectiva.

% Cerrado: corpus común y mismo procedimiento de partición documentados.
% La división es aleatoria por filas; no se afirma separación por grupos semánticos.

% TODO: Identificar el recorrido efectivamente utilizado en la validación
% final y su cobertura. El límite predeterminado de 200 de la herramienta
% no demuestra que esa cantidad se haya ejecutado. El lote de 500 de las
% pruebas tampoco constituye un registro de validación del dataset final.
% TODO: Recuperar, si existe, el reporte agregado de la ejecución final.
% Los campos meta aportados no contienen cifras de aceptación o fallos.
% TODO: Concretar la revisión semántica independiente de las referencias
% experimentales; la revisión manual inicial fue parcial y no exhaustiva.

% TODO: Documentar en el capítulo 5 esos registros, los adaptadores de
% inferencia y la revisión exacta de cada modelo base. Esta comprobación
% no extiende la restauración a corridas históricas distintas.

% TODO: Documentar en el capítulo 5 la versión efectiva del adaptador,
% la conservación de at en el caso simple, la prioridad entre atributos
% visuales y los límites de referentes y reparaciones ya contrastados.
% TODO: Confirmar el registro de la predicción original y la transformada.

% TODO: Incorporar en el capítulo 5 el modelo GPT y su versión exacta,
% los parámetros de generación y la versión definitiva del prompt.
% Mantener alineados sus catálogos y su vocabulario con Qwen--CLIPS.

% TODO: Integrar el esquema definitivo y precisar en el capítulo 5 las
% comprobaciones deterministas efectivamente implementadas.

% TODO: Precisar en implementación qué componente realiza el seguimiento
% asociado con follow y cómo se verifica. Aclarar el soporte efectivo
% de atributos múltiples y de propiedades como peso frente a tamaño.
% No asumir que un anuncio o una aproximación perceptiva cumplen la tarea.

% TODO: Confirmar que el registro experimental conserve las entradas,
% salidas originales, transformaciones, configuraciones y fallos de todos
% los casos. Fijar repeticiones, límites de tiempo y métricas en capítulo 6.
```
