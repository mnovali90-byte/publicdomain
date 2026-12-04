"""Prova a parte n. 2 (04/12/2026): perché il 1879 dava 1.300 opere il 19/11 e oggi circa 140? Non cambia il sito.
Scrive solo docs/prova-storico/1879-differenze.md.

Il 19/11 la ricerca era una richiesta sola che prendeva anche QUALSIASI opera con un autore (P50), di qualunque tipo
(tranne gli articoli scientifici). Divisa in tre richieste, la seconda prende solo le opere con autore e SENZA tipo.
Qui: le opere di data/storico/periodi/1879-1879.json che la ricerca divisa (forme veloci della prova 1880) non trova,
con il loro tipo su Wikidata, contate per tipo, e le più note.
"""
import collections, json, os, sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
import prova_periodo_1880 as P  # noqa: E402  (solo le definizioni: il giro della prova 1880 parte solo se lanciato)

Y = 1879
trovate = set()
for q in (P.q_C1(Y), P.q_E2(Y, True), P.q_E3(Y, True)):
    e, s, r = P.chiedi(q)
    print(e, s, None if r is None else len(r), flush=True)
    if r is None:
        sys.exit("una richiesta non ha risposto: rilanciare")
    trovate |= {x["w"]["value"].rsplit("/", 1)[-1] for x in r}

vecchie = json.load(open(os.path.join(QUI, "..", "data", "storico", "periodi", f"{Y}-{Y}.json"), encoding="utf8"))["opere"]
mancanti = [o for o in vecchie if o["qid"] not in trovate]
nuove = trovate - {o["qid"] for o in vecchie}

tipi = collections.defaultdict(set)
etichette = {}
qids = [o["qid"] for o in mancanti]
for i in range(0, len(qids), 200):
    v = " ".join("wd:" + q for q in qids[i:i + 200])
    e, s, r = P.chiedi(f"""SELECT ?w ?t ?tLabel WHERE {{ VALUES ?w {{ {v} }} OPTIONAL {{ ?w wdt:P31 ?t }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "it,en,mul". }} }}""")
    for x in r or []:
        w = x["w"]["value"].rsplit("/", 1)[-1]
        t = x.get("t", {}).get("value", "").rsplit("/", 1)[-1] or "(nessun tipo)"
        tipi[w].add(t)
        etichette[t] = x.get("tLabel", {}).get("value", t)

conta = collections.Counter(t for w in tipi for t in tipi[w])
with open(os.path.join(QUI, "..", "docs", "prova-storico", "1879-differenze.md"), "w", encoding="utf8") as f:
    f.write(f"# 1879: opere del 19/11 che la ricerca divisa non trova\n\n")
    f.write(f"Opere nel file del 19/11: {len(vecchie)}. Trovate oggi dalla ricerca divisa: {len(trovate)}. "
            f"Del 19/11 non trovate oggi: {len(mancanti)}. Trovate oggi ma non il 19/11: {len(nuove)}.\n\n")
    f.write("## Tipo su Wikidata delle opere non trovate (un'opera può avere più tipi)\n\n| Tipo | Codice | Opere |\n|---|---|---|\n")
    for t, n in conta.most_common(40):
        f.write(f"| {etichette.get(t, t)} | {t} | {n} |\n")
    f.write("\n## Le 60 più note fra quelle non trovate (pagine Wikipedia)\n\n| Pagine | Titolo | Autori | Tipi |\n|---|---|---|---|\n")
    for o in sorted(mancanti, key=lambda o: -o["pagine"])[:60]:
        f.write(f"| {o['pagine']} | {o['titolo']} ({o['qid']}) | {', '.join(a['nome'] for a in o['autori'])} | "
                f"{', '.join(etichette.get(t, t) for t in sorted(tipi.get(o['qid'], [])))} |\n")
print("scritto docs/prova-storico/1879-differenze.md")
