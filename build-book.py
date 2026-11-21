"""Build De Creaturis Magicis from the editable course in content.json."""
import json, re, math, subprocess
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfbase.pdfmetrics import stringWidth

ROOT=Path(__file__).parent
DATA=json.loads((ROOT/'content.json').read_text())
OUT=ROOT/'pages';OUT.mkdir(exist_ok=True)
ROMAN=['I','II','III','IV','V','VI','VII'];PAGES=[];CHAPTERS=[];SECTIONS=[]
BOOK_TITLE='DE CREATURIS MAGICIS'
INK='#2e372b';GOLD='#b78556';MUTED='#8e8a76';PAPER='#f8f4e8';GREEN='#3b5135'

def text(x,y,s,size=12,fill=INK,weight='',anchor='',italic=False):
    return f'<text x="{x}" y="{y}" font-family="Georgia, Times New Roman, serif" font-size="{size}" fill="{fill}"'+(f' font-weight="{weight}"' if weight else '')+(f' text-anchor="{anchor}"' if anchor else '')+(' font-style="italic"' if italic else '')+'>'+escape(str(s))+'</text>'

def lines(s,size=12,width=479,bold=False):
    words=s.split();result=[];current=''
    for w in words:
        t=(current+' '+w).strip()
        # Slightly conservative for Georgia on browsers without the same font.
        if stringWidth(t,'Times-Bold' if bold else 'Times-Roman',size)*1.08>width and current:
            result.append(current);current=w
        else:current=t
    if current:result.append(current)
    return result

class Leaf:
    def __init__(self,section,title,subtitle='',kind='theory'):
        self.section=section;self.title=title;self.subtitle=subtitle;self.kind=kind;self.parts=[];self.plain=[section,title];self.y=109
        self.parts.append('<rect width="595" height="842" fill="'+PAPER+'"/><rect width="595" height="842" fill="url(#paper)" opacity=".17"/>')
        self.parts += [text(52,38,'DE CREATURIS MAGICIS',7,MUTED),text(543,38,section.upper(),7,MUTED,anchor='end'),'<path d="M52 48H543" stroke="'+GOLD+'" stroke-width=".7"/>']
        for line in lines(title,26,480,True):self.parts.append(text(52,self.y,line,26,GREEN,'bold'));self.y+=31
        self.y+=1
        if subtitle:self.paragraph(subtitle,11,MUTED,True,16);self.y+=8
    def paragraph(self,s,size=12,fill=INK,italic=False,leading=18):
        self.plain.append(s)
        for line in lines(s,size):
            self.parts.append(text(52,self.y,line,size,fill,italic=italic));self.y+=leading
        self.y+=12
    def heading(self,s):
        self.plain.append(s);self.y+=7
        for line in lines(s,15,480,True):self.parts.append(text(52,self.y,line,15,GREEN,'bold'));self.y+=20
        self.y+=4
    def box(self,label,s):
        ls=lines(s,11,449);height=39+len(ls)*16
        self.parts.append(f'<rect x="52" y="{self.y-12}" width="491" height="{height}" fill="#eee9d8"/><path d="M52 {self.y-12}v{height}" stroke="{GOLD}" stroke-width="1.5"/>')
        self.parts.append(text(66,self.y+3,label.upper(),8,GREEN,'bold'));self.y+=24
        for line in ls:self.parts.append(text(66,self.y,line,11));self.y+=16
        self.y+=22;self.plain.extend([label,s])
    def row(self,left,right):
        self.parts.append('<!--ROW:'+str(len(self.plain))+'-->')
        for line in lines(left,11,417):self.parts.append(text(60,self.y,line,11));self.y+=16
        self.parts.append(text(536,self.y-16,right,10,MUTED,anchor='end'))
        self.parts.append(f'<path d="M60 {self.y-8}H536" stroke="#c3b89b" stroke-dasharray="1 3" stroke-width=".4"/>');self.y+=12
        self.plain.append(left+' '+str(right))
    def finish(self,folio):
        if self.y>758:raise ValueError(f'Overflow {self.title}: {self.y}')
        return svg(''.join(self.parts)+f'<path d="M52 789H543" stroke="#c3b89b" stroke-width=".45"/>'+text(52,804,'CURA CREATURARUM · HOGWARTS · MDCCCXC',6.5,MUTED)+text(543,804,folio,8,MUTED,anchor='end'))

