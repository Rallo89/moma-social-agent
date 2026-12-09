"""Aggiorna le bozze Basicland e il registro Excel dalle fonti locali."""

import csv
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape, quoteattr
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
CONTATTI = ROOT / "leghe_pauper_italiane_contatti_2026-12-04.csv"
BOZZE = ROOT / "basicland_lotto_01_20_bozze_2026-12-04.csv"
BOZZE_MD = ROOT / "basicland_lotto_01_20_bozze_2026-12-04.md"
REGISTRO = ROOT / "basicland_contatti_stato_2026-12-09.xlsx"
PROSSIMI_MD = ROOT / "basicland_prossimi_20_2026-12-09.md"
PROSSIMI_CSV = ROOT / "basicland_prossimi_20_2026-12-09.csv"

# La schermata allegata mostra l'ultimo messaggio inviato in queste cinque chat.
INVIATI = {"Asola", "Mediavalle Garfagnana", "Verona", "Parma", "La Basa"}
ESCLUSI = {"Ferrara", "Reggio Emilia"}

MESSAGGI = {
    "Myrandola": "Ciao Tommaso, sono Fabrizio di Modena Magic. Da più di un anno usiamo https://basicland.app per organizzare la nostra lega e i tornei Pauper: ci aiuta anche a consultare il meta e a creare trofei personalizzati. Mi piacerebbe farlo conoscere alla Lega Pauper Myrandola. Se ti va, dagli un'occhiata: poi possiamo capire insieme se vi sarebbe utile, anche per le stagioni passate.",
    "Bologna": "Ciao Andrea, sono Fabrizio di Modena Magic. Ti scrivo perché abbiamo sviluppato https://basicland.app, il sito che usiamo per gestire la nostra lega e i tornei Pauper. Si possono consultare il meta e creare trofei personalizzati. Mi farebbe piacere sapere cosa ne pensate a Bologna; se avete esigenze particolari o volete recuperare le vecchie stagioni, possiamo parlarne insieme.",
    "Parma": "Ciao Placido, sono Fabrizio di Modena Magic. Da oltre un anno usiamo https://basicland.app per gestire leghe e tornei Pauper, consultare il meta e creare trofei personalizzati. Mi piacerebbe farlo provare anche alla Lega Pauper Parma. Se hai tempo di dare un'occhiata al sito, dimmi cosa ne pensi: possiamo valutare insieme eventuali esigenze e il caricamento delle stagioni passate.",
    "Ferrara": "Ciao Federico, sono Fabrizio di Modena Magic. Abbiamo creato https://basicland.app per organizzare leghe e tornei Pauper; nel sito si possono anche vedere il meta e creare trofei personalizzati. Lo usiamo da più di un anno e mi piacerebbe capire se potrebbe essere utile anche a Ferrara. Ti va di dare un'occhiata? Se avete esigenze specifiche, ne parliamo volentieri.",
    "La Basa": "Ciao Luca, sono Fabrizio di Modena Magic. Ti segnalo https://basicland.app: è il sito che usiamo da oltre un anno per gestire la nostra lega e i tornei Pauper. Permette anche di consultare il meta e creare trofei personalizzati. Se ti va di provarlo per la Lega Pauper La Basa, fammi sapere cosa ne pensi. Possiamo valutare insieme eventuali funzioni utili a voi e il recupero delle vecchie stagioni.",
    "Asola": "Ciao Mattia, sono Fabrizio di Modena Magic. Ho visto la Lega Pauper Asola e volevo farti conoscere https://basicland.app. Lo usiamo da più di un anno per gestire leghe e tornei Pauper, consultare il meta e creare trofei personalizzati. Se hai tempo, dagli un'occhiata e dimmi cosa ne pensi. Possiamo anche valutare insieme eventuali esigenze della vostra lega e come recuperare le stagioni passate.",
    "Mediavalle Garfagnana": "Ciao Andrea, sono Fabrizio di Modena Magic. Abbiamo sviluppato https://basicland.app e lo usiamo da oltre un anno per la nostra lega Pauper: gestiamo leghe e tornei, consultiamo il meta e creiamo trofei personalizzati. Mi piacerebbe sapere se può essere utile anche alla Lega Pauper Mediavalle Garfagnana. Se hai voglia di dare un'occhiata, sono a disposizione per domande e per valutare insieme le vostre esigenze.",
    "Verona": "Ciao Emiliano, sono Fabrizio di Modena Magic. Ti scrivo per mostrarti https://basicland.app, il sito che usiamo da più di un anno per organizzare la nostra lega e i tornei Pauper. Ci permette anche di consultare il meta e creare trofei personalizzati. Mi piacerebbe capire se può interessare alla Lega Pauper Verona. Se gli dai un'occhiata, fammi sapere cosa ne pensi; possiamo valutare insieme anche le vostre esigenze specifiche.",
    "Rovigo": "Ciao Carlo, sono Fabrizio di Modena Magic. Ho visto la Lega Pauper Rovigo e ho pensato di presentarti https://basicland.app. Lo usiamo per gestire la nostra lega e i tornei, consultare il meta e creare trofei personalizzati. Ti andrebbe di dargli un'occhiata? Se vi interessa, possiamo ragionare insieme su come usarlo a Rovigo e sull'eventuale recupero delle stagioni passate.",
    "Fiore": "Ciao Alessandro, sono Fabrizio di Modena Magic. Da oltre un anno usiamo https://basicland.app per la nostra lega Pauper: gestione di leghe e tornei, meta consultabile e trofei personalizzati. Mi piacerebbe sapere se può tornare utile anche alla Lega Pauper Fiore. Se hai tempo di provarlo, raccontami cosa ne pensi e quali esigenze avete.",
    "Montecatini": "Ciao Tommaso, sono Fabrizio di Modena Magic. Vorrei farti conoscere https://basicland.app, il sito che abbiamo sviluppato per organizzare leghe e tornei Pauper. Lo usiamo da più di un anno; si possono anche consultare il meta e creare trofei personalizzati. Ti va di dare un'occhiata per la Lega Pauper Montecatini? Se vi interessa, possiamo valutare insieme anche il recupero delle vecchie stagioni.",
    "Prato": "Ciao Lorenzo, sono Fabrizio di Modena Magic. Abbiamo creato https://basicland.app per gestire la nostra lega e i tornei Pauper. Nel sito si possono consultare il meta e creare trofei personalizzati. Mi piacerebbe sapere se potrebbe essere utile anche alla Lega Pauper Prato: se hai tempo di guardarlo, dimmi pure cosa ne pensi e quali funzioni vi servirebbero.",
    "Apuane": "Ciao Vittorio, sono Fabrizio di Modena Magic. Ti presento https://basicland.app: lo usiamo da oltre un anno per organizzare leghe e tornei Pauper, vedere il meta e creare trofei personalizzati. Mi piacerebbe farlo provare alla Lega Pauper Apuane. Se ti va di dare un'occhiata, sono a disposizione per domande e per capire insieme se possiamo adattarlo alle vostre esigenze.",
    "Lucca": "Ciao Christian, sono Fabrizio di Modena Magic. Ti scrivo perché abbiamo sviluppato https://basicland.app per gestire leghe e tornei Pauper. Lo usiamo da più di un anno e permette anche di consultare il meta e creare trofei personalizzati. Pensi che possa essere utile alla Lega Pauper Lucca? Se hai tempo di vederlo, mi farebbe piacere avere un tuo parere.",
    "Massarosa": "Ciao Gabriele, sono Fabrizio di Modena Magic. Vorrei mostrarti https://basicland.app, il sito che usiamo per gestire la nostra lega e i tornei Pauper, consultare il meta e creare trofei personalizzati. Se ti va di dare un'occhiata, mi piacerebbe sapere se può essere utile anche a Massarosa. Possiamo valutare insieme eventuali esigenze particolari e il recupero delle vecchie stagioni.",
    "Firenze": "Ciao Sebastiano, sono Fabrizio di Modena Magic. Da più di un anno usiamo https://basicland.app per la nostra lega Pauper: gestiamo leghe e tornei, consultiamo il meta e creiamo trofei personalizzati. Mi piacerebbe farlo conoscere anche alla Lega Pauper Firenze. Se hai modo di provarlo, dimmi cosa ne pensi; sono disponibile a parlare delle vostre esigenze.",
    "Polesana": "Ciao Mattia, sono Fabrizio di Modena Magic. Abbiamo sviluppato https://basicland.app per organizzare leghe e tornei Pauper; si possono anche vedere il meta e creare trofei personalizzati. Lo usiamo da oltre un anno e mi piacerebbe capire se può essere utile alla Lega Pauper Polesana. Ti va di dare un'occhiata? Se avete esigenze specifiche, ne parliamo volentieri.",
    "Versilia": "Ciao Simone, sono Fabrizio di Modena Magic. Ti segnalo https://basicland.app, il sito che usiamo per gestire la nostra lega e i tornei Pauper. Permette anche di consultare il meta e creare trofei personalizzati. Se pensi che possa interessare alla Lega Pauper Versilia, dagli un'occhiata e dimmi cosa ne pensi. Possiamo valutare insieme anche il recupero delle stagioni passate.",
    "Forlì-Cesena": "Ciao Raimondo e Francesco, sono Fabrizio di Modena Magic. Abbiamo creato https://basicland.app e lo usiamo da più di un anno per gestire leghe e tornei Pauper, consultare il meta e creare trofei personalizzati. Mi piacerebbe sapere se potrebbe essere utile anche alla Lega Pauper Forlì-Cesena. Se avete tempo di provarlo, sono a disposizione per domande e suggerimenti.",
    "La Spezia": "Ciao Luca, sono Fabrizio di Modena Magic. Ti scrivo per presentarti https://basicland.app, il sito che usiamo da oltre un anno per la nostra lega Pauper. Serve a gestire leghe e tornei, consultare il meta e creare trofei personalizzati. Ti va di dargli un'occhiata per la Lega Pauper La Spezia? Se vi interessa, possiamo parlare delle vostre esigenze e delle stagioni passate.",
}

