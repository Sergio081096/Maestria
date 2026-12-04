# Contraste de referentes, reparaciones y efectos simbólicos

Fecha: 31 de octubre de 2026.

## Resultado y alcance

Sí: el repositorio Qwen2.5-7B permite contrastar buena parte de los límites pendientes. Se empezó por su README y se siguieron las rutas de inferencia, esquema de objetivos, adaptación y expansión simbólica. Se inspeccionaron además las clases y reglas actuales de Justina para verificar la procedencia de la copia experimental.

Se ejecutaron **28 casos diagnósticos de objetivos suministrados** con el adaptador y CLIPS. No se cargó Qwen, no se hicieron llamadas API ni se inició ROS o ejecución física. Se conservan entradas, dictámenes del esquema, predicado de salida del servidor, objetivos adaptados, hechos, planes y trazas del estado simbólico.

Los 28 casos terminaron la expansión; **24 pasan el predicado actual de validación de salida del servidor y cuatro no**. No es una tasa de éxito: varios casos se diseñaron para exhibir limitaciones. Los rechazados se ejecutaron deliberadamente sobre componentes aislados y no deben describirse como salidas que atraviesan normalmente el servidor.

Las clases `ParsedGoal`, `GoalParser` y `ClipsGoalFactBuilder` coinciden por AST con las de Justina. Las reglas coinciden byte por byte. Esto verifica las copias actuales; no demuestra que sean las versiones de una campaña histórica o de RoboCup 2026.

## 1. Referentes e identidad

### Mecanismos presentes

- Se conservan los nombres de entidades en los objetivos y en `target`.
- CLIPS mantiene `visual-person-found`, un `last-person-context` y un interlocutor activo.
- Hay identificadores `customer_N` para ciertas búsquedas visuales y referencias de ejecución como `guest_last`, `guest_name_last` y `host_1`.
- La entrega a `me` o `user` se traduce a retorno al punto de instrucciones y aproximación a `host_1` (R09). Es una convención implementada; su correspondencia con el emisor real depende del escenario y del ejecutor.

### Límites comprobados

1. **No hay resolución general de pronombres en el adaptador.** En R10, `find(apple, kind=object)` seguido de `take(it)` pasa el predicado de salida, pero produce `take it_1`. La resolución debe llegar correctamente desde el intérprete; este caso no evalúa si Qwen lo hace.
2. **Los nombres simbólicos no garantizan identidades de ejecución independientes.** En R02, encontrar Laura y después Morgan registra ambos nombres con `source=guest_last`; la entrega posterior a Laura usa `approach guest_last`. La distinción nominal existe, pero no basta para demostrar que el ejecutor recuperará a Laura después de haber actualizado su referencia al último invitado. Debe verificarse ese contrato de memoria en el ejecutor.
3. **Dos descripciones genéricas pueden compartir el mismo `target`.** En R03, dos búsquedas de `person` generan `customer_1` y `customer_2`, mientras que el último contexto queda en la segunda. El objetivo `guide(person, ...)` no expresa cuál de las dos personas se pretende guiar. No debe afirmarse soporte general de referentes múltiples sin identificadores o criterios adicionales.
4. **Un nombre y un atributo no siempre se aplican conjuntamente.** R04 conserva `wearing=red_shirt` en el hecho, pero la regla para personas nombradas genera búsqueda genérica y diálogo de nombre, sin una acción que aplique el filtro de vestimenta. No puede contabilizarse como conservación de ambas restricciones solo porque aparezcan en los objetivos.

Fuentes: [adaptador](../../Qwen2.5-7B/experiments/vendor/goal_adapter.py), especialmente `_infer_person_targets`; [reglas](../../Qwen2.5-7B/experiments/vendor/goals_planning.clp), `select-person`, `remember-last-person`, `process-find-named-person`, `process-deliver-to-person` y `process-guide`.

## 2. Normalización, reparaciones y pérdida de información

### Operaciones comprobadas