def svg(body):
    return '<svg xmlns="http://www.w3.org/2000/svg" width="595" height="842" viewBox="0 0 595 842"><defs><filter id="grain"><feTurbulence type="fractalNoise" baseFrequency=".7" numOctaves="3" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/></filter><pattern id="paper" width="595" height="842" patternUnits="userSpaceOnUse"><rect width="595" height="842" filter="url(#grain)" opacity=".17"/></pattern><linearGradient id="leather"><stop stop-color="#172719"/><stop offset=".12" stop-color="#405c37"/><stop offset=".6" stop-color="#29442a"/><stop offset="1" stop-color="#101f13"/></linearGradient></defs>'+body+'</svg>'

def add(leaf,chapter=None):
    idx=len(PAGES);folio=f'{idx+1:02}'
    if chapter:CHAPTERS.append({'title':chapter,'page':idx+1})
    artwork=leaf.finish(folio);name=f'page-{idx+1:02}.svg';(OUT/name).write_text(artwork)
    PAGES.append({'image':'pages/'+name,'text':'DE CREATURIS MAGICIS\n'+'\n'.join(leaf.plain),'title':leaf.title,'folio':folio,'kind':leaf.kind})
    return idx

def cover(back=False):
    body='<rect width="595" height="842" fill="url(#leather)"/><rect width="595" height="842" fill="url(#paper)" opacity=".22"/>'
    for inset in [21,28,35]:body+=f'<rect x="{inset}" y="{inset}" width="{595-2*inset}" height="{842-2*inset}" fill="none" stroke="{GOLD}" stroke-width="{.8 if inset==21 else .4}"/>'
    for x in [35,560]:
        for y in [35,807]:body+=f'<circle cx="{x}" cy="{y}" r="2.5" fill="none" stroke="{GOLD}" stroke-width=".6"/>'
    body+=text(297.5,85,'HOGWARTS · CURA DELLE CREATURE MAGICHE',9,GOLD,anchor='middle')
    body+=text(297.5,170,'DE CREATURIS',32,'#eee4c9','bold','middle')+text(297.5,216,'MAGICIS',43,'#eee4c9','bold','middle')
    body+=text(297.5,258,'Osservazione, cura e tutela',16,'#ddc9a4',anchor='middle',italic=True)+'<path d="M205 283H390" stroke="'+GOLD+'" stroke-width=".6"/>'
    body+='<g fill="none" stroke="'+GOLD+'" stroke-width="1"><circle cx="297.5" cy="430" r="91"/><circle cx="297.5" cy="430" r="83"/><path d="M260 462c-19-19 3-39 17-43 9-22 32-22 41 0 14 4 36 24 17 43-12 11-23-1-37-1s-26 12-38 1z"/><ellipse cx="256" cy="403" rx="12" ry="18" transform="rotate(-30 256 403)"/><ellipse cx="280" cy="380" rx="11" ry="17" transform="rotate(-12 280 380)"/><ellipse cx="311" cy="380" rx="11" ry="17" transform="rotate(12 311 380)"/><ellipse cx="338" cy="403" rx="12" ry="18" transform="rotate(30 338 403)"/><path d="M222 485q70 58 151-11M233 492q-12-22-22-20 0 16 22 20M355 488q-1-23 16-24 6 15-16 24"/></g>'
    if back:
        body+=text(297.5,605,'Prima comprendere.',17,'#e1d6b9',anchor='middle',italic=True)+text(297.5,635,'Poi avvicinarsi.',17,'#e1d6b9',anchor='middle',italic=True)+text(297.5,695,'AMBROSE THORNWICK',14,'#e1d6b9',anchor='middle')
    else:
        body+=text(297.5,607,'AD USUM SCHOLASTICUM HOGVARTENSE',9,GOLD,anchor='middle')+text(297.5,675,'Professor Ambrose Thornwick',17,'#e1d6b9',anchor='middle')+text(297.5,746,'CONOSCERE · RISPETTARE · CUSTODIRE',9,GOLD,anchor='middle')
    body+=text(297.5,790,'MDCCCXC',11,GOLD,anchor='middle')
    name=f'page-{len(PAGES)+1:02}.svg';(OUT/name).write_text(svg(body))
    PAGES.append(dict(image='pages/'+name,text=BOOK_TITLE+'\nAmbrose Thornwick\nHogwarts · 1890\nOsservazione, cura e tutela',title='Quarta di copertina' if back else 'Copertina',folio='Quarta di copertina' if back else 'Copertina',kind='cover'))

