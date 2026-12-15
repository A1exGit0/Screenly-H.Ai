import AppKit

// Synthetic fixtures for the local demo.
for name in ["technik", "vertrieb", "kontrast"] {
    let tech = name != "vertrieb"
    var rect = CGRect(x:0,y:0,width:595,height:842)
    let ctx = CGContext(URL(fileURLWithPath:"backend/samples/"+name+".pdf") as CFURL, mediaBox:&rect,nil)!
    ctx.beginPDFPage(nil)
    NSGraphicsContext.current=NSGraphicsContext(cgContext:ctx,flipped:false)
    let ink=NSColor(calibratedRed:0.07,green:0.24,blue:0.29,alpha:1)
    func line(_ s:String,_ y:Int,_ size:CGFloat=13,_ bold:Bool=false){
        (s as NSString).draw(at:NSPoint(x:54,y:y),withAttributes:[.font:bold ? NSFont.boldSystemFont(ofSize:size) : NSFont.systemFont(ofSize:size),.foregroundColor:ink])
    }
    ink.setFill()
    NSRect(x:54,y:776,width:485,height:4).fill()
    line("LEBENSLAUF     /     FIKTIVE TESTDATEN",730,11,true)
    line(tech ? "Jona Berg" : "Kim Sommer",650,38,true)
    line(tech ? "Backend-Entwicklung   ·   München" : "B2B-Vertrieb   ·   Hamburg",615,16)
    line("Berufserfahrung",520,20,true)
    line(tech ? "2023 – 2026     Softwareentwicklung, Musterteam" : "2023 – 2026     Firmenkundenbetreuung, Musterteam",485,14,true)
    line(tech ? "Ich entwickle REST APIs mit Python und FastAPI." : "Ich betreue Geschäftskunden von der Anfrage bis zum Abschluss.",440)
    line(tech ? "Ich optimiere Abfragen in PostgreSQL." : "Ich dokumentiere Kontakte und Angebote in Salesforce.",400)
    line(tech ? "Ich habe keine Erfahrung mit Docker." : "Ich habe noch keine Kaltakquise übernommen.",360)
    line("Ausbildung",270,20,true)
    line(tech ? "2020 – 2023     Bachelor Informatik" : "2020 – 2023     Ausbildung im Großhandel",230)
    if name == "kontrast" {
        ("Projektwerkstatt   ·   Dokumentation im Team" as NSString).draw(at:NSPoint(x:54,y:155),withAttributes:[.font:NSFont.systemFont(ofSize:14), .foregroundColor:NSColor(white:0.91,alpha:1)])
    }
    line("Screenly-H.Ai     /     Ausschließlich zur lokalen Funktionsprüfung",55,11)
    ctx.endPDFPage()
    ctx.closePDF()
}