- `_clean` retira comillas exteriores y sustituye espacios por guiones bajos.
- `_normalize_talk_target` transforma ciertas expresiones de conversación a claves fijas. A04 convierte una pregunta sobre el nombre del equipo a `team_name`.
- `_repair_malformed_goals` convierte algunos `go` de persona genérica en `find`.
- Cuando ese patrón precede a `follow` de la misma persona con destino, adelanta una navegación y retira el destino del seguimiento.

La última operación es una **reparación semántica**, no una equivalencia garantizada. En A01:

```text
Entrada:   go(person), follow(person, to=kitchen)
Adaptada:  go(kitchen), find(person), follow(person)
```

El resultado navega antes de encontrar y seguir a la persona. Sin la orden original y sus criterios de tarea no se puede declarar correcta esa interpretación. A01 pasa el predicado actual de salida. A03, una variante con atributo en `go`, se repara al probar el adaptador aisladamente, pero el servidor actual la rechazaría por slot no admitido. A02 muestra que `go(Laura)` no entra en esa reparación: no es un corrector general de destinos humanos.

### Límites comprobados

- **El `kind` explícito no gobierna la conversión.** `_infer_person_targets` calcula `goal.kind` mediante heurísticas y contexto; no toma el valor explícito como autoridad. R05, `find(Water, kind=object)`, termina buscando una persona por la mayúscula. R06, `find(robin, kind=person)`, termina como búsqueda de objeto. Ambos pasan la validación actual de salida. Esto distingue el contrato canónico de lo que realmente recibe CLIPS.
- **Solo se serializa un calificador visual.** La prioridad es `gesture`, `pose`, `wearing`, `property`. R07 conserva el gesto y pierde la vestimenta al construir `qualifier`. El esquema permite la combinación, por lo que la pérdida no queda bloqueada en esa capa.
- **Solo se seleccionan una relación y un destino principales.** A05 admite `at=entrance, on=table`, pero el hecho conserva la relación `at`; el soporte `table` no se conserva como una segunda restricción independiente. R08 confirma que `at` sí se preserva como destino en el caso simple.
- **El esquema no verifica pertenencia exhaustiva a catálogos.** E13 admite una entidad deliberadamente no catalogada y genera `find_object nonexistent_object_zz_1`. La carga de catálogos para entrenamiento/normalización no equivale a una comprobación completa del contenido de cada salida.

Fuentes: [contrato canónico](../../Qwen2.5-7B/qwen_gpsr/domain/goal_schema.py), [validación en inferencia](../../Qwen2.5-7B/qwen_gpsr/runtime/inference.py), [adaptador](../../Qwen2.5-7B/experiments/vendor/goal_adapter.py), métodos `_repair_malformed_goals`, `_infer_person_targets`, `_primary_relation`, `_destination` y `_first_present`.

## 3. Efectos simbólicos y precondiciones

| Mecanismo | Qué se comprobó | Límite |
|---|---|---|
| Ubicación después de `go` | Se actualiza `current-state.location`. | No confirma llegada física. |
| Posesión después de `take` | Se sustituye `holding` por el objeto adquirido. | No exige una búsqueda anterior ni comprueba éxito de adquisición. |
| Colocación | Se compara el objeto con `holding`; después se vacía la posesión. | Una respuesta de imposibilidad puede terminar igualmente con `GPSR_DONE`. |
| Entrega | Genera `give` y vacía la posesión. | Las reglas de entrega no exigen igualdad entre objeto solicitado y `holding`. |
| Seguimiento con destino | Emite el protocolo `instruct_follow_to_*`. | No actualiza la ubicación simbólica al destino. |
| Guardar información | Genera diálogo o percepción y añade `saved-info`. | Es una marca de planificación, no el valor obtenido físicamente. |
| Foco | Se inserta en una pasada final según interlocutor y continuidad de diálogo. | No es una medida de atención visual observada ni un slot de `current-state`. |
| Cierre | Añade retorno y `task completed`; emite `GPSR_DONE`. | No demuestra satisfacción de subtareas ni completa por sí mismo todos los efectos del estado. |

Hallazgos que requieren especial atención:

