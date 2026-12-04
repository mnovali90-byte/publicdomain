"""Opere che entrano in pubblico dominio negli USA (regola: 95 anni dalla pubblicazione).
Fonti aperte: Wikidata (opere con anno di pubblicazione), Wikipedia (visite), Wikimedia Commons (immagini con licenza libera).
Scrive data/us-<anno>.json. Per l'anno X contano le opere pubblicate nell'anno X-96 (95 anni compiuti, libere dal 1 gennaio X)."""
import json, os, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import date

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from regole import pubblicate_libere_usa_nel  # noqa: E402  (regole per paese in un posto solo)

UA = {"User-Agent": "PublicDomainRadar/1.0 (https://publicdomainradar.com; open data project)"}
ANNI = [date.today().year + 1, date.today().year + 2]   # come gli autori (aggiorna.py): il prossimo 1° gennaio e quello dopo
CLASSI = ["Q8261", "Q49084", "Q25379", "Q5185279", "Q571", "Q7725634", "Q149537"]
MIN_PAGINE = 2
MAX_OPERE = 400
LICENZE_OK = re.compile(r"^(cc0|cc[ -]by|pd|public domain|attribution)", re.I)

class RichiestaSbagliata(RuntimeError):
    """Wikidata ha risposto 400 «Bad Request»: la richiesta è scritta male, cioè è un errore NEL PROGRAMMA, non
    «Wikidata non risponde». Riprovare non serve: il giro si deve fermare rosso (04/12/2026: dal 19/11 lo Storico
    riprovava per 75 minuti, poi pubblicava lo stesso e finiva verde)."""


def get(url, tentativi=3, timeout=120):
    for t in range(tentativi):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=timeout) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 400 and url.startswith("https://query.wikidata.org/sparql"):
                print("  RICHIESTA SBAGLIATA a Wikidata (errore nel programma):", url[:200], file=sys.stderr)
                raise RichiestaSbagliata(f"Wikidata: 400 Bad Request su {url[:200]}") from e
            print("  errore", url[:90], e, file=sys.stderr)
            time.sleep(5 * (t + 1))
        except Exception as e:
            print("  errore", url[:90], e, file=sys.stderr)
            time.sleep(5 * (t + 1))
    return None

def sparql(q):
    d = get("https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": q, "format": "json"}))
    return d["results"]["bindings"] if d else []

def val(x, k):
    return x.get(k, {}).get("value")

def qid(u):
    return u.rsplit("/", 1)[-1] if u else None

# Tipi in più per le liste USA (19/11/2026, prova alla cieca contro la Duke): saggio e opera drammatica. Le «opere scritte»
# (Q47461344) entrano anche senza forma, purché abbiano un autore (P50): «A Room of One's Own» e «Civilization and Its
# Discontents» erano fuori per questo. Lo Storico continua a usare CLASSI.
CLASSI_USA = CLASSI + ["Q35760", "Q116476516"]
SPAN_PUNTATE = 5   # anni massimi tra prima e ultima data per considerarle puntate o prima edizione + libro


