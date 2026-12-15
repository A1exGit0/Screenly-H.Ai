import { brand } from './brand';
import { Extraction } from './Extraction';
import { Portal } from './Portal';
import { Login } from './Demo';
import { Traffic } from './Traffic';
import { useEffect, useState, type FormEvent } from 'react';
import { createRoot } from 'react-dom/client';
import { api, connect, request, type JobProfile } from './api';
import './styles.css';
import './workspace.css';

function Label({ confirmed }: { confirmed: boolean }) {
  return <span className={`status ${confirmed ? 'complete' : ''}`}>{confirmed ? 'Bestätigt' : 'Entwurf'}</span>;
}

function App() {
  const [role,setRole] = useState('test');
  const [home,resetHome] = useState(0);
  const [demo,setDemo] = useState(false);
  const [monitor, setMonitor] = useState(false);
  const [profiles, setProfiles] = useState<JobProfile[]>([]);
  const [selected, setSelected] = useState<string | null>(null);
  const [ready, setReady] = useState(false);
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const [creating, setCreating] = useState(false);
  const [title, setTitle] = useState('');
  const [requirements, setRequirements] = useState<string[]>(['']);
  const [editing, setEditing] = useState<string | null>(null);
  const [editText, setEditText] = useState('');

  useEffect(() => {
    let active = true;
    connect().then(role => {
      if(active) { setRole(role); setDemo(role !== 'user'); }
      return role === 'test' || role === 'tester' ? [] : api.list();
    }).then(items => {
      if (active) { setProfiles(items); setSelected(items[0]?.id ?? null); setReady(true); }
    }).catch(err => { if (active) setError(err.message); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, []);

  const profile = profiles.find(item => item.id === selected);
  const count = profile?.requirements.filter(item => item.confirmed).length ?? 0;
  function apply(updated: JobProfile) {
    setProfiles(items => items.some(item => item.id === updated.id)
      ? items.map(item => item.id === updated.id ? updated : item) : [updated, ...items]);
    setSelected(updated.id);
  }

  async function act(work: () => Promise<JobProfile>, after?: () => void) {
    setError(''); setBusy(true);
    try { apply(await work()); after?.(); } catch (err) {
      setError(err instanceof Error ? err.message : 'Ein unerwarteter Fehler ist aufgetreten.');
    } finally { setBusy(false); }
  }

  function create(event: FormEvent) {
    event.preventDefault();
    void act(() => api.create(title, requirements), () => {
      setCreating(false); setTitle(''); setRequirements(['']);
    });
  }

  return (
    <div className="app-shell">
      <header className="header">
        <button className="brand" aria-label="Startseite · Stellenübersicht" disabled={!ready || busy} onClick={()=>{setMonitor(false);setDemo(true);resetHome(n=>n+1);}}>
          <img src={brand.logo} alt="" width="44" height="44"/>{brand.company || brand.name}
        </button>
        {ready && (role==='owner'||role==='user') && <nav aria-label="Arbeitsbereiche" className="areas">
          <button disabled={busy} aria-pressed={!demo&&!monitor} onClick={()=>{setDemo(false);setMonitor(false);}}>Stellenprofile</button>
          <button disabled={busy} aria-pressed={demo} onClick={()=>{setDemo(true);setMonitor(false);}}>Bewerbungsportal</button>
          {role==='owner' && <button disabled={busy} aria-pressed={monitor} onClick={()=>{setDemo(false);setMonitor(true);}}>Anfrageprotokoll</button>}
        </nav>}
        <div className="account">
          <span className="identity">{loading ? 'Verbinden …' : !ready ? 'Nicht verbunden' : role==='owner'?'Owner':role==='user'?'User':role==='tester'?'Testuser':'Gastzugang'}</span>
          {ready && (role==='test' ? <Login/> : <button className="text-button" disabled={busy} onClick={()=>request('/logout','POST').then(()=>location.reload()).catch(()=>window.alert('Abmeldung fehlgeschlagen. Bitte neu laden.'))}>Abmelden</button>)}
        </div>
      </header>
      <main className={monitor || demo ? "monitor-page" : "workspace"}>
        {demo ? <Portal tester={role==="tester"} key={home} owner={role==="owner"} profiles={profiles} /> : monitor ? <Traffic /> : <>
        <aside className="sidebar">
          <div className="sidebar-title"><span>Stellenprofile</span><span className="count">{profiles.length}</span></div>
          <button className="primary wide" disabled={!ready || busy} onClick={() => { setCreating(true); setEditing(null); setError(''); }}>＋ Neues Stellenprofil</button>
          <nav aria-label="Stellenprofile" className="profile-list">
            {profiles.map(item => <button key={item.id} className={`profile-link ${!creating && item.id === selected ? 'active' : ''}`} disabled={busy} onClick={() => { setSelected(item.id); setCreating(false); setEditing(null); setError(''); }}><span className="profile-name">{item.title}</span><Label confirmed={item.status === 'confirmed'} /></button>)}
          </nav>
        </aside>
        <section className="content" aria-label="Arbeitsbereich">
          {error && <div role="alert" className="error">{error}</div>}
          {!ready && !loading && <button className="secondary" onClick={() => location.reload()}>Erneut verbinden</button>}
          {loading && <p role="status">Lokaler Arbeitsplatz wird geladen…</p>}
          {creating && ready ? <form className="panel form" onSubmit={create}>
            <h1>Neues Stellenprofil</h1>
            <Extraction owner={role==='owner'} add={items=>{
              const merged = [...new Set([...requirements.filter(r=>r.trim()),...items])];
              if (merged.length>30) {setError('Maximal 30 Anforderungen. Bitte weniger auswählen.');return;}
              setError('');setRequirements(merged);
            }}/>
            <label htmlFor="title">Stellenbezeichnung</label>
            <input id="title" maxLength={120} required value={title} onChange={event => setTitle(event.target.value)} placeholder="z. B. Backend-Entwickler" />
            <div className="section-heading"><h2>Fachliche Anforderungen</h2><span className="muted">{requirements.length} / 30</span></div>
            {requirements.map((value, index) => <div className="form-row" key={index}><div className="field"><label htmlFor={`requirement-${index}`}>Anforderung {index + 1}</label><textarea id={`requirement-${index}`} rows={2} maxLength={500} required value={value} onChange={event => setRequirements(items => items.map((item, i) => i === index ? event.target.value : item))} placeholder="Eine überprüfbare fachliche Anforderung" /></div>{requirements.length > 1 && <button type="button" className="icon-button" aria-label={`Anforderung ${index + 1} entfernen`} onClick={() => setRequirements(items => items.filter((_, i) => i !== index))}>×</button>}</div>)}
            <button type="button" className="secondary" disabled={requirements.length >= 30 || busy} onClick={() => setRequirements(items => [...items, ''])}>＋ Anforderung hinzufügen</button>
            <div className="actions"><button type="button" className="secondary" disabled={busy} onClick={() => setCreating(false)}>Abbrechen</button><button type="submit" className="primary" disabled={busy}>Entwurf speichern</button></div>
          </form> : profile && ready ? <>
            <div className="detail-header"><div><div className="breadcrumb">Stellenprofile / Version {profile.version}</div><h1>{profile.title}</h1><button type="button" className="text-button" disabled={!!editing || busy} onClick={()=>window.print()}>Profil drucken / als PDF sichern</button></div><Label confirmed={profile.status === 'confirmed'} /></div>
            {profile.status === 'draft' && (editing === 'title' ? <form className="edit-row" onSubmit={event => { event.preventDefault(); void act(() => api.rename(profile.id, editText), () => setEditing(null)); }}><label className="visually-hidden" htmlFor="edit-title">Stellenbezeichnung</label><input id="edit-title" value={editText} required maxLength={120} onChange={event => setEditText(event.target.value)} /><button className="primary" disabled={busy}>Speichern</button><button type="button" className="secondary" disabled={busy} onClick={() => setEditing(null)}>Abbrechen</button></form> : <button className="text-button" disabled={busy} onClick={() => { setEditing('title'); setEditText(profile.title); }}>Stellenbezeichnung bearbeiten</button>)}
            <div className="panel">
              <div className="section-heading"><h2>Fachliche Anforderungen</h2><span className="summary">{count} von {profile.requirements.length} bestätigt</span></div>
              <progress max={profile.requirements.length} value={count} aria-label="Bestätigte Anforderungen" />
              <ul className="requirements">{profile.requirements.map((requirement, index) => <li key={requirement.id} className="requirement">
                <span className={`indicator ${requirement.confirmed ? 'checked' : ''}`} aria-hidden="true">{requirement.confirmed ? '✓' : index + 1}</span>
                <div className="requirement-body">{editing === requirement.id ? <form onSubmit={event => { event.preventDefault(); void act(() => api.editRequirement(profile.id, requirement.id, editText), () => setEditing(null)); }}><label className="visually-hidden" htmlFor="edit-requirement">Anforderung bearbeiten</label><textarea id="edit-requirement" rows={2} required maxLength={500} value={editText} onChange={event => setEditText(event.target.value)} /><div className="actions"><button className="primary" disabled={busy}>Speichern</button><button type="button" className="secondary" disabled={busy} onClick={() => setEditing(null)}>Abbrechen</button></div></form> : <><p>{requirement.description}</p><small className="muted">{requirement.confirmed ? 'Fachlich bestätigt' : 'Noch zu prüfen'}</small></>}</div>
                {profile.status === 'draft' && editing !== requirement.id && <div className="requirement-actions"><button className="text-button" disabled={busy} onClick={() => { setEditing(requirement.id); setEditText(requirement.description); }}>Bearbeiten</button>{!requirement.confirmed && <button className="secondary" disabled={busy} onClick={() => void act(() => api.confirmRequirement(profile.id, requirement.id))}>Bestätigen</button>}</div>}
              </li>)}</ul>
              {profile.status === 'draft' ? <div className="footer-actions"><p className="muted">Bestätigte Profilfassungen sind unveränderlich.</p><button className="primary" disabled={busy || count !== profile.requirements.length || editing !== null} onClick={() => void act(() => api.confirm(profile.id))}>Profil bestätigen</button></div> : <p className="success-message">Dieses Stellenprofil ist bestätigt. Die Dokumentenanalyse folgt in einem späteren Entwicklungsschritt.</p>}
            </div>
          </> : !loading && ready && <div className="empty"><h1>Welche Stelle möchtest du besetzen?</h1><p>Lege eine Stelle an und definiere die fachlichen Anforderungen, die später anhand von Bewerbungsunterlagen geprüft werden.</p><button className="primary" onClick={() => setCreating(true)}>Stellenprofil erstellen</button></div>}
        </section>
        </>}
      </main>

    </div>
  );
}

const root = document.getElementById('root');
if (root) createRoot(root).render(<App />);
