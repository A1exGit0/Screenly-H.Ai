import { useState, useRef } from 'react';
import { request } from './api';

export function Login(){
  const dialog=useRef<HTMLDialogElement>(null);
  const [message,setMessage]=useState('');
  const [busy,setBusy]=useState(false);
  return <>
    <button className="primary login-link" onClick={()=>dialog.current?.showModal()}>HR-Anmeldung <span aria-hidden="true">↗</span></button>
    <dialog ref={dialog} aria-labelledby="login-title" onClose={()=>setMessage('')}>
      <button className="close" aria-label="Schließen" onClick={()=>dialog.current?.close()}>×</button>
      <form onSubmit={async e=>{
        e.preventDefault();
        const form=new FormData(e.currentTarget);
        setBusy(true);
        try {
          await request('/login','POST',{name:form.get('name'),password:form.get('password')});
          location.reload();
        } catch(err) {setMessage((err as Error).message);setBusy(false);}
      }}>
        <h2 id="login-title">Lokale Anmeldung</h2>
        <p>Öffne deine gespeicherten Stellenprofile mit deinem lokalen Konto.</p>
        <label>Benutzername<input name="name" autoComplete="username" required maxLength={48}/></label>
        <label>Passwort<input type="password" name="password" autoComplete="current-password" required maxLength={128}/></label>
        {message && <p role="alert" className="error">{message}</p>}
        <button className="primary wide" disabled={busy}>{busy?'Anmeldung läuft …':'Anmelden'}</button>
        <details><summary>Noch kein Konto?</summary>Die lokale Einrichtung ist in der README unter „Anmeldung und Demo“ beschrieben.</details>
      </form>
    </dialog>
  </>;
}