NUOVI_MESSAGGI = {
    "Brescia": "Ciao Lorenzo, sono Fabrizio di Modena Magic. Ti scrivo perché da più di un anno usiamo https://basicland.app per organizzare la nostra lega e i tornei Pauper. Possiamo anche consultare il meta e creare trofei personalizzati. Mi piacerebbe sapere se può essere utile alla Lega Pauper Brescia: se hai tempo di guardarlo, dimmi cosa ne pensi e quali esigenze avete.",
    "Ravenna": "Ciao Michele, sono Fabrizio di Modena Magic. Abbiamo sviluppato https://basicland.app per gestire leghe e tornei Pauper; nel sito si possono anche vedere il meta e creare trofei personalizzati. Lo usiamo da oltre un anno e vorrei farlo conoscere alla Lega Pauper Ravenna. Se ti va di dargli un'occhiata, mi farebbe piacere avere un tuo parere.",
    "Vicenza": "Ciao Giacomo, sono Fabrizio di Modena Magic. Ti segnalo https://basicland.app, il sito che usiamo per gestire la nostra lega e i tornei Pauper, consultare il meta e creare trofei personalizzati. Pensi possa essere utile anche alla Lega Pauper Vicenza? Se hai tempo di provarlo, sono a disposizione per domande e per capire insieme le vostre esigenze.",
    "Lodi": "Ciao Manuel, sono Fabrizio di Modena Magic. Da oltre un anno usiamo https://basicland.app per la nostra lega Pauper: ci aiuta a organizzare leghe e tornei, consultare il meta e creare trofei personalizzati. Mi piacerebbe sapere se potrebbe interessare anche alla Lega Pauper Lodi. Se gli dai un'occhiata, raccontami pure cosa ne pensi.",
    "Bergamo": "Ciao Alessandro, sono Fabrizio di Modena Magic. Vorrei farti conoscere https://basicland.app: lo usiamo per gestire leghe e tornei Pauper, vedere il meta e creare trofei personalizzati. Mi piacerebbe capire se può tornare utile alla Lega Pauper Bergamo. Se hai tempo di provarlo, sono a disposizione per domande e per valutare insieme eventuali esigenze specifiche.",
    "Milano": "Ciao Andrea, sono Fabrizio di Modena Magic. Abbiamo creato https://basicland.app e lo usiamo da più di un anno per organizzare la nostra lega e i tornei Pauper. Permette anche di consultare il meta e creare trofei personalizzati. Ti va di dare un'occhiata per la lega di Milano? Se può interessarvi, mi farebbe piacere sapere cosa ne pensate e quali funzioni vi sarebbero utili.",
}

