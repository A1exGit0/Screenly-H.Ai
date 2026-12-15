// Fixed synthetic fixture only. Never export the inbox or user uploads.
import {execFileSync} from 'node:child_process';
import {readFileSync,writeFileSync} from 'node:fs';
import {deflateSync,crc32} from 'node:zlib';
import {strict as assert} from 'node:assert';
const [page]=JSON.parse(execFileSync('.app-data/read-pdf',['auto'],{input:readFileSync('backend/samples/kontrast.pdf')}));
const {checked,faint,sample}=page.visual;
const {min,max,width,height,line}=sample;
assert(max>min && faint===1);
const pixels=Buffer.from(sample.pixels,'base64');
assert.equal(pixels.length,width*height);
const uint=n=>{const b=Buffer.alloc(4);b.writeUInt32BE(n);return b};
function chunk(tag,data){
  const payload=Buffer.concat([Buffer.from(tag),data]);
  return Buffer.concat([uint(data.length),payload,uint(crc32(payload))]);
}
function png(enhance){
  const rows=Buffer.alloc((width+1)*height);
  pixels.forEach((v,i)=>{rows[i+1+Math.floor(i/width)]=enhance?Math.round((v-min)*255/(max-min)):v});
  return 'data:image/png;base64,'+Buffer.concat([Buffer.from('89504e470d0a1a0a','hex'),
    chunk('IHDR',Buffer.concat([uint(width),uint(height),Buffer.from([8,0,0,0,0])])),
    chunk('IDAT',deflateSync(rows)),chunk('IEND',Buffer.alloc(0))]).toString('base64');
}
const logo=readFileSync('frontend/public/morgen.svg','base64');
writeFileSync('docs/Kontrastdemo.html',`<!doctype html><html lang="de"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'">
<title>Screenly-H.Ai · Dokumentprüfung</title>
<style>
*{box-sizing:border-box}body{background:#edf3f3;color:#123d49;font:17px/1.5 system-ui;margin:0}
main{width:min(920px,92%);margin:4vh auto}header,footer,.row{display:flex;align-items:center;gap:12px;flex-wrap:wrap}
header{font-weight:750;font-size:21px}header span{margin-left:auto;font-size:13px;font-weight:500}
h1{font:normal clamp(38px,5.5vw,62px)/1.07 Georgia;letter-spacing:-.04em;margin:36px 0 12px}
p{max-width:740px}section{margin:28px 0;background:white;padding:clamp(18px,4vw,36px);border-radius:20px}
small{font-size:14px}figure{margin:30px 0}figure img{display:block;width:min(100%,660px);margin:20px auto}
figcaption{font-size:14px;font-weight:650}summary{cursor:pointer;background:#123d49;color:white;border-radius:10px;padding:13px 20px}
details[open] summary{background:#ffb332;color:#123d49}
.row{justify-content:space-between;border-bottom:1px solid #d5e0e1;padding-bottom:15px}
footer{border-left:4px solid #ffb332;padding-left:16px;margin-bottom:30px}
</style><main><header><img width="54" alt="" src="data:image/svg+xml;base64,${logo}">Screenly-H.Ai<span>Offline-Demo · Fiktiver Lebenslauf</span></header>
<h1>Was steht in der blassen Zeile?</h1>
<p>Die PDF-Textschicht enthält einen Satz, der beim Lesen leicht untergeht. Screenly markiert den Bereich und zeigt, was eine Kontrastverstärkung sichtbar macht.</p>
<section><div class="row"><b>Seite 1 · Zeile ${line}</b><small>${checked} Bereiche geprüft · ${faint} kontrastarm</small></div>
<figure><figcaption>Gerenderter Ausschnitt · Grauwerte ${min} bis ${max}</figcaption><img alt="Blasse Schrift auf weißem Grund" src="${png(false)}"></figure>
<details><summary>Kontrastvergleich ein- und ausblenden</summary>
<figure><figcaption>Dieselben Bildpunkte · Grauwerte 0 bis 255</figcaption><img alt="Projektwerkstatt · Dokumentation im Team" src="${png(true)}"></figure>
<p>Der Satz ist eine harmlose Projektangabe. Das zeigt, warum HR einen Hinweis prüfen muss, bevor es daraus Schlüsse zieht.</p></details></section>
<footer>Die Prüfung läuft lokal. Die Auffälligkeit beeinflusst weder die Suchkriterien noch die fachliche Bewertung.</footer>
<small>Gespeichertes Ergebnis für kontrast.pdf · Keine Live-OCR und kein Nachweis einer Manipulation.</small></main></html>`);
