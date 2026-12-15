import { useEffect, useState } from 'react';
import { request } from './api';
import './traffic.css';

type Entry = {id:string; time:string; method:string; route:string; status:number; ms:number; failed:boolean};
type Snapshot = {now:string; started:string; total:number; events:Entry[]; polls:Entry[]};
const format = new Intl.DateTimeFormat('de-DE', {
  day:'2-digit', month:'2-digit', year:'numeric', hour:'2-digit', minute:'2-digit',
  second:'2-digit', fractionalSecondDigits:3,
});
const stamp = (value:string) => format.format(new Date(value));
const isError = (e:Entry) => e.failed || e.status >= 400;
const size = 25;

export function Traffic() {
  const [data,setData] = useState<Snapshot>();
  const [error,setError] = useState('');
  const [live,setLive] = useState(true);
  const [refresh,setRefresh] = useState(0);
  const [minutes,setMinutes] = useState(15);
  const [filter,setFilter] = useState('');
  const [group,setGroup] = useState('all');
  const [page,setPage] = useState(0);
  useEffect(() => {
    let active = true;
    let timer:number;
    async function load() {
      try {
        const next = await request<Snapshot>('/traffic');
        if (active) { setData(next); setError(''); }
      } catch (e) {
        if (active) setError(e instanceof Error ? e.message : 'Abruf fehlgeschlagen');
      } finally {
        if (active && live) timer = window.setTimeout(load, 3000);
      }
    }
    if (live) void load();
    return () => {active=false; window.clearTimeout(timer);};
  }, [live, refresh]);

  const now = Date.parse(data?.now ?? '');
  const rows = (group==='polls' ? data?.polls : data?.events)?.filter(e =>
    now-Date.parse(e.time) < minutes*60000 &&
    (group!=='errors' || isError(e)) &&
    [e.method,e.route,e.id,String(e.status)].join(' ').toLowerCase().includes(filter.trim().toLowerCase())
  ) ?? [];
  const bins = Array.from({length:30},()=>({count:0,errors:0}));
  for (const e of rows) {
    const bin = bins[Math.min(29,29-Math.floor((now-Date.parse(e.time))/(minutes*2000)))];
    bin.count++;
    if (isError(e)) bin.errors++;
  }
  const peak = Math.max(1,...bins.map(b=>b.count));
  const times = rows.map(e=>e.ms).sort((a,b)=>a-b);
  const last = Math.max(0,Math.ceil(rows.length/size)-1);
  const current = Math.min(page,last);
  const duration = (n:number) => rows.length ? n.toLocaleString('de-DE',{maximumFractionDigits:2})+' ms' : '–';
  return <section className="traffic content">
    <div className="detail-header"><h1>Anfrageprotokoll</h1>
      <button disabled={!data} className="secondary" onClick={()=>setLive(!live)}>{live?'Live pausieren':'Live fortsetzen'}</button>
    </div>
    <p className="muted">{data && <>Stand: {stamp(data.now)} · </>}{live?'Aktualisierung alle 3 Sekunden':'Pausiert'} · Ortszeit</p>
    {error && <div role="alert" className="error">{error} · Daten nicht aktuell.</div>}
    <div className="tools">
      <input type="search" aria-label="Anfragen durchsuchen" placeholder="Route, Status oder ID suchen" value={filter} onChange={e=>{setFilter(e.target.value); setPage(0);}}/>
      <select aria-label="Anfragetyp" value={group} onChange={e=>{setGroup(e.target.value);setPage(0);}}>
        <option value="all">App-Anfragen</option><option value="errors">Nur Fehler</option><option value="polls">Dashboard-Abrufe</option>
      </select>
      <select aria-label="Zeitraum" value={minutes} onChange={e=>{setMinutes(Number(e.target.value));setPage(0);}}>
        <option value={15}>15 Minuten</option><option value={60}>1 Stunde</option><option value={1440}>24 Stunden</option>
      </select>
      <button className="secondary" onClick={()=>{setLive(true);setRefresh(r=>r+1);}}>{live?'Aktualisieren':'Aktualisieren & starten'}</button>
    </div>
    {data && <>
      <div className="metrics">{[
        ['Anfragen',rows.length],['Fehler (4xx/5xx, Abbruch)',rows.filter(isError).length],
        ['Ø Serverzeit',duration(times.reduce((a,b)=>a+b,0)/times.length)],
        ['95. Perzentil',duration(times[Math.ceil(times.length*.95)-1])],
      ].map(([label,value])=><div key={label}><small>{label}</small><strong>{value}</strong></div>)}</div>
      <div className="panel">
        <h2>Anfragen pro {minutes===15?'30 Sekunden':minutes===60?'2 Minuten':'48 Minuten'}</h2>
        <p className="muted">Petrol: ohne Fehler · Gelb: Fehler · Höchstwert: {Math.max(...bins.map(b=>b.count))}</p>
        <div className="bars">{bins.map((b,i)=><div key={i} title={stamp(new Date(now-(30-i)*minutes*2000).toISOString())+' · '+b.count+' Anfragen, '+b.errors+' Fehler'}>
          <progress max={peak} value={b.count} aria-label={'Intervall '+(i+1)+': '+b.count+' Anfragen, '+b.errors+' Fehler'}/>
          <progress aria-hidden="true" max={peak} value={b.errors}/>
        </div>)}</div>
        <div className="section-heading muted"><span>−{minutes} min</span><span>Stand der Abfrage</span></div>
      </div>
      <div className="panel logs">
        <div className="section-heading"><h2>Einzelne Aufrufe</h2><small>Neueste zuerst</small></div>
        <div className="scroll"><table><thead><tr>{['Datum und Uhrzeit','Methode','Route','Status','Dauer','Anfrage-ID'].map(h=><th key={h}>{h}</th>)}</tr></thead>
          <tbody>{rows.slice(current*size,(current+1)*size).map(e=><tr key={e.id}>
            <td>{stamp(e.time)}</td><td>{e.method}</td><td><code>{e.route}</code></td>
            <td><b className={isError(e)?'bad':'good'}>{e.status}{e.failed?' · Abbruch':''}</b></td>
            <td>{duration(e.ms)}</td><td><code>{e.id}</code></td>
          </tr>)}</tbody></table></div>
        {!rows.length && <p>Keine Anfragen für diese Auswahl.</p>}
        {last>0 && <div className="actions"><button className="secondary" disabled={!current} onClick={()=>setPage(current-1)}>Zurück</button>{current+1} / {last+1}<button className="secondary" disabled={current===last} onClick={()=>setPage(current+1)}>Weiter</button></div>}
      </div>
      <p className="muted">{data.total} App-Anfragen seit Serverstart ({stamp(data.started)}). Statistik und Liste zeigen die gefilterten Einträge aus den letzten 2.000 App-Anfragen oder 100 Dashboard-Abrufen. Nur im Arbeitsspeicher, beim Neustart gelöscht.</p>
    </>}
  </section>;
}
