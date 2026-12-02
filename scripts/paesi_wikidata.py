"""Nomi fissi dei paesi alleati, riconosciuti dal codice Wikidata e non dal nome (2/12/2026).

Perché: la nota sul Trattato di pace (scripts/regole.py, ALLEATI_1947) riconosce i paesi dal NOME. Il 2/12/2026 il giro
«Aggiorna autori» ha richiesto di nuovo la cittadinanza a Wikidata e per gli Stati Uniti non è più arrivato
«Stati Uniti» (il 26/11 Wikidata dava ancora quel nome): 128 autori americani avrebbero perso la nota. Il giro si è
fermato da solo (docs/cambi-da-approvare.md, impronta 7fc33905eec9) e niente è stato pubblicato.

Qui: per i paesi alleati che compaiono nei dati, il codice Wikidata (Q30 = Stati Uniti) e il nome che il sito usa.
Quando Wikidata manda un paese con uno di questi codici, si scrive il nome del sito, qualunque sia l'etichetta di oggi.
Per gli altri codici resta l'etichetta di Wikidata, come prima.

Controllo: i codici sono scritti a mano. Prima di usarli si chiede a Wikidata il nome inglese di ciascuno; si usano
solo quelli il cui nome inglese è tra i nomi alleati di regole.py. Un codice sbagliato quindi non fa danni: viene
scartato e stampato. Se Wikidata non risponde al controllo, non si usa nessun codice (si torna a come era prima).
"""
import json
import sys
import threading
import time
import urllib.parse
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import regole as R  # noqa: E402

# codice Wikidata -> nome usato nei dati del sito (quello in regole.ALLEATI_1947)
NOMI = {
    "Q30": "Stati Uniti",
    "Q142": "Francia",
    "Q145": "Regno Unito",
    "Q174193": "Regno Unito di Gran Bretagna e Irlanda",
    "Q34266": "Impero russo",
    "Q15180": "Unione Sovietica",
    "Q33946": "Cecoslovacchia",
    "Q129286": "Impero anglo-indiano",
    "Q668": "India",
    "Q29999": "Regno dei Paesi Bassi",
    "Q55": "Paesi Bassi",
    "Q36": "Polonia",
    "Q207272": "Seconda Repubblica di Polonia",
    "Q16": "Canada",
    "Q31": "Belgio",
    "Q155": "Brasile",
    "Q191077": "Regno di Jugoslavia",
    "Q83286": "Repubblica Socialista Federale di Jugoslavia",
    "Q408": "Australia",
    "Q41": "Grecia",
    "Q258": "Sudafrica",
    "Q664": "Nuova Zelanda",
    "Q148": "Cina",
    "Q843": "Pakistan",
    "Q222": "Albania",
    "Q403": "Serbia",
    "Q159": "Russia",
    "Q212": "Ucraina",
    "Q184": "Bielorussia",
    "Q230": "Georgia",
    "Q232": "Kazakistan",
    "Q265": "Uzbekistan",
    "Q399": "Armenia",
    "Q227": "Azerbaigian",
    "Q115": "Etiopia",
    "Q213": "Repubblica Ceca",
    "Q902": "Bangladesh",
    "Q22": "Scozia",
    "Q25": "Galles",
}

UA = {"User-Agent": "PublicDomainRadar/1.0 (https://publicdomainradar.com; open data project)",
      "Accept": "application/sparql-results+json"}
_controllati = None
_lucchetto = threading.Lock()   # arricchisci.py usa più lavoratori in parallelo: una sola domanda


def _sparql(q):
    for t in range(3):
        try:
            u = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": q, "format": "json"})
            with urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=90) as r:
                return json.load(r)["results"]["bindings"]
        except Exception as e:
            print("  paesi_wikidata: Wikidata non risponde:", e, file=sys.stderr)
            time.sleep(10 * (t + 1))
    return None


def controllati():
    """I codici di NOMI confermati da Wikidata (nome inglese tra gli alleati). Una sola domanda per giro."""
    with _lucchetto:
        return _controlla()


def _controlla():
    global _controllati
    if _controllati is not None:
        return _controllati
    v = " ".join("wd:" + q for q in NOMI)
    r = _sparql(f"""SELECT ?c ?en WHERE {{ VALUES ?c {{ {v} }} ?c rdfs:label ?en FILTER(LANG(?en) = "en") }}""")
    if r is None:
        print("paesi_wikidata: controllo dei codici non fatto (Wikidata non risponde): uso i nomi di Wikidata",
              file=sys.stderr)
        _controllati = {}
        return _controllati
    en = {x["c"]["value"].rsplit("/", 1)[-1]: x["en"]["value"] for x in r}
    ok = {q: n for q, n in NOMI.items() if en.get(q) in R.ALLEATI_1947 and n in R.ALLEATI_1947}
    scartati = sorted(set(NOMI) - set(ok))
    print(f"paesi_wikidata: {len(ok)} codici di paesi alleati confermati" +
          (f"; SCARTATI (da controllare): {', '.join(f'{q} ({en.get(q)})' for q in scartati)}" if scartati else ""),
          file=sys.stderr)
    _controllati = ok
    return _controllati


def codice(uri):
    """'http://www.wikidata.org/entity/Q30' -> 'Q30'."""
    return (uri or "").rsplit("/", 1)[-1]


def nome(cod, etichetta):
    """Il nome da scrivere nei dati: quello fisso del sito se il codice è un alleato confermato, se no l'etichetta."""
    return controllati().get(cod) or etichetta


def alleato_da_codici(codici):
    """True se almeno un codice è di un paese alleato confermato."""
    ok = controllati()
    return any(c in ok for c in codici)