- **Precondiciones distribuidas y no equivalentes.** E01 y E02, entrega/colocación sin adquisición previa, son rechazados por el esquema del servidor. Al forzar la prueba de CLIPS, la entrega genera `give`, mientras que la colocación informa imposibilidad. No corresponde afirmar que ambas sean rechazadas por el mismo mecanismo simbólico.
- **Desajuste entre el conjunto del validador y la posesión única de CLIPS.** E03 (`take apple`, `take bottle`, `deliver apple`) pasa la validación: el esquema mantiene un conjunto de objetos adquiridos. En CLIPS, la segunda adquisición sustituye `holding=apple` por `holding=bottle`, pero la entrega posterior de apple se genera igual. Esto no caracteriza la capacidad física de las manos del robot; sí muestra que ese estado simbólico no basta para acreditar la precondición de entrega.
- **Superficie y ubicación se mezclan.** E04 coloca sobre `table` sin navegar fuera de kitchen, pero actualiza `location=table`. La búsqueda posterior puede depender de ese valor. Debe distinguirse soporte local de destino de navegación antes de atribuir coherencia espacial general.
- **Seguimiento y contexto posterior.** E05 emite `instruct_follow_to_kitchen` pero la búsqueda posterior conserva simbólicamente `location=living_room`. El protocolo puede realizar desplazamientos en el ejecutor; el expansor no incorpora ese efecto en su estado. No se probó el protocolo físico.
- **Memoria sin adquisición previa.** E06 (`tell(name)`) pasa el predicado y produce `say saved_name` sin `save` o adquisición anterior. E07 sí genera la ruta de pregunta/escucha antes de informar. E08 muestra además que algunas composiciones vuelven a solicitar el nombre; no se garantiza ausencia de redundancia.
- **Propiedades fuera de capacidad.** E09 convierte `heaviest` a una consulta `biggest_fruit`; no hay medición de peso en esta expansión. E10, conteo de personas con vestimenta, produce `count_person` sin filtrar vestimenta. Son aproximaciones u omisiones que no deben registrarse como cumplimiento estricto del requisito original.

Fuentes: [reglas de expansión](../../Qwen2.5-7B/experiments/vendor/goals_planning.clp), especialmente `process-take-enabled`, `process-deliver-to-user`, `process-deliver-to-person`, `process-place`, `process-follow`, `process-save`, `process-tell`, `normalize-interactions`, `size-filter`, `count-query` y `add-final-return`; [validación de secuencias](../../Qwen2.5-7B/qwen_gpsr/domain/goal_schema.py).

## 4. Qué podemos afirmar en la tesis

La arquitectura dispone de **seguimiento parcial del estado esperado y mecanismos de referencia específicos del dominio**. Su adaptación incluye reglas heurísticas que pueden cambiar la interpretación, y su validación no equivale a una verificación completa de entidades, referencias y precondiciones.

Propuesta de delimitación conceptual para el capítulo 3, todavía no aplicada:

> La expansión utiliza ubicación, posesión y contexto de interacción para construir el plan, pero estas representaciones no constituyen un modelo exhaustivo del ejecutor. La conservación de referentes, atributos y precondiciones depende de los mecanismos implementados y se examina en cada caso; la terminación de CLIPS no acredita el cumplimiento de la tarea.

En el capítulo de implementación deben documentarse las heurísticas de tipo, la prioridad entre atributos, la reordenación de objetivos, los alias de personas y las precondiciones efectivamente comprobadas. Las afirmaciones sobre preservación del `kind` y de todos los argumentos deben contrastarse con las limitaciones anteriores.

El protocolo final debe fijar qué versión se evalúa y cómo se califican los casos que exigen varias identidades, atributos conjuntos, peso o conteo filtrado. Si se decide corregir código, hacerlo antes de congelar el experimento, conservar estas evidencias y generar una nueva versión de resultados. No modificar silenciosamente campañas históricas.

## 5. Evidencia y reproducción