cover();CHAPTERS.append(dict(title='Copertina',page=1))
p=Leaf('Praefatio','Conoscere prima di custodire','Prefazione di Ambrose Thornwick')
p.paragraph('Una creatura non è una dimostrazione in attesa di uno spettatore. Possiede ritmi, necessità e possibilità di scelta. La buona cura comincia quando smettiamo di chiederle soltanto che cosa sappia fare e impariamo a riconoscere le condizioni nelle quali vive.')
p.paragraph('Queste pagine accompagnano sette annualità. Ogni anno comprende quattro incontri in due settimane, due lezioni per settimana. Alle dodici creature studiate si affiancano il lavoro sull’ambiente, i registri, il confronto in squadra e la tutela del territorio.')
p.heading('Il sapere diventa giudizio')
p.paragraph('L’aspetto aiuta a riconoscere; le abitudini aiutano a comprendere; le osservazioni permettono di scegliere. Una creatura familiare non è priva di bisogni e una creatura rara non vale più delle altre soltanto perché è difficile incontrarla.')
p.box('Hogwarts · 1890','Il corso distingue ciò che si studia, ciò che si osserva e ciò che richiede una persona esperta. Le proprietà magiche non sono un invito a procurarsi materiali o a sperimentare interventi.')
p.paragraph('Il custode affidabile non promette di risolvere ogni problema. Sa descriverlo con precisione, riconoscere il limite del proprio compito e chiedere la competenza adatta.',11)
p.paragraph('Ambrose Thornwick',13,GREEN,True);add(p,'Prefazione')
p=Leaf('Tabula Materiarum','Indice del volume','Sette annualità · Ventotto lezioni');add(p,'Indice del volume');SECTIONS.append(['Indice',2])
p=Leaf('Cursus Septem Annorum','Il percorso delle due settimane','Quattro lezioni per ciascuna annualità')
p.heading('Settimana I');p.paragraph('Primo incontro: introdurre il problema o la specie. Secondo incontro: sviluppare riconoscimento, ambiente e abitudini attraverso un confronto concreto.')
p.heading('Settimana II');p.paragraph('Terzo incontro: approfondire comportamenti e responsabilità. Quarto incontro: applicare il metodo e raccogliere il ripasso dell’annualità.')
p.box('Quindici minuti in aula','2 minuti per la domanda iniziale; 5 per spiegazione e nozioni; 5 per attività o dimostrazione; 3 per confronto e risposta ragionata.')
p.heading('Tre pagine, un solo incontro');p.paragraph('Ogni lezione comprende spiegazione, nozioni e scheda per l’aula. Le tavole finali aiutano la consultazione; non introducono incontri aggiuntivi.')
p.paragraph('Gli appunti sostengono studio e recupero. Dimostrazioni, verifiche e attività reali seguono le disposizioni della scuola.',11);add(p,'Il percorso delle due settimane')
p=Leaf('Methodus','Il metodo del custode','Quattro passaggi da portare sul campo')
for h,t in [('Identificare','Riconoscere la specie e le caratteristiche del singolo individuo. Un nome plausibile non basta quando gli indizi sono insufficienti.'),('Preparare','Chiarire compito, persone presenti, materiali e limiti dell’osservazione. Il luogo deve permettere anche di interrompere il lavoro.'),('Osservare e registrare','Annotare posizione, attività, condizioni e cambiamenti. Tenere distinti ciò che si è visto e la spiegazione che si propone.'),('Confrontare e decidere','Valutare i dati con il docente, senza forzare un contatto o un intervento per completare a ogni costo una dimostrazione.')]:p.heading(h);p.paragraph(t,11.5,leading=17)
p.box('Il principio comune','Una scelta si giudica dai bisogni della creatura e dalle condizioni dell’incontro, non soltanto dall’intenzione di chi agisce.');add(p,'Il metodo del custode');SECTIONS.append(['Metodo',4])
ANNUAL=[];LESSON_POS={}
for yi,y in enumerate(DATA['years']):
    year=yi+1;annual=[l for l in DATA['lessons'] if l['year']==year]
    p=Leaf('Anno '+ROMAN[yi],y['name'],'Annus '+['Primus','Secundus','Tertius','Quartus','Quintus','Sextus','Septimus'][yi],kind='divider')
    p.y+=36;p.parts.append(text(297.5,p.y,ROMAN[yi],100,GREEN,anchor='middle'));p.y+=60
    p.paragraph(y['goal'],16,GREEN,True,24)
    p.box('L’annualità','Due settimane. Due lezioni ogni settimana. Quattro incontri, ciascuno con spiegazione, nozioni e lavoro in aula.')
    add(p,'Anno '+ROMAN[yi]+' · '+y['name']);SECTIONS.append([ROMAN[yi],len(PAGES)-1])
    ANNUAL.append((len(PAGES),year))
    add(Leaf('Anno '+ROMAN[yi],'Il programma dell’anno','Due settimane · Quattro lezioni'))
    for l in annual:
        section=f"Anno {ROMAN[yi]} · Settimana {ROMAN[l['week']-1]}"
        LESSON_POS[(year,l['meeting'])]=len(PAGES)+1
        p=Leaf(section,l['title'],l['subtitle'])
        p.parts.insert(3,text(52,72,f"LECTIO {l['meeting']} · SPIEGAZIONE",8,GOLD))
        for paragraph in l['theory']:p.paragraph(paragraph,12,leading=18)
        p.paragraph('Riferimento: '+l['source'],8.5,MUTED,False,12)
        add(p,f"{ROMAN[yi]}.{l['meeting']} · {l['title']}")
        p=Leaf(f"Anno {ROMAN[yi]} · Lectio {l['meeting']}",'Le nozioni da ricordare',l['title'])
        for label,body in l['notions']:p.heading(label);p.paragraph(body)
        p.box('Domanda da discutere',l['opening'])
        p.paragraph('Per motivare una risposta, collegare il concetto a un esempio della spiegazione. Un’opinione ragionata può essere discussa; una notizia nuova richiede una fonte.',11,MUTED)
        add(p);PAGES[-1]['title']=l['title']+' · Nozioni'
        p=Leaf(f"Anno {ROMAN[yi]} · Lectio {l['meeting']}",'Il confronto in aula',l['title']+' · Scheda della lezione')
        p.box('Apertura',l['opening'])
        for i,step in enumerate(l['steps']):p.paragraph(f'{i+1}. '+step,11.5,leading=17)
        p.heading('Domanda di ripasso');p.paragraph(l['question'],11.5,leading=17)
        p.heading('Risposta ragionata');p.paragraph(l['answer'],11,leading=16)
        if l['meeting']==4:p.paragraph('Concluso il ciclo di due settimane. '+('Si prosegue con l’anno '+ROMAN[year]+'.' if year<7 else 'Il percorso dei sette anni è concluso.'),9,GOLD)
        add(p);PAGES[-1]['title']=l['title']+' · Attività e ripasso'

