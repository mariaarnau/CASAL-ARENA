#!/usr/bin/env python3
"""Sincroniza el horario de la web con el de la ficha de Google (Places API New).

Uso:  GOOGLE_MAPS_API_KEY=... python3 scripts/sync-horario-google.py
Escribe data/horario-google.js. Si algo falla NO toca el archivo existente (la web sigue con el último horario bueno).
Solo usa la librería estándar de Python.
"""
import json, os, sys, urllib.request, urllib.error, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "data", "horario-google.js")
PLACE_FILE = os.path.join(ROOT, "data", "google-place-id.txt")
KEY = os.environ.get("GOOGLE_MAPS_API_KEY", "").strip()
QUERY = "Casal Arena Valencia, C. d'Antonio Ferrandis, 24, 46013 València"
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]  # orden de la web
MESES = ["", "ene", "feb", "mar", "abr", "may", "jun", "jul", "ago", "sep", "oct", "nov", "dic"]


def call(url, body=None, mask=None):
    headers = {"X-Goog-Api-Key": KEY, "Content-Type": "application/json"}
    if mask:
        headers["X-Goog-FieldMask"] = mask
    req = urllib.request.Request(url, data=json.dumps(body).encode() if body is not None else None, headers=headers,
                                 method="POST" if body is not None else "GET")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def place_id():
    if os.path.exists(PLACE_FILE):
        pid = open(PLACE_FILE).read().strip()
        if pid:
            return pid
    d = call("https://places.googleapis.com/v1/places:searchText", {"textQuery": QUERY, "languageCode": "es", "regionCode": "ES"},
             "places.id,places.displayName,places.formattedAddress")
    ps = d.get("places") or []
    if not ps:
        raise RuntimeError("No encuentro el negocio en Google Places")
    print("Negocio:", ps[0].get("displayName", {}).get("text"), "|", ps[0].get("formattedAddress"))
    open(PLACE_FILE, "w").write(ps[0]["id"] + "\n")
    return ps[0]["id"]


def hhmm(p):
    return "%02d:%02d" % (p.get("hour", 0), p.get("minute", 0))


def tramos(periods):
    """Lista de periodos -> {dia_web(0=lunes): ['17:00 – 23:00', ...]}"""
    out = {}
    for p in periods or []:
        o, c = p.get("open"), p.get("close")
        if not o or not c:
            continue
        d = (o.get("day", 0) + 6) % 7  # Google: 0 = domingo
        out.setdefault(d, []).append("%s – %s" % (hhmm(o), hhmm(c)))
    return out


def texto(lst):
    return " / ".join(sorted(lst)) if lst else "Cerrado"


def main():
    if not KEY:
        sys.exit("Falta GOOGLE_MAPS_API_KEY")
    pid = place_id()
    d = call("https://places.googleapis.com/v1/places/%s?languageCode=es" % pid, None,
             "id,regularOpeningHours,currentOpeningHours")
    reg = d.get("regularOpeningHours")
    if not reg or not reg.get("periods"):
        raise RuntimeError("Google no devuelve horario habitual para este negocio")
    regular = tramos(reg["periods"])
    horario = [[DIAS[i], texto(regular.get(i))] for i in range(7)]

    especiales = []
    cur = d.get("currentOpeningHours") or {}
    por_fecha = {}
    for p in cur.get("periods", []):
        o = p.get("open") or {}
        dt = o.get("date")
        if dt:
            f = datetime.date(dt["year"], dt["month"], dt["day"])
            por_fecha.setdefault(f, []).append("%s – %s" % (hhmm(o), hhmm(p.get("close") or {})))
    fechas = set(por_fecha)
    for sd in cur.get("specialDays", []) or []:
        x = sd.get("date")
        if x:
            fechas.add(datetime.date(x["year"], x["month"], x["day"]))
    for f in sorted(fechas):
        hoy = texto(por_fecha.get(f))
        habitual = texto(regular.get(f.weekday()))
        if hoy != habitual:
            especiales.append({"fecha": f.isoformat(), "dia": "%s %d %s" % (DIAS[f.weekday()], f.day, MESES[f.month]), "texto": hoy})

    data = {"actualizado": datetime.datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC"), "horario": horario, "especiales": especiales}
    js = "/* Horario sincronizado con Google (scripts/sync-horario-google.py). NO editar a mano. */\nwindow.HORARIO_GOOGLE = %s;\n" % json.dumps(data, ensure_ascii=False, indent=2)
    old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
    strip = lambda s: "\n".join(l for l in s.splitlines() if '"actualizado"' not in l)
    if strip(old) == strip(js):
        print("Sin cambios en el horario.")
        return
    open(OUT, "w", encoding="utf-8").write(js)
    print("Horario actualizado:", horario, "| especiales:", especiales)


if __name__ == "__main__":
    try:
        main()
    except urllib.error.HTTPError as e:
        sys.exit("Google respondió %s: %s" % (e.code, e.read().decode("utf-8", "ignore")[:400]))
    except Exception as e:  # no tocar el archivo ante cualquier fallo
        sys.exit("Error: %s" % e)