- [Resultados por caso y trazas](resultados.json).
- [Script diagnóstico](contrastar.py).
- Ejecución: `python3 Revision_implementacion_cap3/contrastar.py` desde la raíz de la tesis. Requiere el repositorio en la ruta declarada y `clipspy` instalado.
- El JSON incluye SHA-256 de fuentes, estado inicial y comparación de clases/reglas con Justina. Una nueva ejecución sobre otra versión sustituirá este archivo local de diagnóstico: conservar copia o usar otra carpeta antes de reevaluar una versión diferente.
- No se evaluó la interpretación real de Qwen, el comportamiento de GPT, el transporte ROS ni la resolución física de identificadores y protocolos. No se atribuyen estos hallazgos a modelos o checkpoints concretos ni a versiones históricas.
- No se modificaron la tesis ni las fuentes del repositorio Qwen2.5-7B o Justina.

## Inventario de casos

| Caso | Admite salida del servidor | Objetivos suministrados |
|---|---|---|
| R01_atributo_unico | Sí | `find(person, kind=person, pose=sitting)`; `follow(person, to=kitchen)` |
| R02_dos_nombres | Sí | `find(Laura, kind=person)`; `find(Morgan, kind=person)`; `take(apple)`; `deliver(apple, to=Laura)` |
| R03_dos_descripciones | Sí | `find(person, kind=person, pose=sitting)`; `find(person, kind=person, gesture=waving)`; `guide(person, to=kitchen)` |
| R04_nombre_y_vestimenta | Sí | `find(Laura, kind=person, wearing=red_shirt)` |
| R05_objeto_mayuscula | Sí | `find(Water, kind=object)` |
| R06_persona_minuscula | Sí | `find(robin, kind=person)` |
| R07_varios_atributos | Sí | `find(person, kind=person, gesture=waving, wearing=red_shirt)` |
| R08_destino_at | Sí | `go(kitchen)`; `take(apple)`; `place(apple, at=entrance)` |
| R09_me | Sí | `take(apple)`; `deliver(apple, to=me)` |
| R10_referencia_no_resuelta | Sí | `find(apple, kind=object)`; `take(it)` |
| A01_reparacion_go_person | Sí | `go(person)`; `follow(person, to=kitchen)` |
| A02_reparacion_go_nombre | Sí | `go(Laura)`; `follow(Laura, to=kitchen)` |
| A03_reparacion_go_atributo | No; diagnóstico aislado | `go(person, pose=sitting)`; `follow(person, to=kitchen)` |
| A04_normalizacion_conversacion | Sí | `talk(what is your team name)` |
| A05_relaciones_multiples | Sí | `take(apple)`; `place(apple, at=entrance, on=table)` |
| E01_entrega_sin_tomar | No; diagnóstico aislado | `deliver(apple, to=me)` |
| E02_colocar_sin_tomar | No; diagnóstico aislado | `place(apple, on=table)` |
| E03_tomar_dos_objetos | Sí | `take(apple)`; `take(bottle)`; `deliver(apple, to=me)` |
| E04_ubicacion_superficie | Sí | `go(kitchen)`; `take(apple)`; `place(apple, on=table)`; `find(bottle, kind=object)` |
| E05_seguimiento_y_ubicacion | Sí | `go(living_room)`; `find(person, kind=person)`; `follow(person, to=kitchen)`; `find(apple, kind=object)` |
| E06_tell_sin_save | Sí | `tell(name)` |
| E07_save_tell | Sí | `find(person, kind=person)`; `save(name)`; `tell(name)` |
| E08_foco_dialogo | Sí | `find(Laura, kind=person)`; `save(name)`; `tell(name)` |
| E09_peso | Sí | `find(fruit, kind=object, property=heaviest)` |
| E10_conteo_vestimenta | Sí | `count(person, kind=person, wearing=red_shirt)` |
| E11_navegacion_repetida | No; diagnóstico aislado | `go(kitchen)`; `go(kitchen)` |
| E12_tomar_sin_buscar | Sí | `take(apple)` |
| E13_entidad_no_catalogada | Sí | `find(nonexistent_object_zz, kind=object)` |
