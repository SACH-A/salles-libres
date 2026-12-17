"""Télécharge l'export ADE du bâtiment Perrault et produit data.json pour la page.

Usage :
  python scripts/build_data.py            # télécharge depuis ADE
  python scripts/build_data.py fichier.ics  # utilise un export déjà téléchargé
"""
import json
import sys
import urllib.request
from datetime import date, datetime, timezone
from zoneinfo import ZoneInfo

PARIS = ZoneInfo("Europe/Paris")
RESOURCE_PERRAULT = 5479  # dossier Salles > ESIEE Paris > Perrault dans ADE
PROJECT_ID = 2            # projet ADE 2026-2027 ; à changer à chaque rentrée si besoin
EXCLUS = ("7",)           # épis inaccessibles pour travailler
MIN_EVENTS = 500          # en dessous, on considère que l'export a échoué
OUT = "data.json"


def school_year_bounds(today):
    start_year = today.year if today.month >= 8 else today.year - 1
    return f"{start_year}-08-01", f"{start_year + 1}-07-31"


def download():
    first, last = school_year_bounds(date.today())
    url = ("https://edt-consult.univ-eiffel.fr/jsp/custom/modules/plannings/anonymous_cal.jsp"
           f"?resources={RESOURCE_PERRAULT}&projectId={PROJECT_ID}&calType=ical"
           f"&firstDate={first}&lastDate={last}")
    req = urllib.request.Request(url, headers={"User-Agent": "salles-libres-perrault (projet etudiant)"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.read().decode("utf-8")


def unesc(s):
    return s.replace("\\n", "\n").replace("\\,", ",").replace("\\;", ";").replace("\\\\", "\\")


def to_paris(v):
    return datetime.strptime(v, "%Y%m%dT%H%M%SZ").replace(tzinfo=timezone.utc).astimezone(PARIS)


def parse(raw):
    raw = raw.replace("\r\n", "\n").replace("\n ", "")
    events = []
    for block in raw.split("BEGIN:VEVENT")[1:]:
        f = {}
        for line in block.split("\n"):
            if ":" in line:
                k, v = line.split(":", 1)
                f.setdefault(k.split(";")[0], v)
        if "DTSTART" not in f or "DTEND" not in f:
            continue
        start, end = to_paris(f["DTSTART"]), to_paris(f["DTEND"])
        desc = [x for x in unesc(f.get("DESCRIPTION", "")).split("\n") if x and not x.startswith("(Exporté")]
        cours = unesc(f.get("SUMMARY", "")) + (f" ({desc[-1]})" if desc else "")
        for salle in f.get("LOCATION", "").replace("\\,", "|").split("|"):
            salle = salle.strip()
            if not salle.startswith("PER - "):
                continue
            num = salle[6:]
            if num.startswith(EXCLUS):
                continue
            events.append((start.strftime("%Y-%m-%d"), num, start.hour * 60 + start.minute,
                           end.hour * 60 + end.minute, cours))
    return events


def build(events):
    rooms = sorted({e[1] for e in events}, key=lambda s: (len(s), s))
    ri = {s: i for i, s in enumerate(rooms)}
    courses, ci, days = [], {}, {}
    for d, room, s, e, c in sorted(events):
        if c not in ci:
            ci[c] = len(courses)
            courses.append(c)
        days.setdefault(d, []).extend([ri[room], s, e, ci[c]])
    maj = datetime.now(PARIS).strftime("%d/%m/%Y à %Hh%M")
    return {"maj": maj, "rooms": rooms, "courses": courses, "days": days}


def main():
    raw = open(sys.argv[1], encoding="utf-8").read() if len(sys.argv) > 1 else download()
    n = raw.count("BEGIN:VEVENT")
    if n < MIN_EVENTS:
        sys.exit(f"Export ADE suspect ({n} créneaux) : data.json n'est pas modifié.")
    data = build(parse(raw))
    try:
        old = json.load(open(OUT, encoding="utf-8"))
        if {k: v for k, v in old.items() if k != "maj"} == {k: v for k, v in data.items() if k != "maj"}:
            print("Aucun changement dans ADE.")
            return
    except (OSError, ValueError):
        pass
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, separators=(",", ":"))
    print(f"{n} créneaux ADE -> {len(data['rooms'])} salles, {len(data['days'])} jours, maj {data['maj']}")


if __name__ == "__main__":
    main()
