"""Genera config/keywords.json y config/lotes.json (max. 10 keywords por consulta).
Uso: python -I build_config.py <salida_readx_utf8.txt> <carpeta_config>"""
import json,sys,os
src,out=sys.argv[1:3]
K=[]
def add(cap,grupo,kws,**x):
    for k in kws: K.append(dict(keyword=k,capitulo=cap,grupo=grupo,**x))
M='Spring Step'
add('marca',M,['spring step','springstep'])
add('marca',M,['sprint step','spring steps','spring step colombia','spring step online','spring step bogota','spring step medellin','almacenes spring step','tenis spring step','spring step hombre','spring step outlet'])
B={ # solo terminos que apuntan a calzado; nombres ambiguos van con categoria
'Via Spring':['via spring','zapatos via spring'],'Lugano':['zapatos lugano'],'Modare':['modare','zapatos modare'],
'Beira Rio':['zapatos beira rio','sandalias beira rio'],'Vizzano':['vizzano','zapatos vizzano'],'Breaker':['tenis breaker'],
'Blackmountain':['black mountain zapatos','botas black mountain'],'Piccadilly':['piccadilly zapatos','zapatos piccadilly mujer'],
'Goodyear':['zapatos goodyear','tenis goodyear'],'Avia':['tenis avia'],'O.P':['tenis op','ocean pacific zapatos'],
'Ipanema':['sandalias ipanema','ipanema sandalias mujer'],'Bottero':['bottero','zapatos bottero'],'Havaianas':['havaianas','havaianas mujer'],
'Kolosh':['kolosh','zapatos kolosh'],'Primavera':['zapatos primavera'],'Pura+':['zapatos pura'],'Molekinha':['molekinha','zapatos molekinha'],
'Osiris':['tenis osiris'],'Xtep':['xtep','tenis xtep'],'Zaxy':['zaxy','sandalias zaxy'],'Comfortflex':['comfortflex','zapatos comfortflex'],
'Molekinho':['molekinho','zapatos molekinho'],'Venus':['zapatos venus'],'Steps':['zapatos steps'],'Azaleia':['azaleia','zapatos azaleia'],
'Allegro':['zapatos allegro'],'Luofu':['luofu','tenis luofu'],'Westland':['zapatos westland','botas westland'],'Athletic Air':['athletic air','tenis athletic air'],
'Converse':['converse','tenis converse'],'Everlast':['tenis everlast'],'Lisboa':['zapatos lisboa'],'NRGY':['nrgy','tenis nrgy'],
'Santorini':['zapatos santorini','sandalias santorini'],'Skechers':['skechers','tenis skechers'],'Sr Rana':['sr rana','zapatos sr rana'],
'Via Grazy':['via grazy'],'Via Marte':['via marte','zapatos via marte'],'Kamila':['zapatos kamila'],'BR Sport':['br sport','tenis br sport'],
'Calzacomfort':['calzacomfort'],'Cavallieri Calzature':['cavallieri zapatos'],'Croydon':['croydon','zapatos croydon'],
'Gabos':['zapatos gabos'],'Olympikus':['olympikus','tenis olympikus'],'Spieler':['zapatos spieler','tenis spieler']}
for g,k in B.items(): add('marcas',g,k)
C={'Calzado Bucaramanga':['calzado bucaramanga','zapatos calzado bucaramanga'],'Bata':['bata zapatos','zapatos bata','bata colombia'],
'Calzatodo':['calzatodo','zapatos calzatodo'],'Croydon':['croydon','zapatos croydon'],'Calzado Rómulo':['calzado romulo','zapatos romulo'],
'Calzado Nueva Moda':['calzado nueva moda','nueva moda zapatos'],'Payless ShoeSource':['payless','payless colombia','zapatos payless'],
'CalzAcosta':['calzacosta', 'zapatos calzacosta', 'calza costa', 'calzado calzacosta', 'tenis calzacosta', 'calzacosta colombia']}
for g,k in C.items(): add('competencia',g,k)
E={'Aquiles':['zapatos aquiles'],'Evacol':['evacol','zapatos evacol'],
'Dafiti':['dafiti','dafiti zapatos'],'Brahma':['botas brahma','zapatos brahma'],'Mussi':['mussi zapatos'],'Bubble Gummers':['bubble gummers']}
for g,k in E.items(): add('competencia',g,k,sugerido=True)
MES={m:i+1 for i,m in enumerate('Enero Febrero Marzo Abril Mayo Junio Julio Agosto Septiembre Octubre Noviembre Diciembre'.split())}
on=False;T={}
for l in open(src,encoding='utf-8'):
    l=l.rstrip('\n')
    if l.startswith('## '): on=l.startswith('## Calendario'); continue
    if not on: continue
    p=l.split(' | ')
    k=p[0].split(' ',1)[1]
    if k=='Keyword' or len(p)<6: continue
    T.setdefault(k,[]).append(dict(mes=MES.get(p[1]),mes_texto=p[1],temporalidad=p[2],categoria=p[3],audiencia=p[4]))
for k,v in T.items(): K.append(dict(keyword=k,capitulo='temporada',grupo=v[0]['temporalidad'],momentos=v,categoria=v[0]['categoria']))
seen=[];[seen.append(x['keyword']) for x in K if x['keyword'] not in seen and x['keyword'] not in('spring step','springstep')]
L=[['spring step','springstep']]+[seen[i:i+10] for i in range(0,len(seen),10)]
json.dump(K,open(os.path.join(out,'keywords.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
json.dump(L,open(os.path.join(out,'lotes.json'),'w',encoding='utf-8'),ensure_ascii=False,indent=1)
print(len(K),'entradas',len(seen)+2,'unicas',len(L),'lotes')
