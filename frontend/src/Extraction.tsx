import {useEffect, useState} from 'react';
import {request} from './api';

type Settings = {enabled:boolean; normal:string[]; focus:string[]; pdf:boolean};
type Location = {page:number; line:number; ocr:boolean};
type Preview = {
  hits:(Location & {term:string; level:string; quote:string})[];
  warnings:(Location & {reason:string})[];
  warning_count:number;
  pages:{text:string;ocr:boolean}[];
};
const words = (s:string) => s.split('\n').map(x=>x.trim()).filter(Boolean);
const locationLabel = (h:Location) => 'S. '+h.page+' · Zeile '+h.line+(h.ocr?' · OCR prüfen':'');

export function Extraction({owner, add}:{owner:boolean; add:(items:string[])=>void}) {
  const [settings,setSettings]=useState<Settings>();
  const [text,setText]=useState('');
  const [file,setFile]=useState<File>();
  const [sections,setSections]=useState(false);
  const [ocr,setOcr]=useState(false);
  const [result,setResult]=useState<Preview>();
  const [selected,setSelected]=useState<string[]>([]);
  const [busy,setBusy]=useState(false);
  const [message,setMessage]=useState('');
  useEffect(()=>{request<Settings>('/extraction-rules').then(setSettings).catch(e=>setMessage(e.message));},[]);
  function reset(){setResult(undefined);setSelected([]);setMessage('');}
  async function run(action:()=>Promise<void>){
    reset();setBusy(true);
    try {await action();} catch(e){setMessage((e as Error).message);} finally{setBusy(false);}
  }
  async function analyse(){
    if(file && file.size>5000000) throw new Error('Das PDF darf höchstens 5 MB groß sein.');
    const data=await request<Preview>((file?'/extract/pdf?force_ocr='+ocr+'&':'/extract/text?')+'sections='+sections,'POST',file??{text});
    setResult(data);
    setSelected([]);
  }
  return <details className="extract">
    <summary>Aus Stellenbeschreibung übernehmen</summary>
    {message && <p role="status">{message}</p>}
    {settings && <fieldset disabled={busy}>
      {owner && <details><summary>Extraktion konfigurieren · Owner</summary>
        <label><input type="checkbox" checked={settings.enabled} onChange={e=>{reset();setSettings({...settings,enabled:e.target.checked});}}/> Extraktion aktiv</label>
        <p className="muted">Ein Fachbegriff pro Zeile, maximal 30. Keine Anweisungen oder persönlichen Merkmale. Gilt nach dem Speichern für alle lokalen Konten.</p>
        {(['focus','normal'] as const).map(key=><label key={key}>{key==='focus'?'Besonders beachten':'Regulär beachten'}
          <textarea rows={4} value={settings[key].join('\n')} onChange={e=>{reset();setSettings({...settings,[key]:e.target.value.split('\n')});}}/></label>)}
        <button type="button" className="secondary" onClick={()=>run(async()=>{
          const {normal,focus,enabled}=settings;
          setSettings(await request<Settings>('/extraction-rules','PUT',{normal:words(normal.join('\n')),focus:words(focus.join('\n')),enabled}));
          setMessage('Regeln gespeichert.');
        })}>Regeln speichern</button>
      </details>}
      {!settings.enabled ? <p>Extraktion deaktiviert.</p> : <>
        <label><input type="checkbox" checked={sections} onChange={e=>{reset();setSections(e.target.checked);}}/> Kriterien direkt aus der Stellenbeschreibung statt aus Stichwörtern ableiten</label>
        {sections && <p className="muted">Erkennt Listen mit „- “ unter „Anforderungen“, „Muss“ oder „Kann“. Freitext bitte manuell prüfen.</p>}
        <label>Stellenbeschreibung als Text<textarea disabled={!!file} rows={5} value={text} maxLength={40000} placeholder="Wir suchen Erfahrung im B2B-Vertrieb und mit CRM." onChange={e=>{reset();setText(e.target.value);}}/></label>
        {settings.pdf ? <label>Oder PDF auswählen (max. 5 MB, 12 Seiten)
          <input type="file" accept="application/pdf" onChange={e=>{reset();setFile(e.target.files?.[0]);}}/></label> : <p>PDF-Modul nicht installiert. Bitte Text einfügen.</p>}
        {file && <label><input type="checkbox" checked={ocr} onChange={e=>{reset();setOcr(e.target.checked);}}/> OCR auch bei vorhandener Textschicht erzwingen</label>}
        <button type="button" className="secondary" disabled={!file&&!text.trim()} onClick={()=>run(analyse)}>{busy?'Verarbeitung …':'Kriterien automatisch vorschlagen'}</button>
      </>}
      {result && <>
        {!!result.warning_count && <div className="error">{result.warning_count} Prüfhinweise · Zeilen nicht übernommen
          {result.warnings.map(w=><p key={locationLabel(w)}>{locationLabel(w)}: {w.reason}</p>)}</div>}
        <details><summary>Extrahierten Text prüfen</summary>{result.pages.map((p,i)=><div key={i}><b>Seite {i+1}{p.ocr?' · OCR':''}</b><ol>{p.text.split(/\r\n?|\n/).map((l,j)=><li key={j}>{l}</li>)}</ol></div>)}</details>
        <p>{result.hits.length} Vorschläge · Nur ausgewählte Begriffe werden in den Entwurf kopiert.</p>
        {result.hits.map(h=><label className="hit" key={h.term}>
          <input type="checkbox" checked={selected.includes(h.term)} onChange={e=>setSelected(e.target.checked?[...selected,h.term]:selected.filter(t=>t!==h.term))}/>
          {h.level==='focus'?' Schwerpunkt: ':' '}{h.term} · {locationLabel(h)}
          <small>{h.quote}</small>
        </label>)}
        <button type="button" className="primary" disabled={!selected.length} onClick={()=>{
          add(result.hits.filter(h=>selected.includes(h.term)).map(h=>(h.level==='focus'?'Schwerpunkt: ':'')+h.term));
          setSelected([]);
        }}>Auswahl übernehmen</button>
      </>}
    </fieldset>}
  </details>;
}
