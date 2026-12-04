"""Prova a parte n. 3 (04/12/2026): la forma veloce in due passi con la regola «scritti con un autore di qualsiasi
tipo, tranne voci biografiche, voci di enciclopedia, articoli, articoli scientifici ed edizioni/traduzioni».
Non cambia il sito: scrive solo docs/prova-storico/regola-opere.md.

Per 1879, 1880, 1900, 1925: tempo e numero di opere per ogni richiesta; per il 1879, quante delle opere del 19/11
ritornano (Casa di bambola, Frege, Lewis Carroll, Aeterni Patris…).
"""
import json, os, sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import prova_periodo_1880 as P  # noqa: E402

ANNI = [1879, 1880, 1900, 1925]
FUORI = "wd:Q13442814 wd:Q19389637 wd:Q13433827 wd:Q191067 wd:Q3331189"   # art. scientifico, voce biografica, voce enc., articolo, edizione
CONTROLLO_1879 = {"Q669694": "Casa di bambola", "Q814390": "Begriffsschrift (Frege)", "Q1248279": "Euclid and his Modern Rivals (Carroll)",
                  "Q381906": "Aeterni Patris", "Q4660930": "A la juventud filipina (Rizal)", "Q300453": "A Latin Dictionary"}


def q_autore(y):
    return f"""SELECT DISTINCT ?w WHERE {{
      {P.intervallo(y)}
      ?w wdt:P50 [] .
      ?w wikibase:sitelinks ?sl. FILTER(?sl>=1)
      FILTER NOT EXISTS {{ VALUES ?no {{ {FUORI} }} ?w wdt:P31 ?no }}
      {P.primo_anno(y)} }}"""


def q_edizioni(y):
    return f"""SELECT DISTINCT ?w WHERE {{
      ?ed wdt:P629 ?w; wdt:P577 ?d. hint:Prior hint:rangeSafe true.
      FILTER(?d >= "{y}-01-01T00:00:00Z"^^xsd:dateTime && ?d < "{y + 1}-01-01T00:00:00Z"^^xsd:dateTime)
      ?w wikibase:sitelinks ?sl. FILTER(?sl>=1)
      FILTER NOT EXISTS {{ ?w wdt:P577 [] }}
      FILTER NOT EXISTS {{ ?ed0 wdt:P629 ?w; wdt:P577 ?d1 FILTER(?d1 < ?d) }}
      {{ VALUES ?c {{ {P.classi} }} ?w wdt:P31 ?c }} UNION {{ ?w wdt:P50 [] FILTER NOT EXISTS {{ VALUES ?no {{ {FUORI} }} ?w wdt:P31 ?no }} }} }}"""


righe_md, ok_tutto = [], True
for y in ANNI:
    insieme, tempi, esiti = set(), [], []
    for nome, q in (("tipi della lista", P.q_C1(y)), ("scritti con autore", q_autore(y)), ("data da un'edizione", q_edizioni(y))):
        e, s, r = P.chiedi(q)
        tempi.append(f"{nome}: {e}, {s} s, {0 if r is None else len({x['w']['value'] for x in r})} opere")
        if r is None:
            ok_tutto = False
        else:
            insieme |= {x["w"]["value"].rsplit("/", 1)[-1] for x in r}
    qids = sorted(insieme)
    dettagli_ok, dettagli_sec = True, 0.0
    for i in range(0, len(qids), 200):
        e, s, r = P.chiedi(P.q_C2(qids[i:i + 200]))
        dettagli_sec += s
        if r is None:
            dettagli_ok = False
    tempi.append(f"dettagli: {'ok' if dettagli_ok else 'qualche gruppo non ha risposto'}, {round(dettagli_sec, 1)} s, {(len(qids) + 199) // 200} gruppi")
    if not dettagli_ok:
        ok_tutto = False
    nota = ""
    if y == 1879:
        vecchie = {o["qid"] for o in json.load(open(os.path.join(QUI, "..", "data", "storico", "periodi", "1879-1879.json"), encoding="utf8"))["opere"]}
        presenti = [n for q, n in CONTROLLO_1879.items() if q in insieme]
        assenti = [n for q, n in CONTROLLO_1879.items() if q not in insieme]
        nota = (f"Del file del 19/11 (1.300) ritrovate {len(insieme & vecchie)}; nuove {len(insieme - vecchie)}. "
                f"Opere di controllo presenti: {', '.join(presenti) or 'nessuna'}. Assenti: {', '.join(assenti) or 'nessuna'}.")
    righe_md.append(f"## {y}: {len(insieme)} opere\n\n" + "\n".join(f"- {t}" for t in tempi) + (f"\n- {nota}" if nota else "") + "\n")
    print(righe_md[-1], flush=True)

with open(os.path.join(QUI, "..", "docs", "prova-storico", "regola-opere.md"), "w", encoding="utf8") as f:
    f.write("# Prova n. 3: forma veloce con la regola nuova su cosa conta come opera\n\n")
    f.write(f"Esito complessivo: {'TUTTE LE RICHIESTE HANNO RISPOSTO' if ok_tutto else 'QUALCHE RICHIESTA NON HA RISPOSTO'}.\n\n")
    f.write("\n".join(righe_md))
print("scritto docs/prova-storico/regola-opere.md")