def opere_anno(anno_pub, classi=None, scritte=True, con_esito=False):
    """Opere il cui anno per gli USA è anno_pub. Per un'opera uscita a puntate o con più date di pubblicazione conta
    la data PIÙ RECENTE (l'opera è libera per intero solo quando lo è l'ultima parte: Compendium III, 1909.3), purché
    le date stiano entro SPAN_PUNTATE anni; oltre, conta la più vecchia e l'opera è segnata «date lontane»."""
    classi = CLASSI_USA if classi is None else classi
    rami = []
    if classi:
        v = " ".join("wd:" + c for c in classi)
        rami += [f"{{ VALUES ?c {{ {v} }} ?w wdt:P31 ?c }}", f"{{ VALUES ?c2 {{ {v} }} ?w wdt:P31 wd:Q47461344; wdt:P7937 ?c2 }}"]
    if scritte:
        rami.append("{ ?w wdt:P31 wd:Q47461344; wdt:P50 [] }")
    if not rami:
        return ([], True) if con_esito else []
    q = f'''SELECT ?w ?wLabel ?wit ?a ?aLabel ?sl ?img ?en ?dt WHERE {{
      {" UNION ".join(rami)}
      ?w p:P577 ?st. ?st ps:P577 ?d. FILTER(YEAR(?d)={anno_pub})   # almeno una data in quell'anno, di qualsiasi rango
      FILTER NOT EXISTS {{ ?st wikibase:rank wikibase:DeprecatedRank }}
      ?w p:P577 ?st2. ?st2 ps:P577 ?dt. FILTER NOT EXISTS {{ ?st2 wikibase:rank wikibase:DeprecatedRank }}
      # wdt: dà solo la data «preferita»: Red Harvest (1927 preferita, 1929 normale) restava fuori (20/11/2026)
      ?w wikibase:sitelinks ?sl. FILTER(?sl>={MIN_PAGINE})
      OPTIONAL {{ ?w wdt:P50 ?a }} OPTIONAL {{ ?w wdt:P18 ?img }}
      OPTIONAL {{ ?w rdfs:label ?wit FILTER(LANG(?wit)="it") }}
      OPTIONAL {{ ?en schema:about ?w; schema:isPartOf <https://en.wikipedia.org/> }}
      SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,it,mul". }} }}'''
    d_ = get("https://query.wikidata.org/sparql?" + urllib.parse.urlencode({"query": q, "format": "json"}))
    righe = d_["results"]["bindings"] if d_ else []
    out = {}
    for r in righe:
        k = qid(val(r, "w"))
        o = out.setdefault(k, {"qid": k, "titolo": val(r, "wLabel"), "titolo_it": val(r, "wit"),
                               "autori": {}, "pagine": int(val(r, "sl")), "immagine": None, "wiki_en": None, "_anni": set()})
        if val(r, "a"): o["autori"][qid(val(r, "a"))] = val(r, "aLabel")
        if val(r, "img") and not o["immagine"]: o["immagine"] = urllib.parse.unquote(val(r, "img").rsplit("/", 1)[-1])
        if val(r, "en") and not o["wiki_en"]: o["wiki_en"] = val(r, "en")
        m = re.match(r"^-?(\d{4})", val(r, "dt") or "")
        if m: o["_anni"].add(int(m.group(1)))
    res = []
    for o in out.values():
        if re.fullmatch(r"Q\d+", o["titolo"] or ""): continue  # senza etichetta leggibile
        anni = sorted(o.pop("_anni"))
        if not anni:
            continue
        lontane = anni[-1] - anni[0] > SPAN_PUNTATE
        anno = anni[0] if lontane else anni[-1]
        if anno != anno_pub:
            continue   # appartiene alla lista di un altro anno
        if len(anni) > 1:
            o["date_wikidata"] = anni
            o["date_nota"] = "lontane" if lontane else "puntate_o_edizioni"
        o["autori"] = [{"qid": a, "nome": n} for a, n in o["autori"].items() if not re.fullmatch(r"Q\d+", n or "")]
        res.append(o)
    return (res, d_ is not None) if con_esito else res

FALLITE = []   # pezzi della domanda a cui Wikidata non ha mai risposto (errore, non lista vuota)


def opere_anno_sicuro(anno_pub):
    """Come opere_anno, ma un tipo alla volta: la domanda unica a Wikidata va a volte in timeout (19/11/2026).
    Distingue «nessuna opera» da «Wikidata non ha risposto»: i pezzi falliti finiscono in FALLITE."""
    tutte = {}
    gruppi = [([c], False) for c in CLASSI_USA] + [([], True)]
    for classi, scritte in gruppi:
        r, ok = [], False
        for t in range(5):
            r, ok = opere_anno(anno_pub, classi, scritte, con_esito=True)
            if ok:
                break
            time.sleep(60)
        if not ok:
            FALLITE.append(classi or ["opere scritte"])
        print("  domanda", classi or "opere scritte", "->", len(r), "" if ok else "FALLITA")
        for o in r:
            tutte.setdefault(o["qid"], o)
    return list(tutte.values())