SECTIONS.append(['Cura',len(PAGES)])
p=Leaf('Instrumenta','Gli strumenti del custode','Ogni oggetto deve avere uno scopo')
for h,t in [('Taccuino e tavola del luogo','Data, ora, posizione e uno schizzo aiutano a ricostruire la scena. La tavola non deve indicare soltanto dove sia l’animale, ma anche dove si trovino gli osservatori.'),('Materiali preparati','Si portano soltanto oggetti necessari e adatti al compito. Gli strumenti da trattamento restano di competenza dello specialista: possederli non significa saperli usare.'),('Abbigliamento e accessi','Il docente stabilisce l’equipaggiamento per la specie e il luogo. Si controllano ingombri e percorsi, senza dedurre che un indumento renda sicuro qualsiasi incontro.'),('Consegna finale','I materiali vengono controllati e riposti. Il rapporto distingue ciò che è stato completato dalle verifiche ancora aperte.')]:p.heading(h);p.paragraph(t,11.5,leading=17)
p.box('La scelta corretta','Una buona preparazione non si misura dal numero degli oggetti portati, ma dalla loro utilità nel compito previsto.');add(p,'Gli strumenti del custode')
p=Leaf('Diarium','Il diario di campo','Una traccia che altri possano comprendere')
for h,t in [('Identificazione','Specie o descrizione provvisoria; individuo, se riconoscibile; osservatore e responsabile.'),('Condizioni','Data, ora, luogo, luce, rumori, persone presenti e distanza concordata.'),('Fatti','Attività, movimenti, uso dello spazio e sequenza dei cambiamenti osservati.'),('Ipotesi e limiti','Possibili spiegazioni tenute separate dai fatti. Annotare che cosa non è stato possibile verificare.'),('Decisioni e consegna','Indicazioni ricevute, interventi effettuati da chi era competente e compiti da riprendere.')]:p.heading(h);p.paragraph(t,11.5,leading=17)
p.box('Esempio immaginario','Al passaggio del gruppo, l’animale si ritira nel riparo. Ipotesi: disturbo legato alla presenza umana. Limite: non sono disponibili osservazioni nello stesso orario senza visitatori.');add(p,'Il diario di campo')
p=Leaf('Classificatio','Leggere le classificazioni','Una guida al rischio e alla competenza')
for h,t in [('X','Difficoltà generalmente contenuta: rimangono necessari identificazione e cura.'),('XX','Gestione relativamente semplice e possibile familiarità con la custodia umana.'),('XXX','Richiede una preparazione capace e attenzione ai caratteri della specie.'),('XXXX','Rischio o complessità che richiedono conoscenza specialistica e condizioni appropriate.'),('XXXXX','Pericolosità estrema o impossibilità di normale gestione: non è un livello di pratica scolastica.')]:p.heading(h);p.paragraph(t,11.5,leading=17)
p.box('Un numero non racconta tutto','Il grado non misura il valore di una specie e non equivale a un giudizio di cattiveria. Rarità, capacità, circostanze e competenza richiesta devono essere letti insieme.')
p.paragraph('I cavalli alati comprendono varietà con classificazioni diverse. Una voce generale non va trasferita indistintamente a ogni varietà.',10,MUTED);add(p,'Le classificazioni');SECTIONS.append(['Classi',len(PAGES)-1])