PROSSIMO_LOTTO = [
    "Myrandola", "Bologna", "Rovigo", "Fiore", "Montecatini", "Prato", "Apuane",
    "Lucca", "Massarosa", "Firenze", "Polesana", "Versilia", "Forlì-Cesena",
    "La Spezia", "Brescia", "Ravenna", "Vicenza", "Lodi", "Bergamo", "Milano",
]


def leggi_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=";"))


def scrivi_csv(path, rows, fields):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields, delimiter=";")
        writer.writeheader()
        writer.writerows(rows)


def xml_text(value):
    return escape(str(value), {'"': "&quot;"})


def sheet_xml(rows, widths, link_cols=()):
    parts = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
             '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
             'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">',
             '<sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" '
             'activePane="bottomLeft" state="frozen"/></sheetView></sheetViews>',
             '<cols>']
    for i, width in enumerate(widths, 1):
        parts.append(f'<col min="{i}" max="{i}" width="{width}" customWidth="1"/>')
    parts.append('</cols><sheetData>')
    hyperlinks = []
    for rnum, row in enumerate(rows, 1):
        parts.append(f'<row r="{rnum}"{(" ht=\"32\" customHeight=\"1\"") if rnum == 1 else ""}>')
        for cnum, value in enumerate(row, 1):
            if value is None or value == "":
                continue
            col = ""
            n = cnum
            while n:
                n, rem = divmod(n - 1, 26)
                col = chr(65 + rem) + col
            address = f"{col}{rnum}"
            style = 1 if rnum == 1 else (3 if cnum in link_cols and str(value).startswith("http") else 2)
            if cnum in link_cols and rnum > 1 and str(value).startswith("http"):
                hyperlinks.append((address, str(value)))
            parts.append(f'<c r="{address}" s="{style}" t="inlineStr"><is><t xml:space="preserve">{xml_text(value)}</t></is></c>')
        parts.append('</row>')
    parts.append('</sheetData>')
    if rows:
        last_col = ""
        n = len(rows[0])
        while n:
            n, rem = divmod(n - 1, 26)
            last_col = chr(65 + rem) + last_col
        parts.append(f'<autoFilter ref="A1:{last_col}{len(rows)}"/>')
    if len(rows) > 1 and len(rows[0]) == 17:
        last = len(rows)
        parts.append('<dataValidations count="3">')
        parts.append(f'<dataValidation type="list" allowBlank="0" showErrorMessage="1" sqref="J2:J{last}"><formula1>"Inviato,Invio non documentato,Da inviare,Esclusa - non contattare,Nostra lega - non contattare"</formula1></dataValidation>')
        parts.append(f'<dataValidation type="list" allowBlank="0" showErrorMessage="1" sqref="L2:L{last}"><formula1>"Sì,No,Da verificare,Non applicabile"</formula1></dataValidation>')
        parts.append(f'<dataValidation type="list" allowBlank="0" showErrorMessage="1" sqref="M2:M{last}"><formula1>"Positiva,Negativa,Neutra,Da valutare,Non applicabile"</formula1></dataValidation>')
        parts.append('</dataValidations>')
    if hyperlinks:
        parts.append('<hyperlinks>')
        for i, (address, _) in enumerate(hyperlinks, 1):
            parts.append(f'<hyperlink ref="{address}" r:id="rId{i}"/>')
        parts.append('</hyperlinks>')
    parts.append('</worksheet>')
    rels = ['<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
            '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">']
    for i, (_, url) in enumerate(hyperlinks, 1):
        rels.append(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" Target={quoteattr(url)} TargetMode="External"/>')
    rels.append('</Relationships>')
    return "".join(parts), "".join(rels)


def crea_xlsx(path, sheets):
    styles = '''<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<fonts count="3"><font><sz val="11"/><name val="Aptos"/></font><font><b/><color rgb="FFFFFFFF"/><sz val="11"/><name val="Aptos"/></font><font><color rgb="FF0563C1"/><u/><sz val="11"/><name val="Aptos"/></font></fonts>
<fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill><fill><patternFill patternType="solid"><fgColor rgb="FF17365D"/><bgColor indexed="64"/></patternFill></fill></fills>
<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="4"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyAlignment="1"><alignment wrapText="1" vertical="center"/></xf><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf><xf numFmtId="0" fontId="2" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf></cellXfs></styleSheet>'''
    with ZipFile(path, "w", ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>' + "".join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>' for i in range(1, len(sheets)+1)) + '</Types>')
        archive.writestr("_rels/.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships"><Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        archive.writestr("xl/workbook.xml", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships"><sheets>' + "".join(f'<sheet name={quoteattr(name)} sheetId="{i}" r:id="rId{i}"/>' for i, (name, _, _, _) in enumerate(sheets, 1)) + '</sheets></workbook>')
        archive.writestr("xl/_rels/workbook.xml.rels", '<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + "".join(f'<Relationship Id="rId{i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1, len(sheets)+1)) + f'<Relationship Id="rId{len(sheets)+1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/></Relationships>')
        archive.writestr("xl/styles.xml", styles)
        for i, (_, rows, widths, links) in enumerate(sheets, 1):
            sheet, rels = sheet_xml(rows, widths, links)
            archive.writestr(f"xl/worksheets/sheet{i}.xml", sheet)
            archive.writestr(f"xl/worksheets/_rels/sheet{i}.xml.rels", rels)


def main():
    contatti = leggi_csv(CONTATTI)
    bozze = leggi_csv(BOZZE)
    assert len(contatti) == 122 and len(bozze) == 20
    assert {r["Lega"] for r in bozze} == set(MESSAGGI)
    assert INVIATI <= set(MESSAGGI)
    assert len(PROSSIMO_LOTTO) == len(set(PROSSIMO_LOTTO)) == 20
    assert not (set(PROSSIMO_LOTTO) & (INVIATI | ESCLUSI))
    assert set(PROSSIMO_LOTTO) <= set(MESSAGGI) | set(NUOVI_MESSAGGI)

    for row in bozze:
        lega = row["Lega"]
        row["Messaggio"] = MESSAGGI[lega]
        row["Stato"] = ("Inviato (testo aggiornato: non reinviare)" if lega in INVIATI
                        else "Esclusa - non inviare" if lega in ESCLUSI
                        else "Bozza aggiornata - invio non documentato")
    scrivi_csv(BOZZE, bozze, list(bozze[0]))

    lines = ["# Basicland.app — primo lotto di 20 messaggi aggiornati", "",
             "Aggiornamento: 9 dicembre 2026. I testi sotto sono versioni riviste, non copie dei messaggi già spediti. La schermata allegata documenta un messaggio inviato nelle chat di **Asola, Mediavalle Garfagnana (LPMG), Verona, Parma e La Basa**. Non inviare di nuovo automaticamente a queste cinque leghe.", "",
             "Per le altre 15 leghe del lotto originale, l'invio non è documentato dalle fonti disponibili; Ferrara è ora esclusa, quindi restano 14 bozze nel prossimo lotto. **Asola ha risposto con esito negativo**, come corretto da Fabrizio. Per le altre quattro chat già contattate, inclusa LPMG, la schermata mostra solo l'ultimo messaggio e non consente di stabilire se sia arrivata una risposta o quale sia stato l'esito. Il registro Excel separa questi stati.", "",
             "Ferrara e Reggio Emilia sono escluse su richiesta di Fabrizio. Il prossimo lotto operativo, senza queste due leghe e senza i cinque contatti già raggiunti, è nel file `basicland_prossimi_20_2026-12-09.md`. Il recupero delle vecchie stagioni e le eventuali funzioni aggiuntive sono possibilità da valutare insieme, senza prometterne la realizzazione.", ""]
    for row in bozze:
        lega = row["Lega"]
        lines += [f'## {row["N"]}. {lega}', "",
                  f'Referente: {row["Referente"]}. [Instagram]({row["Instagram"]}) · [Scheda LPI]({row["Scheda LPI"]}) · circa {row["Distanza indicativa da Modena (km)"]} km da Modena.', "",
                  f'**Stato:** {"Inviato; risposta negativa (confermata da Fabrizio). Testo rivisto solo come riferimento, non reinviare" if lega == "Asola" else "Inviato: testo rivisto solo come riferimento, non reinviare" if lega in INVIATI else "Esclusa: non inviare" if lega in ESCLUSI else "Bozza aggiornata; invio non documentato"}.', "",
                  f'> {row["Messaggio"]}', ""]
    BOZZE_MD.write_text("\n".join(lines), encoding="utf-8")

    by_lega = {row["Lega"]: row for row in contatti}
    prossimo_csv = []
    prossimo_md = ["# Basicland.app — prossimi 20 profili da contattare", "",
                  "Preparato il 9 dicembre 2026. **Nessuno di questi messaggi è stato inviato da questa sessione.** Lo stato di invio precedente non è documentato per questi profili: controllare la chat prima di inviare, per evitare duplicati.", "",
                  "Esclusi: Asola, Mediavalle Garfagnana (LPMG), Verona, Parma e La Basa perché già contattate; Ferrara e Reggio Emilia su richiesta di Fabrizio. Asola ha risposto negativamente; per LPMG la risposta è da verificare.", "",
                  "I primi 14 profili provengono dal lotto precedente. Gli ultimi 6 hanno un profilo Instagram della lega nella raccolta dei contatti. La selezione aggiuntiva è indicativa, senza nuova verifica online dei profili o delle distanze.", ""]
    for n, lega in enumerate(PROSSIMO_LOTTO, 1):
        source = by_lega[lega]
        assert source["Tipo contatto"] == "Potenziale cliente"
        social = (source["Link social"] if source["Canale"] == "Instagram"
                  else source["Instagram aggiuntivo"] if source["Tipo Instagram aggiuntivo"] == "Profilo della lega"
                  else "")
        assert social.startswith("https://www.instagram.com/")
        msg = MESSAGGI.get(lega, NUOVI_MESSAGGI.get(lega))
        record = {"N": n, "Lega": lega, "Referente": source["Referente"],
                  "Instagram": social, "Scheda LPI": source["Scheda lega"],
                  "Messaggio": msg, "Stato invio": "Invio non documentato",
                  "Risposta ricevuta": "Da verificare", "Esito risposta": "Da valutare"}
        prossimo_csv.append(record)
        prossimo_md += [f"## {n}. {lega}", "",
                       f"Referente: {record['Referente']}. [Instagram]({social}) · [Scheda LPI]({record['Scheda LPI']}).", "",
                       f"> {msg}", ""]
    scrivi_csv(PROSSIMI_CSV, prossimo_csv, list(prossimo_csv[0]))
    PROSSIMI_MD.write_text("\n".join(prossimo_md), encoding="utf-8")

    registro = []
    for row in contatti:
        lega = row["Lega"]
        tipo = row["Tipo contatto"]
        if lega == "Asola":
            invio, risposta, esito, fonte = "Inviato", "Sì", "Negativa", "Schermata chat; esito confermato da Fabrizio 09/12/2026"
        elif lega in INVIATI:
            invio, risposta, esito, fonte = "Inviato", "Da verificare", "Da valutare", "Schermata chat allegata 09/12/2026"
        elif lega in ESCLUSI:
            invio, risposta, esito, fonte = "Esclusa - non contattare", "Non applicabile", "Non applicabile", "Richiesta di Fabrizio"
        elif tipo == "Nostra lega":
            invio, risposta, esito, fonte = "Nostra lega - non contattare", "Non applicabile", "Non applicabile", "Elenco contatti 04/12/2026"
        else:
            invio, risposta, esito, fonte = "Invio non documentato", "Da verificare", "Da valutare", "Fonti locali disponibili"
        social = row["Link social"]
        canale = row["Canale"]
        if row["Tipo Instagram aggiuntivo"] == "Profilo della lega":
            social, canale = row["Instagram aggiuntivo"], "Instagram"
        registro.append([lega, tipo, row["Referente"], canale, social,
                         row["Scheda lega"], row["Stato"], row["Zona LPI"],
                         "Sì" if lega in PROSSIMO_LOTTO else "Esclusa" if lega in ESCLUSI else "Riferimento" if lega in INVIATI else "No", invio, "", risposta, esito,
                         "", fonte, row["Note"], MESSAGGI.get(lega, NUOVI_MESSAGGI.get(lega, ""))])

    headers = ["Lega", "Tipo contatto", "Referente", "Canale", "Link social", "Scheda LPI", "Stato LPI", "Zona LPI", "Prossimo lotto", "Stato invio", "Data invio", "Risposta ricevuta", "Esito risposta", "Data risposta", "Fonte stato", "Note", "Messaggio aggiornato"]
    legenda = [
        ["Campo", "Significato"],
        ["Aggiornamento", "09/12/2026"],
        ["Totale schede", "122: 120 potenziali contatti, Modena (nostra lega), Reggio Emilia (esclusa)"],
        ["Invii documentati", "5: Asola, Mediavalle Garfagnana (LPMG), Verona, Parma, La Basa"],
        ["Prossimo lotto", "20 profili Instagram; esclusi i 5 già contattati, Ferrara e Reggio Emilia"],
        ["Invio non documentato", "Non equivale a invio certamente non avvenuto. Verificare prima di scrivere."],
        ["Risposte", "Asola: risposta sì, esito negativo, corretto da Fabrizio. LPMG e le altre chat restano da verificare."],
        ["Esito risposta", "Compilare Positiva, Negativa o Neutra dopo la verifica della risposta."],
        ["Date vuote", "La data di cattura della schermata non prova la data di invio o risposta."],
        ["Messaggio aggiornato", "Per i cinque contatti già raggiunti è solo un riferimento: non reinviare."],
    ]
    crea_xlsx(REGISTRO, [
        ("Contatti", [headers] + registro, [27, 24, 30, 16, 48, 46, 16, 16, 19, 29, 17, 26, 20, 19, 35, 55, 110], (5, 6)),
        ("Legenda", legenda, [30, 115], ()),
    ])
    print(f"Creati {BOZZE_MD.name}, {BOZZE.name}, {REGISTRO.name}")
    print("Stati invio:", Counter(row[9] for row in registro))


if __name__ == "__main__":
    main()
