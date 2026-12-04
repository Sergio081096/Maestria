"""Diagnóstico local sin Qwen, API, ROS ni ejecución física; no modifica fuentes."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
import ast, hashlib, json
from dataclasses import asdict

REPO=Path('/home/sergio/Qwen2.5-7B')
OUT=Path(__file__).resolve().parent
sys.path.insert(0,str(REPO))
from experiments.symbolic import SymbolicPlanner
from experiments.common import INITIAL_STATE
from qwen_gpsr.domain.goal_schema import validate_goals

CASES={
 'R01_atributo_unico':['find(person, kind=person, pose=sitting)','follow(person, to=kitchen)'],
 'R02_dos_nombres':['find(Laura, kind=person)','find(Morgan, kind=person)','take(apple)','deliver(apple, to=Laura)'],
 'R03_dos_descripciones':['find(person, kind=person, pose=sitting)','find(person, kind=person, gesture=waving)','guide(person, to=kitchen)'],
 'R04_nombre_y_vestimenta':['find(Laura, kind=person, wearing=red_shirt)'],
 'R05_objeto_mayuscula':['find(Water, kind=object)'],
 'R06_persona_minuscula':['find(robin, kind=person)'],
 'R07_varios_atributos':['find(person, kind=person, gesture=waving, wearing=red_shirt)'],
 'R08_destino_at':['go(kitchen)','take(apple)','place(apple, at=entrance)'],
 'R09_me':['take(apple)','deliver(apple, to=me)'],
 'R10_referencia_no_resuelta':['find(apple, kind=object)','take(it)'],
 'A01_reparacion_go_person':['go(person)','follow(person, to=kitchen)'],
 'A02_reparacion_go_nombre':['go(Laura)','follow(Laura, to=kitchen)'],
 'A03_reparacion_go_atributo':['go(person, pose=sitting)','follow(person, to=kitchen)'],
 'A04_normalizacion_conversacion':['talk(what is your team name)'],
 'A05_relaciones_multiples':['take(apple)','place(apple, at=entrance, on=table)'],
 'E01_entrega_sin_tomar':['deliver(apple, to=me)'],
 'E02_colocar_sin_tomar':['place(apple, on=table)'],
 'E03_tomar_dos_objetos':['take(apple)','take(bottle)','deliver(apple, to=me)'],
 'E04_ubicacion_superficie':['go(kitchen)','take(apple)','place(apple, on=table)','find(bottle, kind=object)'],
 'E05_seguimiento_y_ubicacion':['go(living_room)','find(person, kind=person)','follow(person, to=kitchen)','find(apple, kind=object)'],
 'E06_tell_sin_save':['tell(name)'],
 'E07_save_tell':['find(person, kind=person)','save(name)','tell(name)'],
 'E08_foco_dialogo':['find(Laura, kind=person)','save(name)','tell(name)'],
 'E09_peso':['find(fruit, kind=object, property=heaviest)'],
 'E10_conteo_vestimenta':['count(person, kind=person, wearing=red_shirt)'],
 'E11_navegacion_repetida':['go(kitchen)','go(kitchen)'],
 'E12_tomar_sin_buscar':['take(apple)'],
 'E13_entidad_no_catalogada':['find(nonexistent_object_zz, kind=object)'],
}
TRACKED={'current-state','last-person-context','visual-person-found','saved-info',
         'visual-analysis','interaction-context','manipulation-mode'}

def snapshot(env):
    # Obtener únicamente strings evita retener wrappers nativos de hechos CLIPS.
    conditions=' '.join(f'(eq (fact-relation ?f) {name})' for name in sorted(TRACKED))
    return sorted(env.eval(f"""(progn
      (bind ?rows (create$))
      (progn$ (?f (get-fact-list))
        (if (or {conditions}) then
          (bind ?rows (create$ ?rows (ppfact ?f nil)))))
      ?rows)"""))

def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()

files={key:REPO/path for key,path in {
 'adapter':'experiments/vendor/goal_adapter.py','rules':'experiments/vendor/goals_planning.clp',
 'schema':'qwen_gpsr/domain/goal_schema.py','runner':'experiments/symbolic.py',
 'inference':'qwen_gpsr/runtime/inference.py','README':'README.md'}.items()}
justina=Path('/home/sergio/Justina/src/Planning/clips/clips_node')
original_adapter=justina/'clips_node/goals_to_clips_node.py'
original_rules=justina/'clips_rules/goals_planning.clp'
names={'ParsedGoal','GoalParser','ClipsGoalFactBuilder'}
def class_ast(p):return [ast.dump(n,include_attributes=False) for n in ast.parse(p.read_text()).body if isinstance(n,ast.ClassDef) and n.name in names]
equivalence={'rules_byte_equal':digest(files['rules'])==digest(original_rules),
 'adapter_classes_ast_equal':class_ast(files['adapter'])==class_ast(original_adapter),
 'justina_adapter_path':str(original_adapter),'justina_rules_path':str(original_rules)}
# Ejecutar el predicado real de validación de salida sin cargar torch/modelos.
runtime_tree=ast.parse(files['inference'].read_text())
validation_node=next(n for n in runtime_tree.body if isinstance(n,ast.FunctionDef) and n.name=='validate_goals')
markers_node=next(n for n in runtime_tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='INVALID_MARKERS' for t in n.targets))
namespace={'validate_goal_schema':validate_goals,'INVALID_MARKERS':ast.literal_eval(markers_node.value)}
exec(compile(ast.Module(body=[validation_node],type_ignores=[]),str(files['inference']),'exec'),namespace)
records=[]
for cid,goals in CASES.items():
    issues=[asdict(i) for i in validate_goals(goals)]
    p=SymbolicPlanner([files['rules']])
    try:
        adapted,facts=p.adapt(goals)
        p.env.reset()
        for f in facts:p.env.assert_string(f)
        p.env.assert_string('(start (name action-planning))')
        previous=snapshot(p.env); trace=[]; fired=0
        while True:
            activation=next(iter(p.env.activations()),None)
            if activation is None:break
            name=activation.name; del activation
            p.env.run(1);fired+=1
            current=snapshot(p.env)
            if current!=previous:
                trace.append({'rule':name,'facts':current})
                previous=current
            if fired>=1000:raise RuntimeError('Límite diagnóstico de reglas')
        plan,details=p.extract(fired)
        records.append(dict(case_id=cid,input_goals=goals,schema_issues=issues,
          passes_current_goal_schema=not issues,passes_server_output_predicate=namespace['validate_goals']({'goals':goals}),adapted=adapted,clips_facts=facts,plan=plan,
          state_trace=trace,final_tracked_facts=snapshot(p.env),planning_done=details['planning_done'],
          remaining_goals=details['remaining_goals'],unsupported_goal=details['unsupported_goal']))
    finally:p.close()
result=dict(scope='Componentes deterministas actuales; objetivos suministrados; sin modelos ni robot',
           initial_state=INITIAL_STATE,source_manifest={key:dict(path=str(path),sha256=digest(path)) for key,path in files.items()},
           justina_comparison=equivalence,cases=records)
(OUT/'resultados.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(equivalence,ensure_ascii=False))
for r in records:
    ops=[str(a['action'])+' '+ ' '.join(a['params']) for a in r['plan'] if a['action']!='say']
    print(r['case_id'], 'schema='+str(r['passes_current_goal_schema']), 'done='+str(r['planning_done']), ' | '.join(ops))
print('Casos:',len(records),'Aceptados por el esquema:',sum(r['passes_current_goal_schema'] for r in records))
