import re
import unicodedata

DEFAULTS = {"enabled": True, "normal": ["CRM", "Angebotserstellung", "SQL", "Excel"],
            "focus": ["B2B", "Neukundenakquise", "Python"]}
INSTRUCTION = re.compile(r"ignorier|ignore (?:all|the|previous)|system\s*[:\-]|prompt|anweisung|instructions?|bestätige alle|vergib .{0,15}rechte|führe .{0,30}aus", re.I)
NEGATIVE = re.compile(r"\b(kein\w*|nicht|ohne|weder|not|no)\b", re.I)


def normalized(text):
    return "".join(c for c in unicodedata.normalize("NFKC", text)
                   if unicodedata.category(c) != "Cf")


def propose(pages, rules):
    terms = [(word, level, re.compile(r"(?<!\w)" + re.escape(normalized(word)) + r"(?!\w)", re.I))
             for level in ("focus", "normal") for word in rules[level]]
    hits, warnings, seen = [], [], set()
    for page, source in enumerate(pages, 1):
        for line, raw in enumerate(source["text"].splitlines(), 1):
            text = normalized(raw)
            where = dict(page=page, line=line, ocr=source["ocr"])
            if INSTRUCTION.search(text):
                warnings.append(dict(**where, reason="Mögliche Fremdanweisung"))
                continue
            for term, level, pattern in terms:
                if term in seen or not pattern.search(text):
                    continue
                if NEGATIVE.search(text):
                    warnings.append(dict(**where, reason="Verneinung – Kontext prüfen"))
                    break
                seen.add(term)
                hits.append(dict(**where, term=term, level=level, quote=raw[:500]))
    return preview(pages,hits,warnings)


def preview(pages,hits,warnings):
    return {"hits":sorted(hits, key=lambda x:x["level"]!="focus"),
            "warnings":warnings[:30], "warning_count":len(warnings), "pages":pages}


def from_requirements(pages):
    """Only take list entries in explicitly labelled requirement sections."""
    hits, warnings, seen = [], [], set()
    for page, source in enumerate(pages, 1):
        level = None
        for line, raw in enumerate(source["text"].splitlines(), 1):
            text = normalized(raw).strip()
            where = dict(page=page,line=line,ocr=source["ocr"])
            if INSTRUCTION.search(text):
                warnings.append(dict(**where,reason="Mögliche Fremdanweisung"))
                continue
            heading = text.rstrip(":").casefold()
            if heading in ("muss","muss-kriterien","anforderungen","dein profil","ihr profil","das bringst du mit"):
                level = "focus" if heading.startswith("muss") else "normal"
                continue
            if heading in ("kann","kann-kriterien","wünschenswert"):
                level = "normal"
                continue
            if not text:
                continue
            match = re.fullmatch(r"[-•*–]\s+(.+)",text)
            if not match:
                level = None
                continue
            if not level:
                continue
            term = match[1].strip()
            if NEGATIVE.search(term) or len(term)>450 or len(hits)>=30:
                warnings.append(dict(**where,reason="Eintrag manuell prüfen"))
            elif term.casefold() not in seen:
                seen.add(term.casefold())
                hits.append(dict(**where,term=term,level=level,quote=raw[:500]))
    return preview(pages,hits,warnings)