ATLAS=[
 ('La puffola pigmea',1,'Voce del programma','Piccola creatura soffice trattata nella lezione del primo anno.','Confrontare riposo, esplorazione e consumo del cibo. La docilità non richiede contatto continuo.'),
 ('Kneazle',2,'XXX','Aspetto felino, grandi orecchie e coda da leone; intelligente e indipendente.','Preparare riparo e possibilità di ritirata. Non leggere ogni reazione come un giudizio su una persona.'),
 ('Jobberknoll',3,'XX','Uccellino azzurro a macchie, insettivoro e silenzioso durante la vita.','Usare attività e alimentazione come riscontri. La capacità sonora descritta alla morte non si provoca.'),
 ('Snaso · Niffler',5,'XXX','Creatura scura, scavatrice e attratta dagli oggetti luccicanti.','Preparare oggetti e accessi prima dell’incontro. Affettuosità e compatibilità con la casa sono questioni diverse.'),
 ('Diricawl',6,'XX','Uccello non volatore di Mauritius, capace di scomparire e riapparire.','Ridurre il disturbo. Non presumere che una barriera fisica risponda a ogni capacità magica.'),
 ('Mooncalf',7,'XX','Creatura schiva dai grandi piedi, osservabile fuori dalla tana con la luna piena.','Registrare orario e condizioni. Non cambiare il ritmo dell’animale per comodità dell’osservatore.'),
 ('Fwooper',10,'XXX','Uccello africano dai colori vivaci e dal canto pericoloso per chi ascolta.','Trattazione specialistica: la lezione non comprende ascolti di prova né gestione autonoma dei controlli magici.'),
 ('Ippogrifo',11,'XXX','Caratteri equini e aviarî; capo e arti anteriori da grande aquila.','Avvicinamento soltanto guidato e con risposta della creatura. Nessuna prova scolastica di volo.'),
 ('Unicorno',13,'XXXX','Un corno; manto dorato nei giovani, poi argenteo e infine bianco.','Osservare senza inseguire. L’interesse per i materiali non autorizza il prelievo.'),
 ('Fenice',16,'XXXX','Uccello scarlatto e dorato, dieta vegetale e ciclo di rigenerazione.','Non provocare la fase di rinascita. La conoscenza delle proprietà non sostituisce la cura.'),
 ('Graphorn',20,'XXXX','Grande creatura montana, corna lunghe, forza e pelle resistente alla magia.','Studio teorico e gestione specialistica. Non tentare prove di addomesticamento o resistenza.'),
 ('Thestral',24,'Cavalli alati: XX–XXXX','Cavallo alato scuro; non tutti gli osservatori possono percepirlo.','Distinguere percezione e presenza; rispettare le esperienze personali senza chiederne una spiegazione pubblica.')
]
SECTIONS.append(['Atlante',len(PAGES)])
for part in range(4):
    p=Leaf('Atlas Creaturarum','L’atlante delle dodici creature','Tavola '+ROMAN[part]+' · Riconoscimento e consultazione')
    for name,idx,grade,description,care in ATLAS[part*3:part*3+3]:
        l=DATA['lessons'][idx];folio=LESSON_POS[(l['year'],l['meeting'])]
        p.heading(name);p.paragraph(f"Anno {ROMAN[l['year']-1]} · Lezione {l['meeting']} · pagina {folio} · {grade}",9,MUTED,False,14)
        p.paragraph(description,11.5,leading=17);p.paragraph(care,11,leading=16)
    add(p,'Atlante · '+ROMAN[part])
