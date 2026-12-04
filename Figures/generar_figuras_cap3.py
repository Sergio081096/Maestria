"""Diagramas vectoriales del capítulo 3. Ejecutar con python3 desde cualquier carpeta.
El ejemplo procede del adaptador y las reglas identificados en el JSON adjunto;
no requiere inferencia neuronal ni acceso al robot para regenerar la figura.
"""
from pathlib import Path
import json
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parent
plt.rcParams.update({'font.family':'DejaVu Sans', 'font.size':11,
                     'pdf.fonttype':42, 'svg.fonttype':'none'})
INK='#24364B'; NEURAL='#DCEBFA'; DET='#FFF0C7'; PRODUCT='#F1F4F7'; CONFIG='#E8EFEA'; ERROR='#FCE6E5'

def canvas(size):
    fig,ax=plt.subplots(figsize=size)
    fig.subplots_adjust(left=.015,right=.985,bottom=.015,top=.985)
    ax.set(xlim=(0,1),ylim=(0,1)); ax.axis('off')
    return fig,ax

def box(ax,x,y,w,h,label,color=PRODUCT,size=11,align='center'):
    ax.add_patch(FancyBboxPatch((x-w/2,y-h/2),w,h,
        boxstyle='round,pad=0.009,rounding_size=0.015',facecolor=color,
        edgecolor=INK,linewidth=1.1))
    ax.text(x if align=='center' else x-w/2+.022,y,label,ha=align,va='center',
            fontsize=size,color=INK,linespacing=1.35)

def arrow(ax,start,end,label=None,dashed=False,color=INK,offset=(0,.035),rad=0):
    ax.add_patch(FancyArrowPatch(start,end,arrowstyle='-|>',mutation_scale=12,
        linewidth=1.05,color=color,linestyle=(0,(4,3)) if dashed else '-',
        connectionstyle=f'arc3,rad={rad}'))
    if label:
        ax.text((start[0]+end[0])/2+offset[0],(start[1]+end[1])/2+offset[1],
                label,ha='center',va='center',fontsize=10,color=INK,
                bbox=dict(facecolor='white',edgecolor='none',pad=1.5))

def legend(ax):
    ax.text(.02,.025,'Azul: modelo neuronal   ·   Amarillo: procesamiento determinista',fontsize=9,color=INK)
    ax.text(.02,-.015,'Flecha continua: flujo de productos   ·   Discontinua: información de configuración',fontsize=9,color=INK)

def save(fig,name):
    fig.savefig(ROOT/(name+'.pdf'),bbox_inches='tight',pad_inches=.08)
    fig.savefig(ROOT/(name+'.svg'),bbox_inches='tight',pad_inches=.08)
    fig.savefig('/tmp/'+name+'.png',bbox_inches='tight',pad_inches=.08,dpi=140)
    plt.close(fig)

fig,ax=canvas((8.1,4.8))
box(ax,.13,.82,.20,.14,'Orden original\n$x$')
box(ax,.46,.82,.24,.14,'Normalización\nde entrada',DET)
box(ax,.82,.82,.26,.14,'Qwen2.5\n3B o 7B ajustado',NEURAL)
arrow(ax,(.24,.82),(.33,.82))
arrow(ax,(.59,.82),(.68,.82),r'$\tilde{x}$')
box(ax,.82,.45,.28,.16,'Validación y adaptación\nNormalización, reparación\ny conversión a hechos',DET,size=10.2)
arrow(ax,(.82,.74),(.82,.54),r'$G_{\mathrm{pred}}$',offset=(.08,0))
box(ax,.46,.45,.24,.16,'CLIPS\nExpansión por reglas',DET)
box(ax,.13,.45,.20,.14,'Plan\n$P$')
arrow(ax,(.67,.45),(.59,.45),r'$F$')
arrow(ax,(.33,.45),(.24,.45),r'$P$')
box(ax,.82,.17,.28,.12,'Catálogos y convenciones\nde adaptación',CONFIG,size=10)
box(ax,.43,.17,.36,.12,'Reglas, contrato $\\mathcal{D}$\nContexto $C$ y estado inicial $S_0$',CONFIG,size=10)
arrow(ax,(.82,.24),(.82,.36),dashed=True)
arrow(ax,(.46,.24),(.46,.36),dashed=True)
legend(ax);save(fig,'arquitectura_qwen_clips_cap3')

fig,ax=canvas((8.1,5.3))
box(ax,.49,.87,.50,.13,'Especificación proporcionada a GPT\nCatálogos $K$, vocabulario, contexto $C$ y contrato $\\mathcal{D}$',CONFIG,size=10)
box(ax,.12,.65,.19,.12,'Orden\n$x$')
box(ax,.49,.65,.30,.12,'GPT directo\nGeneración conjunta',NEURAL)
arrow(ax,(.49,.795),(.49,.72),dashed=True)
arrow(ax,(.225,.65),(.33,.65))
box(ax,.49,.43,.39,.16,'Respuesta generada\nexecutable: $G$ y $P$\nclarification / rejected: mensaje',PRODUCT,size=10.2)
arrow(ax,(.49,.58),(.49,.51))
box(ax,.49,.20,.39,.13,'Validación de salida\nEsquema y comprobaciones de contrato',DET,size=10.4)
arrow(ax,(.49,.35),(.49,.275))
box(ax,.855,.43,.235,.17,'Registro técnico\nErrores del servicio,\nformato o procesamiento',ERROR,size=9.7)
ax.text(.855,.28,'Separado del tipo\nde respuesta del modelo',ha='center',va='center',fontsize=9,color=INK)
# El registro técnico es transversal, no una cuarta salida semántica.
arrow(ax,(.49,.125),(.49,.09))
ax.text(.49,.068,'Resultado de validación registrado',ha='center',fontsize=9,color=INK)
legend(ax);save(fig,'arquitectura_gpt_directo_cap3')

example=json.loads((ROOT/'ejemplo_cap3_verificado.json').read_text())
assert example['planning_done'] and not example['remaining_goals']
fig,ax=canvas((8.1,7.9))
box(ax,.5,.91,.90,.10,'Condiciones del ejemplo\nUbicación inicial: unknown · Objeto sostenido: nothing · Manipulación habilitada',CONFIG,size=10.5)
box(ax,.5,.755,.90,.095,'1. Orden ilustrativa\n“Go to the kitchen and find an apple.”',PRODUCT,size=11)
box(ax,.5,.59,.90,.12,'2. Objetivos suministrados $G$\n'+'\n'.join(example['goals']),NEURAL,size=11)
arrow(ax,(.5,.697),(.5,.66))
# Hechos resumidos conservando sus cuatro campos informativos en este caso.
facts='3. Hechos $F$ (campos vacíos omitidos)\n(gpsr-goal (step 1) (name go) (target "kitchen") (kind location))\n(gpsr-goal (step 2) (name find) (target "apple") (kind object))'
box(ax,.5,.405,.94,.14,facts,DET,size=9.6)
arrow(ax,(.5,.52),(.5,.485),'Adaptador',offset=(.10,0))
lines=[f"{row['step']}: {row['action']}  {' '.join(row['params'])}" for row in example['plan']]
box(ax,.5,.15,.94,.25,'4. Plan $P$ obtenido con CLIPS\n'+'\n'.join(lines),PRODUCT,size=10.3)
arrow(ax,(.5,.325),(.5,.285),'Reglas',offset=(.09,0))
save(fig,'ejemplo_orden_objetivos_hechos_plan_cap3')
