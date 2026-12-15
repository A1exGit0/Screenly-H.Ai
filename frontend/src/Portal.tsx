import {useEffect, useState} from 'react';
import {request, type JobProfile} from './api';
import './portal.css';
import {Integrity,type Page} from './Integrity';

type Rule = {term:string; aliases:string[]; required:boolean; active:boolean};
type Job = {id:string; title:string; city:string; description:string; version:number; criteria:Rule[]};
type Overview = {jobs:Job[]; pdf:boolean;mode?:string};
type Entry = {id:string; title:string};
const reference=(id:string)=>'Bewerbung '+id.slice(0,12).toUpperCase();
type Evidence = {index:number; line:number; kind:string; quote:string};
type Report = ({id:string;name?:never}|{id?:never;name:string}) & { revision:number; job:Job; warnings:string[];
  pages:Page[];
  results:(Rule & {evidence:Evidence[]})[]};

function encode(file:File) {
  return new Promise<string>((resolve,reject)=>{
    const reader=new FileReader();
    reader.onload=()=>resolve(String(reader.result).split(',')[1]);
    reader.onerror=()=>reject(new Error('Datei konnte nicht gelesen werden.'));
    reader.readAsDataURL(file);
  });
}

const rule=(term='',required=false):Rule=>({term,required,aliases:[],active:true});
function draft(profile?:JobProfile):Job {
  const terms=profile?.requirements.map(r=>r.description) ?? [];
  return {id:crypto.randomUUID().replaceAll('-',''), version:0, title:profile?.title ?? '', city:'',
    description:terms.join('\n'), criteria:terms.filter(t=>t.length<=120).map(t=>rule(t))};
}