p=Leaf('Ethica','L’animale prima del materiale','Conoscere non equivale a possedere')
for h,t in [('Proprietà e autorizzazione','Una piuma, un pelo o un corno possono interessare ad altre discipline. La descrizione dell’uso non conferisce il diritto di ottenerli.'),('Raccolta e provenienza','Un materiale trovato può avere bisogno di identificazione, registrazione e permesso. Il luogo e le condizioni del ritrovamento restano informazioni importanti.'),('Dimostrazioni','La curiosità della classe non giustifica l’induzione di una capacità, una risposta di paura o una fase del ciclo vitale.'),('Il limite del corso','Cura delle Creature Magiche sviluppa osservazione e giudizio. Incantesimi, preparazione delle pozioni e trattamenti specialistici rimangono competenze distinte.')]:p.heading(h);p.paragraph(t,11.5,leading=17)
p.box('Il compito del custode','Proteggere le condizioni di vita della creatura, non soltanto la possibilità di utilizzarne le proprietà.');add(p,'Etica della custodia')
p=Leaf('Lexicon','Le parole della cura','Un lessico da usare con precisione')
for h,t in [('Habitat','L’insieme di condizioni e relazioni che sostiene la presenza di una specie.'),('Routine','Successione riconoscibile di attività e controlli, utile a rilevare cambiamenti.'),('Arricchimento','Opportunità adatte alla specie per cercare, esplorare e scegliere.'),('Segnale','Cambiamento da interpretare nel contesto, senza ricavarne automaticamente una causa.'),('Quarantena','Organizzazione dell’osservazione e della separazione secondo valutazione competente.'),('Tutela','Progetto di protezione con obiettivi, responsabilità e riscontri.'),('Competenza','Preparazione effettiva rispetto a un compito; distinta dalla sola lettura di una descrizione.')]:p.heading(h);p.paragraph(t,11,leading=16)
add(p,'Lessico essenziale');SECTIONS.append(['Lessico',len(PAGES)-1])
p=Leaf('Nota dell’edizione','I materiali e il percorso','Una rielaborazione per l’insegnamento')
p.heading('Il programma');p.paragraph('Le ventotto lezioni conservano anni e ordine del programma di Cura delle Creature Magiche pubblicato da Francis Lake. Ogni annualità comprende quattro incontri: due lezioni a settimana per due settimane. Dodici incontri sono dedicati alle creature e gli altri sviluppano metodo e custodia.',11)
p.heading('I repertori naturalistici');p.paragraph('Il programma di partenza è consultabile su francislake.altervista.org, alla voce NightfallRP_Cura_Creature_1890_Nomi_Corretti.php. I testi sono rielaborati per questa edizione. Le schede distinguono caratteristiche delle creature e attività proposte in aula. Le classificazioni orientano la lettura e non sostituiscono una valutazione della situazione.',11)
p.heading('Nomi e orizzonte');p.paragraph('I titoli mantengono le denominazioni del programma di riferimento, compresa «La puffola pigmea». Nomi simili non autorizzano a trasferire automaticamente proprietà e classificazioni fra varietà diverse. Snaso e Niffler sono affiancati per la consultazione. L’orizzonte narrativo è Hogwarts nel 1890: non si introducono personaggi o avvenimenti successivi.',11)
p.heading('Attività originali');p.paragraph('I casi dichiarati immaginari e le proposte su tavola servono a discutere. Non costituiscono procedure di trattamento, nuovi poteri o autorizzazioni al possesso e alla gestione delle creature.',11)
p.paragraph('Edizione di Ambrose Thornwick · Hogwarts · MDCCCXC',10,GOLD);add(p,'I materiali del volume');SECTIONS.append(['Fonti',len(PAGES)-1])
p=Leaf('Finis','Prima comprendere.','Poi avvicinarsi.')
p.y=370;p.paragraph('Sette annualità. Quattordici settimane. Ventotto lezioni per conoscere le creature, rispettarne gli ambienti e diventare custodi affidabili.',19,GREEN,True,29)
p.y+=42;p.paragraph('Ambrose Thornwick',15,GREEN);p.paragraph('Hogwarts · MDCCCXC',10,GOLD);add(p,'Finis')
name=f'page-{len(PAGES)+1:02}.svg';body='<rect width="595" height="842" fill="#1a2e1c"/>'
for i in range(38):
    yy=i*24;body+=f'<path d="M-40 {yy} Q130 {yy-80} 298 {yy+9}T650 {yy-5}" fill="none" stroke="{["#b78556","#778666","#405d38"][i%3]}" stroke-width="{1+i%4}" opacity=".5"/>'
