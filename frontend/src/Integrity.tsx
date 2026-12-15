import {useEffect,useRef} from 'react';

type Strip = {pixels:string; width:number; height:number; min:number; max:number; line:number};
export type Page = {text:string; original:string; ocr:boolean; doc:number; page:number;
  consistency?:'different'|'similar'|'unavailable';
  visual?:{checked:number; skipped:number; faint:number; sample:Strip|null}};

function Region({sample,enhanced}:{sample:Strip;enhanced:boolean}) {
  const ref=useRef<HTMLCanvasElement>(null);
  useEffect(()=>{
    const ctx=ref.current?.getContext('2d');
    if(!ctx)return;
    const {width,height,min,max}=sample;
    const pixels=atob(sample.pixels);
    const image=ctx.createImageData(width,height);
    for(let i=0;i<pixels.length;i++){
      const v=pixels.charCodeAt(i);
      const gray=enhanced && max>min ? 255*(v-min)/(max-min) : v;
      image.data.set([gray,gray,gray,255],4*i);
    }
    ctx.putImageData(image,0,0);
  },[sample,enhanced]);
  return <figure><figcaption>{enhanced?'Kontrast verstärkt':'Gerenderter Ausschnitt'}</figcaption>
    <canvas ref={ref} width={sample.width} height={sample.height} aria-label="PDF-Zeilenausschnitt"/></figure>;
}

export function Integrity({pages}:{pages:Page[]}) {
  return <section className="integrity">
    <p className="kicker">Technische Prüfung · lokal</p>
    <h2>Text und Darstellung</h2>
    <p>Schwacher Kontrast kann durch das Layout entstehen. Die Hinweise haben keinen Einfluss auf die fachliche Bewertung.</p>
    {pages.map(({visual:v,doc,page,consistency,ocr},i)=><div className="audit" key={i}>
      <strong>Dokument {doc} · Seite {page}</strong>
      <p>{v ? v.checked+' Textbereiche geprüft · '+v.faint+' kontrastarm'+(v.skipped?' · '+v.skipped+' übersprungen':'') :
        ocr?'Scan mit OCR · keine Textschicht zum Vergleich':'Bildprüfung nicht verfügbar'}</p>
      {v?.sample && <>
        <p>Zeile {v.sample.line} der PDF-Textschicht · Grauwertspanne {v.sample.min}–{v.sample.max} von 255</p>
        <div className="pair"><Region sample={v.sample} enhanced={false}/><Region sample={v.sample} enhanced/></div>
      </>}
      <small>{consistency ? {different:'Textschicht und OCR weichen voneinander ab. Bitte vergleichen.',similar:'Textschicht und OCR stimmen weitgehend überein.',unavailable:'OCR-Vergleich nicht verfügbar. Bitte Darstellung manuell prüfen.'}[consistency] : ocr?'OCR-Text bitte prüfen.':'Kein zusätzlicher OCR-Vergleich durchgeführt.'}</small>
    </div>)}
  </section>;
}
