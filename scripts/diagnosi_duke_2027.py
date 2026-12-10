"""Perché 8 libri della Duke 2027 non sono stati trovati in Wikidata (10/12/2026, richiesta di Marco). Solo misura.
Per ogni titolo: (1) elementi con quel titolo inglese esatto, anche alias, anche senza pagine Wikipedia, con tipo, date,
autori; (2) ricerca libera di Wikidata sul titolo (trova anche titoli scritti in modo diverso). Scrive
docs/stima-sito/diagnosi-duke-2027.json. Stesso metodo di scripts/diagnosi_duke.py (19/11/2026)."""
import json, pathlib, sys, time, urllib.parse, urllib.request
UA = "PublicDomainTool/0.1 (https://github.com/mnovali90-byte/publicdomain)"
def sparql(q):
    for t in range(3):
        try:
            r = urllib.request.Request("https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": q, "format": "json"}), headers={"User-Agent": UA})
            return json.load(urllib.request.urlopen(r, timeout=90))["results"]["bindings"]
        except Exception as e:
            print(e, file=sys.stderr); time.sleep(8)
    return None
libri = [("Jean de Brunhoff", "Histoire de Babar, le petit éléphant"), ("Theodor Seuss Geisel", "Boners"),
         ("Theodor Seuss Geisel", "More Boners"), ("Dorothy Parker", "Death and Taxes"),
         ("Eugene O'Neill", "Mourning Becomes Electra"), ("Edward Angly", "Oh Yeah?"),
         ("Carolyn Keene", "The Secret of Red Gate Farm"), ("Noël Coward", "Post-Mortem")]
out = {}
for autore, t in libri:
    q = t.replace('"', '\\"')
    esatto = sparql(f'''SELECT ?w ?wLabel ?tipoLabel ?pub ?edpub ?autLabel ?illLabel ?sl WHERE {{
      {{ ?w rdfs:label "{q}"@en }} UNION {{ ?w skos:altLabel "{q}"@en }} UNION {{ ?w rdfs:label "{q}"@fr }}
      OPTIONAL {{ ?w wikibase:sitelinks ?sl }} OPTIONAL {{ ?w wdt:P31 ?tipo }} OPTIONAL {{ ?w wdt:P577 ?pub }}
      OPTIONAL {{ ?ed wdt:P629 ?w . ?ed wdt:P577 ?edpub }}
      OPTIONAL {{ ?w wdt:P50 ?aut }} OPTIONAL {{ ?w wdt:P110 ?ill }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,fr,mul". }} }} LIMIT 60''')
    time.sleep(1.5)
    cerca = sparql(f'''SELECT ?w ?wLabel ?wDescription ?autLabel WHERE {{
      SERVICE wikibase:mwapi {{ bd:serviceParam wikibase:api "EntitySearch"; wikibase:endpoint "www.wikidata.org";
        mwapi:search "{q}"; mwapi:language "en". ?w wikibase:apiOutputItem mwapi:item. }}
      OPTIONAL {{ ?w wdt:P50 ?aut }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,fr,mul". }} }} LIMIT 15''')
    time.sleep(1.5)
    out[t] = {"autore_duke": autore,
              "titolo_esatto": None if esatto is None else [{k: v["value"] for k, v in x.items()} for x in esatto],
              "ricerca_libera": None if cerca is None else [{k: v["value"] for k, v in x.items()} for x in cerca]}
    print(t, "| esatto:", "ERRORE" if esatto is None else len(esatto), "| ricerca:", "ERRORE" if cerca is None else len(cerca))
pathlib.Path("docs/stima-sito/diagnosi-duke-2027.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