(OUT/name).write_text(svg(body));PAGES.append(dict(image='pages/'+name,text='Controguardia posteriore marmorizzata.',title='Controguardia posteriore',folio='Controguardia',kind='endpaper'))
cover(True)

def replace_leaf(index,p):
    (OUT/f'page-{index+1:02}.svg').write_text(p.finish(f'{index+1:02}'))
    PAGES[index]['text']=BOOK_TITLE+'\n'+'\n'.join(p.plain)
for index,year in ANNUAL:
    p=Leaf('Anno '+ROMAN[year-1],'Il programma dell’anno','Due settimane · Quattro lezioni')
    for l in [l for l in DATA['lessons'] if l['year']==year]:
        if l['meeting'] in [1,3]:p.heading('Settimana '+ROMAN[l['week']-1])
        p.row(f"Lezione {l['meeting']} · {l['title']}",str(LESSON_POS[(year,l['meeting'])]))
        p.paragraph(l['subtitle'],10,MUTED,True,15)
    p.box('Traguardo',DATA['years'][year-1]['goal']);p.paragraph('Le tre pagine di ogni lezione uniscono spiegazione, nozioni e confronto. Dopo il quarto incontro si passa all’annualità successiva.',11)
    replace_leaf(index,p)
chapter_pages={c['title']:c['page'] for c in CHAPTERS}
p=Leaf('Tabula Materiarum','Indice del volume','Sette annualità · Ventotto lezioni')
for title in ['Prefazione','Il percorso delle due settimane','Il metodo del custode']+['Anno '+ROMAN[i]+' · '+y['name'] for i,y in enumerate(DATA['years'])]+['Gli strumenti del custode','Il diario di campo','Le classificazioni','Atlante · I','Lessico essenziale','I materiali del volume','Finis']:p.row(title,str(chapter_pages[title]))
p.paragraph('L’atlante contiene quattro tavole. La ricerca permette di trovare specie, argomenti e singole lezioni.',10,MUTED)
replace_leaf(2,p)
assert len(PAGES)==116,len(PAGES)
assert len(DATA['lessons'])==28
for item in PAGES:item['image']+='?v=20261121-programma2'
packed={'pages':PAGES,'chapters':CHAPTERS,'sections':SECTIONS}
(ROOT/'book-data.json').write_text(json.dumps(packed,ensure_ascii=False,indent=2)+'\n')
index=ROOT/'index.html';embedded=json.dumps(packed,ensure_ascii=False).replace('</','<\\/')
index.write_text(re.sub(r'(<script id="book-data" type="application/json">).*?(</script>)',lambda m:m[1]+embedded+m[2],index.read_text(),flags=re.S))
print(f'{len(PAGES)} pagine A4, {len(DATA["lessons"])} lezioni, dodici specie. Tutti i margini rispettati.')