export function Portal({owner,profiles,tester}:{owner:boolean;tester:boolean;profiles:JobProfile[]}) {
  const [data,setData]=useState<Overview>({jobs:[],pdf:false});
  const [view,setView]=useState<'jobs'|'manage'|'inbox'|'trial'>(owner?'inbox':tester?'trial':'jobs');
  const trial=view==='trial';
  const [job,select]=useState<Job>();
  const [entries,list]=useState<Entry[]>([]);
  const [report,show]=useState<Report>();
  const [message,tell]=useState('');
  const [error,warn]=useState('');
  const [busy,wait]=useState(false);
  const [query,search]=useState('');
  async function run(work:()=>Promise<void>){
    wait(true); warn(''); tell('');
    try {await work()} catch(e){warn((e as Error).message)} finally {wait(false)}
  }
  async function refresh(){setData(await request<Overview>('/portal'))}
  async function inbox(){list(await request<Entry[]>('/portal/inbox'))}
  useEffect(()=>{void run(owner?inbox:refresh)},[]);
  function go(next:typeof view){
    select(undefined);show(undefined);search('');setView(next);
    void run(next==='inbox'?inbox:refresh);
  }
  const visible=data.jobs.filter(j=>[j.title,j.city,j.description].join(' ').toLowerCase().includes(query.trim().toLowerCase()));
  const endpoint='/portal/inbox/'+report?.id;
  async function review(body?:unknown){
    show(await request<Report>(endpoint,'POST',body??null));
    tell('Mit der aktuellen Stellenfassung geprüft.');
  }
  return <section className="demo portal">
    {owner && <nav className="examples" aria-label="Testumgebung">
      <button disabled={busy} aria-pressed={trial} onClick={()=>go('trial')}>Testumgebung</button>
      <button disabled={busy} aria-pressed={view==='manage'} onClick={()=>go('manage')}>Stellen & Kriterien</button>
      <button disabled={busy} aria-pressed={view==='inbox'} onClick={()=>go('inbox')}>Posteingang</button>
    </nav>}
    {error && <p className="error" role="alert">{error}</p>}
    {message && <p className="notice" role="status">{message}</p>}
    {busy && <p role="status">Lokale Verarbeitung läuft …</p>}
    <fieldset disabled={busy}>
    {view!=='inbox' && !job && !report && <>
      <div className="landscape">
        <svg className="sunrise" viewBox="0 0 500 240" aria-hidden="true" preserveAspectRatio="xMidYMax meet">
          <circle className="rising" cx="265" cy="106" r="75" fill="var(--sun)"/>
          <path fill="#9ab2b8" d="M0 220 132 95 241 166 351 79 500 185V240H0Z"/>
          <path fill="#547983" d="M0 236 114 155 180 190 319 125 500 218V240H0Z"/>
          <path fill="var(--ink)" d="M0 240 136 208 239 168 329 199 420 150 500 206V240Z"/>
          <g className="summit" fill="var(--ink)" stroke="white" strokeWidth="3">
            <circle cx="242" cy="119" r="10"/>
            <path d="M232 172V144L213 124Q210 116 218 117L238 135H246L266 117Q275 116 271 126L252 144V172"/>
          </g>
        </svg>
        <div className="intro"><p className="kicker">{trial?'Testumgebung':view==='jobs'?'Willkommen':'Personalbereich'}</p>
        <h1>{trial?'Dokumentprüfung':view==='jobs'?'Hier beginnt dein nächstes Kapitel.':'Stellen & Kriterien'}</h1>
        <p>{trial?'Wähle eine Stelle und prüfe eine Beispieldatei. Der Bericht bleibt getrennt vom HR-Posteingang.':view==='jobs'?'Entdecke, wo du deine Ideen einbringen kannst.':'Lege pro Stelle fest, nach welchen Begriffen die Unterlagen durchsucht werden.'}</p></div>
      </div>
      {view==='manage' && <label className="tools">Texterkennung für neue Bewerbungen und Tests
        <select value={data.mode??'auto'} onChange={e=>{
          const mode=e.target.value;
          void run(async()=>{await request('/portal/ocr','PUT',{mode});setData({...data,mode});tell('OCR-Einstellung gespeichert.')});
        }}><option value="auto">Automatisch</option><option value="off">Nur PDF-Text</option><option value="ocr">OCR erzwingen (Diagnose)</option></select></label>}
      {view==='manage' && <div className="tools">
        <button className="primary" onClick={()=>select(draft())}>＋ Neue Stelle</button>
        {!!profiles.length && <select aria-label="Profil kopieren" value="" onChange={e=>select(draft(profiles.find(p=>p.id===e.target.value)))}>
          <option value="" disabled>Stellenprofil als Vorlage …</option>
          {profiles.map(p=><option key={p.id} value={p.id}>{p.title}</option>)}</select>}
      </div>}
      <div className="job-search"><h2>Offene Stellen <small>({visible.length})</small></h2>
      <input type="search" aria-label="Stellen suchen" placeholder="Stelle, Ort oder Fachbegriff" value={query} onChange={e=>search(e.target.value)}/></div>
      {view==='jobs' && <p className="apply-lead">Wähle eine Stelle und lade noch heute deine Bewerbung als PDF hoch.</p>}
      {visible.map(j=><button className="vacancy" key={j.id} onClick={()=>{select(j);tell('');warn('')}}>
        <span><small>{j.city}</small><strong>{j.title}</strong></span>
        <span>{view==='jobs'?'Zur Bewerbung':trial?'Test starten':'Kriterien bearbeiten · V'+j.version}</span><span>↗</span></button>)}
      {!busy && !visible.length && <p>Keine passenden Stellen gefunden.</p>}
    </>}
    {job && <button className="text-button" onClick={()=>go(view)}>← Zur Übersicht</button>}
    {job && (view==='jobs'||trial) && <div className="split">
      <article><p className="kicker">{job.city}</p><h1>{job.title}</h1><p className="source">{job.description}</p></article>
      <form className="sheet" onSubmit={e=>{
        e.preventDefault();
        const form=new FormData(e.currentTarget);
        void run(async()=>{
          const files=form.getAll('pdf') as File[];
          if(files.length>3 || files.reduce((s,f)=>s+f.size,0)>5000000) throw Error('Bitte maximal 3 PDFs mit insgesamt 5 MB wählen.');
          const payload={id:job.id,version:job.version,documents:await Promise.all(files.map(encode))};
          if(trial) show(await request<Report>('/portal/trial','POST',{...payload,name:'Testlauf'}));
          else {await request('/portal/apply','POST',payload);tell('Bewerbung eingegangen. HR kann sie jetzt prüfen.');}
          select(undefined);
        });
      }}>
        <h2>{trial?'Testlauf':'Deine Bewerbung'}</h2>
        {trial && <><button type="button" className="primary" onClick={()=>void run(async()=>{
          const response=await fetch('/api/v1/portal/samples/kontrast');
          if(!response.ok)throw Error('Beispiel nicht verfügbar. Bitte neu anmelden.');
          const file=new File([await response.blob()],'kontrast.pdf');
          show(await request<Report>('/portal/trial','POST',{id:job.id,version:job.version,name:'Kontrastbeispiel',documents:[await encode(file)]}));
          select(undefined);
        })}>Kontrastbeispiel prüfen</button>
        <small>Test-PDFs herunterladen · <a download href="/api/v1/portal/samples/technik">Technik</a> · <a download href="/api/v1/portal/samples/vertrieb">Vertrieb</a> · <a download href="/api/v1/portal/samples/kontrast">Kontrast</a></small></>}
        <p>Lokaler Prototyp · Bitte nur fiktive Daten verwenden.</p>
        <label className="upload">Lebenslauf, Anschreiben oder Anlagen
          <input type="file" name="pdf" accept=".pdf,application/pdf" multiple required/>
          <small>1–3 PDFs · zusammen bis 5 MB · je 12 Seiten und 40.000 Zeichen</small>
        </label>
        <small>Wir lesen PDF-Text lokal aus und verwenden je nach Einstellung eine optische Texterkennung (OCR). Die fachliche Prüfung übernimmt HR. Es gibt keine automatische Zu- oder Absage.</small>
        {!trial && <small>HR sieht deine Bewerbung unter einer Bewerbungs-ID. Angaben in deinen PDFs bleiben sichtbar, bis der Server stoppt oder spätestens 24 Stunden vergangen sind.</small>}
        {!data.pdf && <p role="alert">Lokales PDF-Modul fehlt. Der Import benötigt macOS und den PDF-Helfer.</p>}
        <button disabled={!data.pdf} className="primary">{trial?'Dateien prüfen':'Bewerbung einreichen'}</button>
      </form></div>}
    {job && view==='manage' && <Editor job={job} update={select} run={run} tell={tell} saved={async()=>{
        await refresh(); select(undefined); tell('Stelle gespeichert und in der lokalen Bewerberansicht sichtbar.');
    }}/>}
    {view==='inbox' && !report && <>
      <h1>Posteingang</h1><p>Lokaler Gastzugang · bis zum Serverstopp oder maximal 24 Stunden abrufbar.</p>
      <div className="tools"><button className="secondary" onClick={()=>void run(inbox)}>Aktualisieren</button>
      <button className="text-button" disabled={!entries.length} onClick={()=>{if(confirm('Alle Bewerbungen im Gastpostfach löschen? Stellen und Konten bleiben erhalten.'))void run(async()=>{
        await request('/portal/clear-inbox','POST');await inbox();
      })}}>Posteingang leeren</button></div>
      {!entries.length && <p className="notice">Noch keine Bewerbungen.</p>}
      {entries.map(item=><button key={item.id} className="vacancy" onClick={()=>void run(async()=>show(await request<Report>('/portal/inbox/'+item.id)))}>
        <span><small>{item.title}</small><strong>{reference(item.id)}</strong></span><span>Screening öffnen</span><span>↗</span></button>)}
    </>}
    {report && <>
      <button className="text-button" onClick={()=>go(trial?'trial':'inbox')}>← {trial?'Zur Testumgebung':'Posteingang'}</button>
      <h1>{report.id !== undefined ? reference(report.id) : report.name}</h1><p>{report.job.title} · Kriterienversion {report.job.version}</p>
      {!trial && <div className="tools">
        <button className="primary" onClick={()=>void run(()=>review())}>Erneut screenen</button>
        <button className="secondary" onClick={()=>{if(confirm('Diese Bewerbung löschen?'))void run(async()=>{
          await request(endpoint,'DELETE');show(undefined);await inbox();
        })}}>Bewerbung löschen</button>
      </div>}
      <Integrity pages={report.pages}/>
      <p className="notice">Bitte Kontext und Qualifikation selbst prüfen. Ein fehlender Treffer sagt nichts über die Fähigkeiten der Person aus.</p>
      {report.warnings.map(w=><p key={w}>{w}</p>)}
      <div className="split"><article><h2>Fundstellen</h2>
      {report.results.map(r=><div className="finding" key={r.term}>
        <span className="status">{r.required?'Muss':'Kann'}</span> <b>{r.term}</b> {r.aliases.join(', ')}
        {!r.evidence.length && <p>Kein Texttreffer</p>}
        {r.evidence.map(hit=>{
          const p=report.pages[hit.index];
          return <div key={hit.kind}><small>{hit.kind} · Dokument {p.doc}, Seite {p.page}, Zeile {hit.line}</small>
          <blockquote>{hit.quote}</blockquote></div>
        })}
      </div>)}</article>
      <article className="sheet"><h2>Ausgelesener Text</h2>
      {report.pages.map((p,index)=><details key={report.revision+'-'+index} open={index===0}>
        <summary>Dokument {p.doc} · Seite {p.page} · {p.ocr?'OCR prüfen':'PDF-Text'}{p.original!==p.text?' · korrigiert':''}</summary>
        {(p.ocr || p.original.trim().length<40) && <small>Erkennung unsicher oder wenig Text. Bitte mit dem Original vergleichen.</small>}
        {trial?<p className="source">{p.text}</p>:<form onSubmit={e=>{
          e.preventDefault();const text=new FormData(e.currentTarget).get('text');
          void run(()=>review({index,text,revision:report.revision}));
        }}>
        <textarea required aria-label="Seitentext korrigieren" name="text" rows={9} defaultValue={p.text} maxLength={40000}/>
        <button className="secondary">Korrigieren & neu prüfen</button>
        {p.original!==p.text && <details><summary>Ursprüngliche Extraktion</summary><p className="source">{p.original}</p></details>}
        </form>}</details>)}</article></div>
    </>}
    </fieldset>
  </section>;
}

