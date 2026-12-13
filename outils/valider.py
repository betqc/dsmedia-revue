#!/usr/bin/env python3
"""Valide l'édition du jour de la revue, et la fusionne dans revue.json au besoin.

  python3 outils/valider.py edition.json                     # valide seulement
  python3 outils/valider.py edition.json --fusionner revue.json  # valide, puis ajoute en tête (7 éditions au plus)
"""
import json
import re
import sys

ORDRE = ["L'angle du jour", "Monde", "Économie", "Québec", "Ça fait jaser au Québec", "Médias sociaux"]
OBLIGATOIRES = ["L'angle du jour", "Monde", "Économie", "Québec", "Ça fait jaser au Québec", "Médias sociaux"]
MAX_EDITIONS = 7


def erreurs_edition(ed):
    err = []
    if not isinstance(ed, dict):
        return ["l'édition doit être un objet JSON"]
    for champ in ("id", "jour", "court", "heure", "rubriques"):
        if not ed.get(champ):
            err.append(f"champ manquant : {champ}")
    if ed.get("id") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", ed["id"]):
        err.append("id doit être AAAA-MM-JJ")
    if "note" in ed:
        err.append("champ « note » interdit")
    noms = [r.get("nom") for r in ed.get("rubriques", []) if isinstance(r, dict)]
    for n in OBLIGATOIRES:
        if n not in noms:
            err.append(f"rubrique manquante : {n}")
    inconnues = [n for n in noms if n not in ORDRE]
    if inconnues:
        err.append(f"rubriques inconnues : {inconnues}")
    connues = [n for n in noms if n in ORDRE]
    if connues != sorted(connues, key=ORDRE.index):
        err.append(f"ordre des rubriques : {noms} (attendu {ORDRE})")
    for r in ed.get("rubriques", []):
        items = r.get("items") or []
        if not items:
            err.append(f"rubrique vide : {r.get('nom')}")
        for it in items:
            if not it.get("titre"):
                err.append(f"{r.get('nom')} : nouvelle sans titre")
            if not it.get("paras"):
                err.append(f"{r.get('nom')} : « {it.get('titre')} » sans paragraphe")
            for p in it.get("paras", []):
                if isinstance(p, dict) and not p.get("texte"):
                    err.append(f"« {it.get('titre')} » : paragraphe étiqueté sans texte")
            srcs = it.get("sources") or []
            if not srcs:
                err.append(f"« {it.get('titre')} » : aucune source")
            for s in srcs:
                if not str(s.get("url", "")).startswith("https://"):
                    err.append(f"« {it.get('titre')} » : URL non https ({s.get('url')})")
    texte = json.dumps(ed, ensure_ascii=False)
    if "—" in texte:
        err.append("tiret cadratin trouvé (interdit)")
    return err


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(2)
    try:
        ed = json.load(open(sys.argv[1], encoding="utf-8"))
    except Exception as e:
        print(f"JSON illisible : {e}")
        sys.exit(1)
    err = erreurs_edition(ed)
    if err:
        print("ERREURS :\n- " + "\n- ".join(err))
        sys.exit(1)
    if "--fusionner" in sys.argv:
        chemin = sys.argv[sys.argv.index("--fusionner") + 1]
        try:
            revue = json.load(open(chemin, encoding="utf-8"))
        except FileNotFoundError:
            revue = {"editions": []}
        eds = [e for e in revue.get("editions", []) if e.get("id") != ed["id"]]
        for e in eds:
            e.pop("note", None)
        revue["editions"] = ([ed] + eds)[:MAX_EDITIONS]
        with open(chemin, "w", encoding="utf-8") as f:
            json.dump(revue, f, ensure_ascii=False, indent=1)
            f.write("\n")
        print(f"OK, fusionnée : {len(revue['editions'])} éditions dans {chemin}")
    else:
        print("OK")


if __name__ == "__main__":
    main()
