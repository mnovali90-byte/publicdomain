"""Prova senza rete (04/12/2026): le richieste dello Storico a Wikidata sono scritte bene, e l'unione delle due
ricerche non perde l'anno.

Perché: dal 19/11 al 3/12 la richiesta per anno di storico/storico.py aveva «WHERE {{» con le graffe doppie; Wikidata
rispondeva «Bad Request» a tutto, il giro riprovava per 75 minuti e finiva verde. E la seconda strada (per autore)
sostituiva l'opera trovata per anno: 30 fiabe dei Grimm hanno perso l'anno.

Uso: python scripts/prova_query_storico.py   (esce con 1 se qualcosa non va)
"""
import os, re, sys

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(QUI, "..", "storico"))
sys.path.insert(0, QUI)
import storico as S  # noqa: E402

errori = []


def controlla(q, nome):
    """Graffe doppie, graffe e parentesi che non tornano: segni di una richiesta scritta male."""
    senza_testo = re.sub(r'"[^"]*"', '""', q)          # le graffe dentro le stringhe non contano
    senza_testo = re.sub(r"#[^\n]*", "", senza_testo)   # né quelle nei commenti
    if "{{" in senza_testo or "}}" in senza_testo:
        errori.append(f"{nome}: graffe doppie")
    if senza_testo.count("{") != senza_testo.count("}"):
        errori.append(f"{nome}: graffe aperte {senza_testo.count('{')}, chiuse {senza_testo.count('}')}")
    if senza_testo.count("(") != senza_testo.count(")"):
        errori.append(f"{nome}: parentesi che non tornano")
    if not re.match(r"\s*SELECT\b.*\bWHERE\s*\{", q, re.S):
        errori.append(f"{nome}: non comincia con SELECT … WHERE {{")


# 1) le tre richieste per anno, catturate senza rete
prese = []
S.sparql_o_errore = lambda q, *a, **k: (prese.append(q), [])[1]
S.opere_periodo(1925, 1925)
if len(prese) != 3:
    errori.append(f"richieste per anno: attese 3, prese {len(prese)}")
for i, q in enumerate(prese, 1):
    controlla(q, f"richiesta per anno n. {i}")

# 2) unione delle due ricerche: l'anno trovato per anno non si perde (stessa logica di storico.main)
tutte = {"Q110671": {"qid": "Q110671", "titolo": "The Old Woman in the Wood", "titolo_it": None, "anno": 1815,
                     "autori": [{"qid": "Q2793", "nome": "Brothers Grimm", "morte": None}], "pagine": 11,
                     "wiki_en": "https://en.wikipedia.org/wiki/The_Old_Woman_in_the_Wood", "wiki_it": None}}
per_aut = [{"qid": "Q110671", "titolo": "The Old Woman in the Wood", "titolo_it": None, "anno": None, "pub": None,
            "cre": None, "autori": [{"qid": "Q2793", "nome": "Brothers Grimm", "morte": None, "antico": False}],
            "pagine": 11, "wiki_en": None, "wiki_it": None}]
sorgente = open(os.path.join(QUI, "..", "storico", "storico.py"), encoding="utf8").read()
m = re.search(r"\n(    for o in per_aut:\n(?:        .*\n|\s*\n)+)", sorgente)
if not m:
    errori.append("unione delle due ricerche: blocco «for o in per_aut» non trovato in storico.py")
else:
    blocco = "\n".join(l[4:] for l in m.group(1).splitlines())
    exec(blocco, {"tutte": tutte, "per_aut": per_aut})
    if tutte["Q110671"].get("anno") != 1815:
        errori.append(f"unione: la fiaba dei Grimm ha anno {tutte['Q110671'].get('anno')} invece di 1815")

if errori:
    print("PROVA NON PASSATA:")
    for e in errori:
        print(" -", e)
    sys.exit(1)
print("Prova passata: 3 richieste per anno scritte bene; l'anno non si perde nell'unione.")
