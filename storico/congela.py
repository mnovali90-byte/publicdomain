"""«Già pubblici» congelato (deciso da Marco il 3/12/2026).

Un'opera che è già in Già pubblici resta com'è: anno di uscita, autori e loro anni di morte NON si ricalcolano più dai
dati di Wikidata. Ogni anno entrano solo i titoli nuovi. Un errore vero su un'opera già dentro si corregge a mano, in
data/storico/congelate.json.gz, e solo con il sì di Marco.

Perché: il 3/12/2026 lo Storico ha riportato da Wikidata 30 fiabe dei Grimm senza anno (negli USA da «libere» a «non
determinate») e «Zezé» con l'autrice morta nel 1918 invece che nel 2000 (da «libera dal 2071» a «già libera», senza
fonte). Il giro si è fermato e ha chiesto a Marco se i Grimm sono di pubblico dominio.

Cosa fa, sui file dello Storico (data/storico/ricerca/*.json e data/storico/opere.json):
- per ogni opera congelata rimette anno, anno Duke e autori (con anno di morte, «antico», «morte incerta», «alleato») come
  erano quando è stata pubblicata;
- un'opera congelata che stanotte Wikidata non ha più mandato torna nella ricerca (tranne quelle tolte apposta:
  enciclopedie, riviste, pagine tecniche dei wiki, esclusioni);
- le opere nuove restano come arrivano.
Con --aggiungi (solo dopo una pubblicazione riuscita di Già pubblici): le opere nuove entrano fra le congelate.
Con --crea RIFERIMENTO (una volta sola): crea l'elenco dalle opere della ricerca a quel salvataggio di git.
"""
import glob
import gzip
import json
import os
import subprocess
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parent.parent
CARTELLA = RADICE / "data" / "storico"
FILE = CARTELLA / "congelate.json.gz"
sys.path.insert(0, str(RADICE / "scripts"))
sys.path.insert(0, str(RADICE / "storico"))


def leggi_congelate():
    if not FILE.exists():
        return {}
    return json.loads(gzip.decompress(FILE.read_bytes()).decode("utf-8"))


def scrivi_congelate(c):
    testo = json.dumps(dict(sorted(c.items())), ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    FILE.write_bytes(gzip.compress(testo, 9, mtime=0))


def voce(r):
    """Riga della ricerca -> voce congelata (la riga intera: serve anche per rimetterla se sparisce)."""
    return list(r)


def righe_ricerca():
    opere = {}
    for f in sorted(glob.glob(str(CARTELLA / "ricerca" / "*.json"))):
        for r in json.loads(Path(f).read_text(encoding="utf-8")).get("opere", []):
            opere.setdefault(r[0], r)
    return opere


def crea(rif):
    nomi = subprocess.run(["git", "ls-tree", "--name-only", rif, "data/storico/ricerca/"], cwd=RADICE,
                          capture_output=True, text=True, check=True).stdout.split()
    c = {}
    for n in nomi:
        d = json.loads(subprocess.run(["git", "show", f"{rif}:{n}"], cwd=RADICE, capture_output=True, text=True, check=True).stdout)
        for r in d.get("opere", []):
            c.setdefault(r[0], voce(r))
    scrivi_congelate(c)
    print(f"congelate: {len(c)} opere, dalla ricerca al salvataggio {rif}")


def applica():
    c = leggi_congelate()
    if not c:
        print("congelate: elenco vuoto, niente da fare")
        return
    try:
        from registro import consultazione, non_e_un_opera
        via = set(consultazione())
    except Exception:
        via, non_e_un_opera = set(), (lambda t: False)
    try:
        esc = json.loads((RADICE / "data" / "storico_esclusioni.json").read_text(encoding="utf-8"))
        no_o, no_a = set(esc.get("qid", {})), set(esc.get("autori_qid", {}))
    except Exception:
        no_o, no_a = set(), set()

    rimessi, visti = 0, set()
    for f in sorted(glob.glob(str(CARTELLA / "ricerca" / "*.json"))):
        p = Path(f)
        d = json.loads(p.read_text(encoding="utf-8"))
        cambiato = False
        for r in d.get("opere", []):
            visti.add(r[0])
            v = c.get(r[0])
            if not v:
                continue
            for i in (3, 5, 6):   # anno, autori (con morte, antico, incerta, alleato), anno Duke
                vecchio = v[i] if len(v) > i else None
                if i < len(r) and r[i] != vecchio:
                    r[i], cambiato = vecchio, True
                    rimessi += 1
        if cambiato:
            p.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # opere congelate che stanotte non sono arrivate: tornano (si rimettono sotto le parole giuste con riordina_ricerca)
    mancanti = [v for q, v in c.items() if q not in visti and q not in via and q not in no_o
                and not non_e_un_opera(v[1]) and not any(a[0] in no_a for a in (v[5] or []))]
    if mancanti:
        f = CARTELLA / "ricerca" / "_congelate.json"
        f.write_text(json.dumps({"opere": mancanti, "autori": []}, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        from applica_registro import riordina_ricerca
        riordina_ricerca()
        if f.exists():
            os.remove(f)

    # opere.json (scaffali e classifiche): stessi valori congelati
    fo = CARTELLA / "opere.json"
    n_o = 0
    if fo.exists():
        d = json.loads(fo.read_text(encoding="utf-8"))
        for o in d.get("opere", []):
            v = c.get(o.get("qid"))
            if not v:
                continue
            prima = json.dumps([o.get("anno"), o.get("anno_duke"), o.get("autori")], sort_keys=True)
            o["anno"] = v[3]
            o["anno_duke"] = (v[6] if len(v) > 6 else 0) or 0
            vecchi = {a.get("qid"): a for a in o.get("autori", [])}
            nuovi = []
            for a in v[5] or []:
                x = dict(vecchi.get(a[0]) or {"qid": a[0], "nome": a[1]})
                x["morte"] = a[2] if len(a) > 2 else None
                x["antico"] = bool(a[3]) if len(a) > 3 else False
                x["morte_incerta"] = (a[4] if len(a) > 4 else 0) or 0
                x["alleato"] = (a[5] if len(a) > 5 else 0) or 0
                nuovi.append(x)
            o["autori"] = nuovi
            if json.dumps([o.get("anno"), o.get("anno_duke"), o.get("autori")], sort_keys=True) != prima:
                n_o += 1
        fo.write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"congelate: {len(c)} opere; valori rimessi come erano: {rimessi} nella ricerca, {n_o} negli scaffali; "
          f"opere sparite e rimesse: {len(mancanti)}")


def aggiungi():
    c = leggi_congelate()
    nuove = {q: voce(r) for q, r in righe_ricerca().items() if q not in c}
    c.update(nuove)
    scrivi_congelate(c)
    print(f"congelate: {len(nuove)} opere nuove aggiunte (totale {len(c)})")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--crea"] and len(a) == 2:
        crea(a[1])
    elif a == ["--aggiungi"]:
        aggiungi()
    elif not a:
        applica()
    else:
        sys.exit("uso: congela.py [--crea RIFERIMENTO | --aggiungi]")
