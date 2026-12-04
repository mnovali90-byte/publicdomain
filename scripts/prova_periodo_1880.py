"""Prova a parte (04/12/2026, ok di Marco): quale forma della richiesta per anno dello Storico risponde in tempo?
Non cambia il sito: scrive solo docs/prova-storico/1880.md e docs/prova-storico/1880.json.

Perché: dopo la correzione delle graffe, il 4/12 Wikidata ha risposto «tempo scaduto» a tutte le richieste per il
1880-1885 (40 tempi scaduti, 0 risposte buone in 82 minuti). Il 19/11 la ricerca era arrivata fino al 1879.

Si provano, per il 1879 (anno di confronto: 1.300 opere il 19/11) e il 1880:
  A  la richiesta n. 1 di oggi, così com'è (anno con YEAR(?d): costringe Wikidata a leggere TUTTE le date)
  B  come A, ma con l'intervallo di date «vero» (?d >= 1880-01-01 e < 1881-01-01, con hint:rangeSafe, come
     scrittori_morti in storico/per_autore.py): Wikidata può usare l'indice delle date
  C  come B, ma in due passi: prima solo le opere (?w, ?d), poi i dettagli (etichette, autori, Wikipedia) a gruppi di 200
  D  come C, ma un tipo di opera alla volta
  E  le richieste n. 2 e n. 3 di oggi, così come sono, e con l'intervallo vero
Per ognuna: esito, secondi, righe, opere. Un tentativo solo (con il tempo massimo di Wikidata, 60 secondi).
"""
import json, os, sys, time, urllib.error, urllib.parse, urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, QUI)
from opere import CLASSI, UA  # noqa: E402

ANNI = [1879, 1880]
USCITA = os.path.join(QUI, "..", "docs", "prova-storico")
classi = " ".join("wd:" + c for c in CLASSI)
DETTAGLI = """?w wikibase:sitelinks ?sl. FILTER(?sl>=1)
      OPTIONAL { ?w wdt:P50 ?a. OPTIONAL { ?a wdt:P570 ?morte } }
      OPTIONAL { ?w rdfs:label ?wit FILTER(LANG(?wit)="it") }
      OPTIONAL { ?en schema:about ?w; schema:isPartOf <https://en.wikipedia.org/> }
      OPTIONAL { ?itw schema:about ?w; schema:isPartOf <https://it.wikipedia.org/> }
      SERVICE wikibase:label { bd:serviceParam wikibase:language "en,it,mul". } }"""
TESTA = "SELECT ?w ?wLabel ?wit ?a ?aLabel ?morte ?sl ?en ?itw (YEAR(?d) AS ?anno) WHERE {"


def chiedi(q, timeout=75):
    """(esito, secondi, righe). Esito: ok, tempo scaduto, errore NNN, richiesta sbagliata."""
    t = time.time()
    url = "https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": q, "format": "json"})
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
            righe = json.load(r)["results"]["bindings"]
        return "ok", round(time.time() - t, 1), righe
    except urllib.error.HTTPError as e:
        esito = "richiesta sbagliata" if e.code == 400 else ("tempo scaduto" if e.code in (500, 502, 504) else f"errore {e.code}")
        return esito, round(time.time() - t, 1), None
    except Exception as e:
        return f"tempo scaduto ({type(e).__name__})", round(time.time() - t, 1), None
    finally:
        time.sleep(3)


def intervallo(y):
    return (f'?w wdt:P577 ?d. hint:Prior hint:rangeSafe true. '
            f'FILTER(?d >= "{y}-01-01T00:00:00Z"^^xsd:dateTime && ?d < "{y + 1}-01-01T00:00:00Z"^^xsd:dateTime)')


def primo_anno(y):
    return f'FILTER NOT EXISTS {{ ?w wdt:P577 ?d0 FILTER(?d0 < ?d) }}'


def q_A(y):
    return TESTA + f"""
      VALUES ?c {{ {classi} }}
      {{ ?w wdt:P31 ?c }} UNION {{ ?w wdt:P31 wd:Q47461344; wdt:P7937 ?c }}
      ?w wdt:P577 ?d. FILTER(YEAR(?d)>={y} && YEAR(?d)<={y})
      {primo_anno(y)}
      """ + DETTAGLI


def q_B(y):
    return TESTA + f"""
      {intervallo(y)}
      VALUES ?c {{ {classi} }}
      {{ ?w wdt:P31 ?c }} UNION {{ ?w wdt:P31 wd:Q47461344; wdt:P7937 ?c }}
      {primo_anno(y)}
      """ + DETTAGLI


def q_C1(y, c=None):
    tipi = f"VALUES ?c {{ {classi} }}" if c is None else f"VALUES ?c {{ wd:{c} }}"
    return f"""SELECT DISTINCT ?w ?d WHERE {{
      {intervallo(y)}
      {tipi}
      {{ ?w wdt:P31 ?c }} UNION {{ ?w wdt:P31 wd:Q47461344; wdt:P7937 ?c }}
      ?w wikibase:sitelinks ?sl. FILTER(?sl>=1)
      {primo_anno(y)} }}"""