GENERI = [  # (parola cercata nell'etichetta inglese, chiave)
    ("crime", "giallo"), ("detective", "giallo"), ("mystery", "giallo"), ("thriller", "giallo"),
    ("horror", "horror"), ("weird", "horror"), ("gothic", "horror"),
    ("science fiction", "fantasy_sf"), ("fantasy", "fantasy_sf"), ("dystopian", "fantasy_sf"),
    ("historical", "storico"), ("children", "ragazzi"), ("poetry", "poesia"), ("poem", "poesia"),
    ("essay", "saggio"), ("memoir", "memorie"), ("autobiograph", "memorie"), ("biograph", "memorie"),
    ("satire", "satira"), ("adventure", "avventura"), ("romance", "sentimentale"), ("war", "guerra")]

def lingua_genere(anno_pub, qids):
    """Lingua originale (P407) e genere (P136) per le opere già scelte. Etichette in italiano e inglese."""
    classi = " ".join("wd:" + c for c in CLASSI)
    q = f'''SELECT ?w ?len ?lit ?gen WHERE {{
      VALUES ?c {{ {classi} }}
      {{ ?w wdt:P31 ?c }} UNION {{ ?w wdt:P31 wd:Q47461344; wdt:P7937 ?c }}
      ?w wdt:P577 ?d. FILTER(YEAR(?d)={anno_pub})
      FILTER NOT EXISTS {{ ?w wdt:P577 ?d0 FILTER(YEAR(?d0) < {anno_pub}) }}  # conta la PRIMA pubblicazione: se c'è una data più vecchia l'opera è già libera
      OPTIONAL {{ ?w wdt:P407 ?l. ?l rdfs:label ?len FILTER(LANG(?len)="en"). OPTIONAL {{ ?l rdfs:label ?lit FILTER(LANG(?lit)="it") }} }}
      OPTIONAL {{ ?w wdt:P136 ?g. ?g rdfs:label ?gen FILTER(LANG(?gen)="en") }} }}'''
    out = {}
    for r in sparql(q):
        k = qid(val(r, "w"))
        if k not in qids: continue
        o = out.setdefault(k, {"lingua": None, "generi": set()})
        if val(r, "len") and not o["lingua"]:
            en = re.sub(r"^(American|British|Australian|Canadian) ", "", val(r, "len"))
            it = val(r, "lit")
            o["lingua"] = {"en": en, "it": it or en}
        if val(r, "gen"):
            g = val(r, "gen").lower()
            for parola, chiave in GENERI:
                if parola in g: o["generi"].add(chiave); break
    for o in out.values(): o["generi"] = sorted(o["generi"])
    return out

def visite_en(titolo_url):
    t = urllib.parse.unquote(titolo_url.rsplit("/", 1)[-1])
    fine = date.today().replace(day=1)
    ini = date(fine.year - 1, fine.month, 1)
    u = ("https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user/"
         + urllib.parse.quote(t, safe="") + "/monthly/" + ini.strftime("%Y%m%d") + "/" + fine.strftime("%Y%m%d"))
    d = get(u, tentativi=2, timeout=30)
    return sum(i["views"] for i in d["items"]) if d and "items" in d else None

def immagine_libera(nome):
    """Restituisce dati dell'immagine solo se la licenza su Commons è libera."""
    u = ("https://commons.wikimedia.org/w/api.php?action=query&format=json&prop=imageinfo&iiprop=extmetadata|url"
         "&iiurlwidth=400&titles=" + urllib.parse.quote("File:" + nome))
    d = get(u, tentativi=2, timeout=30)
    try:
        p = next(iter(d["query"]["pages"].values()))["imageinfo"][0]
    except Exception:
        return None
    m = p.get("extmetadata", {})
    lic = (m.get("LicenseShortName", {}).get("value") or "").strip()
    if not LICENZE_OK.match(lic) or m.get("NonFree", {}).get("value", "").lower() == "true":
        return None
    autore = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", m.get("Artist", {}).get("value", "") or "")).strip()
    autore = re.sub(r"(Unknown(?: [a-z]+)?)\1", r"\1", re.sub(r"^(.{4,}?)\s*\1(?=$|[\s(;,])", r"\1", autore))   # Commons ripete il nome due volte (visibile e nascosto): «Unknown authorUnknown author» (20/11/2026)
    return {"file": nome, "url": p.get("thumburl") or p.get("url"),
            "pagina": "https://commons.wikimedia.org/wiki/File:" + urllib.parse.quote(nome.replace(" ", "_")),
            "licenza": lic, "autore": autore[:120]}