function Editor({job,update,run,tell,saved}:{job:Job;update:(j:Job)=>void;run:(work:()=>Promise<void>)=>Promise<void>;tell:(s:string)=>void;saved:()=>Promise<void>}) {
  const change=(patch:Partial<Job>)=>update({...job,...patch});
  const edit=(index:number,patch:Partial<Rule>)=>change({criteria:job.criteria.map((r,i)=>i===index?{...r,...patch}:r)});
  return <form className="editor" onSubmit={e=>{
    e.preventDefault();
    void run(async()=>{
      const criteria=job.criteria.map(r=>({...r,aliases:r.aliases.map(t=>t.trim()).filter(Boolean)}));
      const words=criteria.flatMap(r=>[r.term,...r.aliases]).map(t=>t.trim().toLowerCase());
      if(new Set(words).size!==words.length)throw Error('Begriffe und Synonyme dürfen nur einmal vorkommen.');
      if(criteria.some(r=>r.aliases.length>5))throw Error('Maximal fünf Synonyme je Kriterium.');
      await request('/portal','PUT',{...job,criteria});await saved();
    });
  }}>
    <h1>{job.version?'Stelle bearbeiten':'Neue Stelle'}</h1>
    <div className="split">
      <label>Stellenbezeichnung<input required maxLength={120} value={job.title} onChange={e=>change({title:e.target.value})}/></label>
      <label>Ort und Arbeitszeit<input required maxLength={120} value={job.city} onChange={e=>change({city:e.target.value})}/></label>
    </div>
    <label>Öffentliche Testbeschreibung<textarea rows={7} required maxLength={40000} value={job.description} onChange={e=>change({description:e.target.value})}/></label>
    <div className="tools"><h2>Screening-Kriterien</h2>
      <button type="button" className="secondary" disabled={!job.description.trim()} onClick={()=>void run(async()=>{
        const {hits}=await request<{hits:{term:string;level:string}[]}>('/extract/text','POST',{text:job.description});
        const known=new Set(job.criteria.flatMap(r=>[r.term,...r.aliases]).map(t=>t.trim().toLowerCase()));
        const added=hits.filter(h=>!known.has(h.term.toLowerCase())).slice(0,30-job.criteria.length);
        change({criteria:[...job.criteria,...added.map(h=>rule(h.term,h.level==='focus'))]});
        tell(added.length?added.length+' Vorschläge ergänzt. Bitte vor dem Speichern prüfen.':'Keine weiteren Vorschläge aus den konfigurierten Begriffen.');
      })}>Aus Beschreibung ableiten</button>
    </div>
    <p>Aktive Begriffe werden in allen Dokumenten gesucht. Synonyme durch Kommas trennen. Muss und Kann dienen der Orientierung.</p>
    {job.criteria.map((r,i)=><div className="criterion" key={i}>
      <label><input type="checkbox" checked={r.active} onChange={e=>edit(i,{active:e.target.checked})}/> Aktiv</label>
      <input required aria-label={'Begriff '+(i+1)} placeholder="Begriff" maxLength={120} value={r.term} onChange={e=>edit(i,{term:e.target.value})}/>
      <input aria-label={'Synonyme '+(i+1)} placeholder="Synonyme (optional)" value={r.aliases.join(',')} onChange={e=>edit(i,{aliases:e.target.value.split(',')})}/>
      <select aria-label={'Priorität '+(i+1)} value={r.required?'Muss':'Kann'} onChange={e=>edit(i,{required:e.target.value==='Muss'})}><option>Muss</option><option>Kann</option></select>
      <button type="button" className="secondary" aria-label={'Begriff '+(i+1)+' entfernen'} onClick={()=>change({criteria:job.criteria.filter((_,k)=>k!==i)})}>×</button>
    </div>)}
    <div className="tools">
      <button type="button" className="secondary" disabled={job.criteria.length>=30} onClick={()=>change({criteria:[...job.criteria,rule()]})}>＋ Begriff hinzufügen</button>
      <button className="primary" disabled={!job.criteria.some(r=>r.active)}>Version {job.version+1} im Testportal speichern</button>
    </div>
  </form>;
}
