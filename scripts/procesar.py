"""Convierte los CSV del Planificador en los datos del dashboard.
Uso: python -X utf8 -I procesar.py <carpeta_csv> <raiz_repo>
Salidas: data/datos.csv, data/temporadas.csv, data/info.csv y data/SearchSpringStep.xlsx"""
import csv,glob,io,json,os,re,sys,zipfile,datetime,unicodedata as U
from xml.sax.saxutils import escape
SRC,ROOT=sys.argv[1:3]
MESN={m:i+1 for i,m in enumerate('Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split())}
def nn(s): return ''.join(c for c in U.normalize('NFD',s.lower().strip()) if U.category(c)!='Mn')
raw={};meses=None;rango=''
files=sorted(glob.glob(os.path.join(SRC,'*.csv')),key=os.path.basename)
for f in files:
    t=open(f,encoding='utf-16').read().splitlines(); rango=t[1]
    r=list(csv.reader(io.StringIO('\n'.join(t[2:])),delimiter='\t')); h=r[0]
    cols=[(i,c) for i,c in enumerate(h) if c.startswith('Searches: ')]
    ms=['%s-%02d'%(c.split()[2],MESN[c.split()[1]]) for _,c in cols]
    if meses and ms!=meses: sys.exit('Rangos de meses distintos entre archivos: '+f)
    meses=ms; ia=h.index('Avg. monthly searches'); ic=h.index('Competition')
    for x in r[1:]:
        s=[int(x[i]) if x[i].strip() else None for i,_ in cols]
        raw[nn(x[0])]=dict(kw=x[0],avg=int(x[ia]) if x[ia].strip() else None,comp=x[ic],serie=s)
if not raw: sys.exit('No hay CSV en '+SRC)
K=json.load(open(os.path.join(ROOT,'config/keywords.json'),encoding='utf-8'))
CALZ=r'zapat|calzado|tenis|sandalia|bota|botin|chancla|baleta|tacon|mocasin|zueco|guayo|sneaker|suela|zandalia'
# patron de marca, y si el nombre es ambiguo y exige una palabra de calzado
P={'Spring Step':(r's+pr[iy]n[gt]?s? ?s?ste?ps?\b|spring (zapatos|calzado)|(zapatos|calzados?|almacen(es)?|tiendas?) spring\b',0),
'Via Spring':(r'via spring',0),'Lugano':(r'lugano',1),'Modare':(r'modare',0),'Beira Rio':(r'beira ?rio',1),'Vizzano':(r'vizz?ano',0),
'Breaker':(r'breaker',1),'Blackmountain':(r'black ?mountain',1),'Piccadilly':(r'pic+adil+y',1),'Goodyear':(r'good ?year',1),'Avia':(r'\bavia\b',1),
'O.P':(r'\bop\b|ocean pacific',1),'Ipanema':(r'ipanema',1),'Bottero':(r'bottero',0),'Havaianas':(r'hawaianas|havaianas',0),'Kolosh':(r'kolosh',0),
'Molekinha':(r'molekinha',0),'Osiris':(r'osiris',1),'Xtep':(r'xtep',0),'Zaxy':(r'\bzaxy',0),'Comfortflex':(r'comfort ?flex',0),'Molekinho':(r'molekinho',0),
'Azaleia':(r'azaleia',0),'Luofu':(r'luofu',0),'Westland':(r'westland',1),'Athletic Air':(r'athletic air',0),'Converse':(r'\bconverse',0),
'Everlast':(r'everlast',1),'NRGY':(r'nrgy',0),'Santorini':(r'santorini',1),'Skechers':(r's[kq]u?echers',0),'Sr Rana':(r'sr rana|senor rana',0),
'Via Marte':(r'via marte',0),'BR Sport':(r'\bbr sport',0),'Croydon':(r'cro[yi]don',0),'Olympikus':(r'ol[yi]mpikus',0),'Spieler':(r'spieler',1),
'Calzado Bucaramanga':(r'calzado bucaramanga|bucaramanga calzado',0),'Bata':(r'\bbata\b(?!s)',1),'Calzatodo':(r'calza ?todo',0),
'Calzado Rómulo':(r'romulo',1),'Calzado Nueva Moda':(r'nueva moda',1),'Payless ShoeSource':(r'payless',0),'Bosi':(r'\bbosi\b',0),
'Vélez':(r'\bvelez\b',1),'Aquiles':(r'aquiles',1),'Evacol':(r'evacol',0),'Dafiti':(r'dafiti',1),'Brahma':(r'\bbrahma',1),'Mussi':(r'\bmussi',1),'Bubble Gummers':(r'bubble ?gum+ers',0)}
NO=re.compile(r'medica|laborator|enfermer|antifluido|tendon|futbolista|cerveza|llanta|\bbano\b|dormir|levantadora|hospital|quirurg|desechable|\bblanca\b.*\bbata\b|\bbatas\b|para colorear|dibujo|empleo|trabaja con|usa\b|mexico|peru|chile|argentina|espana|ecuador|panama')
TOPE=25; MINIMO=50
grupos={}
for k in K:
    if k['capitulo']!='temporada': grupos.setdefault((k['capitulo'],k['grupo']),dict(sug=bool(k.get('sugerido')),kws=[]))['kws'].append(k['keyword'])
STOP={'de','en','para','la','el','los','las','y','con','por','a'}
def bolsa(s): return frozenset(re.sub(r's$','',w) for w in nn(s).split() if w not in STOP)
def dedup(L):
    out=[]
    for x in L:
        for o in out:
            igual=x['serie']==o['serie']
            if igual and ((x['avg'] or 0)>=50 or bolsa(x['kw'])==bolsa(o['kw'])): o['var'].append(x['kw']); break
        else: out.append(dict(x,var=[]))
    return out
rows=[];nodata=[]
def fila(cap,g,x,origen,**e): rows.append(dict(capitulo=cap,grupo=g,keyword=x['kw'],variantes=x['var'],origen=origen,promedio=x['avg'],competencia=x['comp'],serie=x['serie'],**e))
for (cap,g),v in grupos.items():
    base=[]
    for k in v['kws']:
        x=raw.get(nn(k))
        if x and x['avg']: base.append(dict(x,kw=k,o='lista'))
        elif nn(k)!='springstep': nodata.append((cap,g,k))
    if g in P:
        rx,amb=P[g]; ya={nn(b['kw']) for b in base}
        ide=[dict(x,o='planificador') for n,x in raw.items() if (x['avg'] or 0)>=MINIMO and n not in ya and re.search(rx,n) and (not amb or re.search(CALZ,n)) and not NO.search(n)]
        ide.sort(key=lambda x:(-x['avg'],len(x['kw']),x['kw'])); base=sorted(base,key=lambda x:(-x['avg'],len(x['kw'])))+ide
    d=dedup(base); lst=[x for x in d if x['o']=='lista']; idx=[x for x in d if x['o']!='lista'][:TOPE]
    for x in lst+idx: fila(cap,g,x,x['o'],sugerido=v['sug'],momentos=[],categoria='')
for k in K:
    if k['capitulo']!='temporada': continue
    x=raw.get(nn(k['keyword']))
    if x and x['avg']: fila('temporada',k['grupo'],dict(x,kw=k['keyword'],var=[]),'excel',sugerido=False,momentos=k['momentos'],categoria=k['categoria'])
    else: nodata.append(('temporada',k['grupo'],k['keyword']))
# Lista congelada: despues de la primera corrida se siguen siempre las mismas keywords.
# Para volver a elegirlas, borrar config/seguimiento.json.
FIJA=os.path.join(ROOT,'config/seguimiento.json'); CAMPOS=['capitulo','grupo','keyword','variantes','origen','sugerido','momentos','categoria']
prev={}
pd=os.path.join(ROOT,'data/datos.csv')
if os.path.exists(pd):
    for d in csv.DictReader(open(pd,encoding='utf-8')): prev[(d['capitulo'],d['grupo'],d['keyword'])]={c:int(v) for c,v in d.items() if re.match(r'\d{4}-\d\d$',c) and v}
perdidas=[]
if os.path.exists(FIJA):
    rows=[]
    for f in json.load(open(FIJA,encoding='utf-8')):
        x=raw.get(nn(f['keyword']))
        if not x or x['avg'] is None: perdidas.append(f['keyword']); x=dict(avg=None,comp='',serie=[None]*len(meses))
        rows.append(dict(f,promedio=x['avg'],competencia=x['comp'],serie=x['serie']))
else: json.dump([{c:r[c] for c in CAMPOS} for r in rows],open(FIJA,'w',encoding='utf-8'),ensure_ascii=False,indent=0)
viejos=sorted({m for v in prev.values() for m in v if m<meses[0]}); nuevos=meses; meses=viejos+meses
for r in rows:
    h=prev.get((r['capitulo'],r['grupo'],r['keyword']),{}); s=dict(zip(nuevos,r['serie']))
    r['serie']=[s[m] if s.get(m) is not None else h.get(m) for m in meses]
    u=[v for v in r['serie'][-12:] if v is not None]; r['promedio']=round(sum(u)/len(u)) if u else 0
os.makedirs(os.path.join(ROOT,'data'),exist_ok=True)
corte=max(re.findall(r'(\d{4}-\d\d-\d\d) at',' '.join(map(os.path.basename,files))) or [str(datetime.date.today())])
H=['capitulo','grupo','keyword','variantes','origen','sugerido','categoria','temporalidades','meses_excel','promedio','competencia']+meses
T=[H]+[[r['capitulo'],r['grupo'],r['keyword'],' | '.join(r['variantes']),r['origen'],'si' if r['sugerido'] else '',r['categoria'],
  ' | '.join(dict.fromkeys(m['temporalidad'] for m in r['momentos'])),' | '.join(dict.fromkeys(m['mes_texto'] for m in r['momentos'])),r['promedio'],r['competencia']]+r['serie'] for r in rows]
N=[['capitulo','grupo','keyword']]+[list(x) for x in nodata]
I=[['clave','valor'],['actualizado',corte],['primer_mes',meses[0]],['ultimo_mes',meses[-1]],['fuente','Google Ads · Planificador de palabras clave'],['pais','Colombia'],['idioma','Español'],['red','Google'],['keywords_con_datos',len(rows)],['keywords_sin_volumen',len(nodata)],['ideas_revisadas',len(raw)]]
tabs={'Datos':T,'SinVolumen':N,'Info':I}
for n,t in tabs.items():
    with open(os.path.join(ROOT,'data',n.lower()+'.csv'),'w',encoding='utf-8',newline='') as f: csv.writer(f).writerows(t)
def col(i):
    s=''; i+=1
    while i: i,r=divmod(i-1,26); s=chr(65+r)+s
    return s
def sheet(t):
    o=['<?xml version="1.0" encoding="UTF-8" standalone="yes"?><worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><sheetData>']
    for i,r in enumerate(t,1):
        o.append('<row r="%d">'%i)
        for j,v in enumerate(r):
            if v is None or v=='': continue
            ref=col(j)+str(i)
            o.append('<c r="%s"><v>%d</v></c>'%(ref,v) if isinstance(v,int) else '<c r="%s" t="inlineStr"><is><t>%s</t></is></c>'%(ref,escape(str(v))))
        o.append('</row>')
    return ''.join(o)+'</sheetData></worksheet>'
X='<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
with zipfile.ZipFile(os.path.join(ROOT,'data','SearchSpringStep.xlsx'),'w',zipfile.ZIP_DEFLATED) as z:
    z.writestr('[Content_Types].xml',X+'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'+''.join('<Override PartName="/xl/worksheets/sheet%d.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'%(i+1) for i in range(len(tabs)))+'</Types>')
    z.writestr('_rels/.rels',X+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
    z.writestr('xl/workbook.xml',X+'<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>'+''.join('<sheet name="%s" sheetId="%d" r:id="rId%d"/>'%(n,i+1,i+1) for i,n in enumerate(tabs))+'</sheets></workbook>')
    z.writestr('xl/_rels/workbook.xml.rels',X+'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'+''.join('<Relationship Id="rId%d" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet%d.xml"/>'%(i+1,i+1) for i in range(len(tabs)))+'</Relationships>')
    for i,t in enumerate(tabs.values()): z.writestr('xl/worksheets/sheet%d.xml'%(i+1),sheet(t))
print(len(files),'csv ·',len(raw),'ideas ·',len(rows),'filas ·',len(nodata),'sin volumen ·',meses[0],'a',meses[-1],'· corte',corte)
if perdidas: print('AVISO:',len(perdidas),'keywords no aparecieron en esta descarga; conservan su historico:',', '.join(perdidas[:30]))