def foto_autori(ops):
    """Ritratto dell'autore (Wikidata P18) con licenza libera su Commons, per ogni autore delle opere.
    Le copertine tipografiche non aggiungevano nulla (Marco, 21/11/2026): nelle liste USA si mostra chi ha scritto il libro."""
    qids = sorted({a["qid"] for o in ops for a in o.get("autori", [])})
    img = {}
    for i in range(0, len(qids), 150):
        pezzo = " ".join("wd:" + q for q in qids[i:i + 150])
        for r in sparql(f"SELECT ?a ?img WHERE {{ VALUES ?a {{ {pezzo} }} ?a wdt:P18 ?img }}"):
            q = qid(val(r, "a"))
            if q not in img:
                img[q] = urllib.parse.unquote(val(r, "img").rsplit("/", 1)[-1])
    foto = {}
    for q, nome in img.items():
        f = immagine_libera(nome)
        if f:
            f["url"] = "https://commons.wikimedia.org/wiki/Special:FilePath/" + urllib.parse.quote(nome.replace(" ", "_")) + "?width=480"
            foto[q] = f
        time.sleep(0.1)
    for o in ops:
        for a in o.get("autori", []):
            a.pop("foto", None)
            if a["qid"] in foto:
                a["foto"] = foto[a["qid"]]
    return len(foto), len(qids)

def main():
    os.makedirs("data", exist_ok=True)
    for anno in ANNI:
        pub = pubblicate_libere_usa_nel(anno)
        print("Anno", anno, "-> opere pubblicate nel", pub)
        FALLITE.clear()
        ops = opere_anno_sicuro(pub)
        if FALLITE:
            print(" Wikidata non ha risposto per", FALLITE, ": lascio il file com'è"); continue
        print(" trovate", len(ops))
        if len(ops) < 20:
            print(" troppo poche: lascio il file com'è"); continue
        ops.sort(key=lambda o: -o["pagine"])
        ops = ops[:MAX_OPERE]
        lg = lingua_genere(pub, {o["qid"] for o in ops})
        for o in ops:
            x = lg.get(o["qid"], {})
            if x.get("lingua"): o["lingua"] = x["lingua"]
            o["generi"] = x.get("generi", [])
        for o in ops:
            o["visite_en"] = visite_en(o["wiki_en"]) if o["wiki_en"] else None
            if o["immagine"]:
                o["copertina"] = immagine_libera(o["immagine"])
            o.pop("immagine", None)
            time.sleep(0.1)
        ops.sort(key=lambda o: (-(o["visite_en"] or 0), -o["pagine"]))
        try:
            print(" ritratti degli autori:", "%d su %d" % foto_autori(ops))
        except Exception as e:
            print(" ritratti non riusciti:", e)
        with open(f"data/us-{anno}.json", "w", encoding="utf8") as f:
            json.dump({"anno": anno, "anno_pubblicazione": pub, "aggiornato": date.today().isoformat(),
                       "fonte": "Wikidata (CC0), Wikipedia, Wikimedia Commons", "opere": ops}, f, ensure_ascii=False, indent=1)
        print(" scritte", len(ops), "con copertina libera:", sum(1 for o in ops if o.get("copertina")))
    try:
        ind = json.load(open("data/indice.json"))
        ind["opere_us"] = ANNI
        json.dump(ind, open("data/indice.json", "w"), ensure_ascii=False)
    except Exception as e:
        print("indice non aggiornato", e)

if __name__ == "__main__":
    main()