def q_C2(qids):
    v = " ".join("wd:" + q for q in qids)
    return f"SELECT ?w ?wLabel ?wit ?a ?aLabel ?morte ?sl ?en ?itw WHERE {{ VALUES ?w {{ {v} }}\n      " + DETTAGLI


def q_E2(y, vero):
    data = intervallo(y) if vero else f"?w wdt:P577 ?d. FILTER(YEAR(?d)>={y} && YEAR(?d)<={y})"
    return TESTA + f"""
      {data}
      ?w wdt:P50 [] . FILTER NOT EXISTS {{ ?w wdt:P31 [] }}
      {primo_anno(y)}
      """ + DETTAGLI


def q_E3(y, vero):
    data = (f'?ed wdt:P629 ?w; wdt:P577 ?d. hint:Prior hint:rangeSafe true. FILTER(?d >= "{y}-01-01T00:00:00Z"^^xsd:dateTime '
            f'&& ?d < "{y + 1}-01-01T00:00:00Z"^^xsd:dateTime)') if vero else f"?ed wdt:P629 ?w; wdt:P577 ?d. FILTER(YEAR(?d)>={y} && YEAR(?d)<={y})"
    return TESTA + f"""
      {data}
      FILTER NOT EXISTS {{ ?w wdt:P577 [] }}
      FILTER NOT EXISTS {{ ?ed0 wdt:P629 ?w; wdt:P577 ?d1 FILTER(?d1 < ?d) }}
      {{ VALUES ?c {{ {classi} }} ?w wdt:P31 ?c }} UNION {{ ?w wdt:P50 [] }}
      """ + DETTAGLI


def opere(righe):
    return len({r["w"]["value"] for r in righe or []})


risultati = []


def segna(anno, prova, esito, sec, righe, nota=""):
    r = {"anno": anno, "prova": prova, "esito": esito, "secondi": sec, "righe": None if righe is None else len(righe),
         "opere": None if righe is None else opere(righe), "nota": nota}
    risultati.append(r)
    print(json.dumps(r, ensure_ascii=False), flush=True)



def main():
    for y in ANNI:
        for nome, q in (("A  richiesta n. 1 di oggi", q_A(y)), ("B  con l'intervallo di date vero", q_B(y))):
            e, s, r = chiedi(q)
            segna(y, nome, e, s, r)
        # C: due passi
        e, s, r = chiedi(q_C1(y))
        segna(y, "C1 solo le opere, tutti i tipi", e, s, r)
        if r is not None:
            qids = sorted({x["w"]["value"].rsplit("/", 1)[-1] for x in r})
            tot, ok, peggiore, righe2 = 0.0, True, 0.0, []
            for i in range(0, len(qids), 200):
                e2, s2, r2 = chiedi(q_C2(qids[i:i + 200]))
                tot += s2; peggiore = max(peggiore, s2)
                if r2 is None:
                    ok = False
                else:
                    righe2 += r2
            segna(y, "C2 dettagli a gruppi di 200", "ok" if ok else "almeno un gruppo non ha risposto", round(tot, 1), righe2,
                  f"{(len(qids) + 199) // 200} gruppi, il più lento {peggiore} s")
        # D: un tipo alla volta
        tot, tutte, falliti = 0.0, set(), []
        for c in CLASSI:
            e, s, r = chiedi(q_C1(y, c))
            tot += s
            if r is None:
                falliti.append(f"{c} ({e}, {s} s)")
            else:
                tutte |= {x["w"]["value"] for x in r}
        segna(y, "D  solo le opere, un tipo alla volta", "ok" if not falliti else "alcuni tipi non hanno risposto", round(tot, 1),
              [{"w": {"value": w}} for w in tutte], ("non hanno risposto: " + ", ".join(falliti)) if falliti else "")
        for nome, q in (("E2 richiesta n. 2 di oggi", q_E2(y, False)), ("E2 con l'intervallo vero", q_E2(y, True)),
                        ("E3 richiesta n. 3 di oggi", q_E3(y, False)), ("E3 con l'intervallo vero", q_E3(y, True))):
            e, s, r = chiedi(q)
            segna(y, nome, e, s, r)

    os.makedirs(USCITA, exist_ok=True)
    json.dump(risultati, open(os.path.join(USCITA, "1880.json"), "w", encoding="utf8"), ensure_ascii=False, indent=1)
    with open(os.path.join(USCITA, "1880.md"), "w", encoding="utf8") as f:
        f.write(f"# Prova della richiesta per anno dello Storico ({time.strftime('%Y-%m-%d %H:%M')} UTC)\n\n")
        f.write("Scritto da scripts/prova_periodo_1880.py. Non cambia il sito. Confronto: il 19/11 il 1879 aveva 1.300 opere.\n\n")
        f.write("| Anno | Prova | Esito | Secondi | Righe | Opere | Nota |\n|---|---|---|---|---|---|---|\n")
        for r in risultati:
            f.write(f"| {r['anno']} | {r['prova']} | {r['esito']} | {r['secondi']} | {r['righe'] if r['righe'] is not None else '–'} "
                    f"| {r['opere'] if r['opere'] is not None else '–'} | {r['nota']} |\n")
    print("scritto docs/prova-storico/1880.md")


if __name__ == "__main__":
    main()
