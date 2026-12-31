import datetime, json, random, re, shutil, subprocess, sys, time, unicodedata
from collections import Counter
from pathlib import Path

BASE_WEB = Path("web") if Path("web/index.html").exists() else Path(".")
RUTA_DATOS = BASE_WEB / "datos.json"
RUTA_RECETAS = BASE_WEB / "recetas_cocina_limpias.json"
RUTA_INDEX = BASE_WEB / "index.html"
CARPETA_SUPER = BASE_WEB / "datos_super"
sys.path.insert(0, str(Path("scrapers").resolve()))

def norm(texto):
    s = unicodedata.normalize("NFKD", str(texto or "")).encode("ascii", "ignore").decode("ascii")
    return re.sub(r"\s+", " ", s.lower()).strip()

def calidad(p):
    return (1 if p.get("precio_unidad") is not None else 0, 1 if p.get("imagen") else 0, 1 if p.get("en_oferta") else 0, -(float(p.get("precio") or 999999)))

def ejecutar_con_reintentos(nombre, fn, min_esperado, intentos=2):
    for intento in range(1, intentos + 1):
        try:
            time.sleep(random.uniform(2.0, 5.5))
            res = fn() or []
            print(f"[{nombre}] Extraidos: {len(res)}")
            if len(res) >= min_esperado:
                return res
        except Exception as e:
            print(f"[{nombre}] Error intento {intento}: {e}")
        if intento < intentos:
            time.sleep(random.uniform(10.0, 20.0))
    return None

def actualizar_supermercados():
    datos_previos = json.loads(RUTA_DATOS.read_text(encoding="utf-8")) if RUTA_DATOS.exists() else []
    previos_por_super = {}
    for p in datos_previos:
        previos_por_super.setdefault(p.get("supermercado") or "Otros", []).append(p)

    from ahorramas import extraer_ahorramas
    from alcampo import extraer_alcampo
    from aldi import extraer_aldi
    from carrefour import extraer_carrefour
    from dia import extraer_dia
    from elcorteingles import extraer_elcorteingles
    from lidl import extraer_lidl
    from mercadona import extraer_todo_mercadona

    tareas = [
        ("Mercadona", extraer_todo_mercadona),
        ("Carrefour", extraer_carrefour),
        ("Dia", lambda: extraer_dia(max_paginas=350)),
        ("Aldi", extraer_aldi),
        ("Lidl", lambda: extraer_lidl(max_paginas=18)),
        ("El Corte Inglés", lambda: extraer_elcorteingles(paginas_por_ruta=8)),
        ("Ahorramas", extraer_ahorramas),
        ("Alcampo", lambda: extraer_alcampo(pasos_scroll=30)),
    ]

    combinados = []
    for nombre, fn in tareas:
        anteriores = previos_por_super.get(nombre, [])
        nuevos = ejecutar_con_reintentos(nombre, fn, min_esperado=max(100, int(len(anteriores) * 0.5)))
        combinados.extend(nuevos if nuevos is not None else anteriores)

    if not combinados:
        return

    unicos = {}
    for p in combinados:
        clave = (norm(p.get("supermercado")), norm(p.get("producto")), norm(p.get("seccion") or p.get("categoria")), norm(p.get("unidad_medida")))
        if clave not in unicos or calidad(p) > calidad(unicos[clave]):
            unicos[clave] = p

    limpios = list(unicos.values())
    RUTA_DATOS.write_text(json.dumps(limpios, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    CARPETA_SUPER.mkdir(exist_ok=True)
    por_super = {}
    for p in limpios:
        por_super.setdefault(p.get("supermercado") or "Otros", []).append(p)

    manifest = {}
    for s, lista in sorted(por_super.items()):
        slug = re.sub(r"[^a-z0-9]+", "_", norm(s)).strip("_") or "otros"
        (CARPETA_SUPER / f"{slug}.json").write_text(json.dumps(lista, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        manifest[s] = {"archivo": f"datos_super/{slug}.json", "productos": len(lista)}
    (CARPETA_SUPER / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print("Catalogo final:", len(limpios), Counter(p.get("supermercado") for p in limpios))

def limpiar_texto_receta(txt):
    if not isinstance(txt, str):
        return txt
    if re.search(r"https?://", txt, flags=re.IGNORECASE) or re.match(r"^(\d+\.\s*)?(En\s*\|?\s*)?\[.+\]\(.*\)$", txt.strip(), flags=re.IGNORECASE):
        return ""
    txt = re.sub(r"^\d+\.\s*", "", txt.strip())
    txt = re.sub(r"^#+\s*", "", txt).strip()
    txt = re.sub(r"\[([^\]]+)\]\(https?://[^\)]+\)", r"\1", txt)
    txt = re.sub(r"\bdi[cr]e[cr]to\s+al\s+paladar\b[:\-\s]*", "", txt, flags=re.IGNORECASE)
    txt = re.sub(r"\bcount\b", "", txt, flags=re.IGNORECASE)
    for _p, _r in [(r"\btablespoons?\b", "cucharadas"), (r"\bteaspoons?\b", "cucharaditas"), (r"\bcups?\b", "tazas"), (r"\bcloves?\b", "dientes"), (r"\bpinch(?:es)?\b", "pizca"), (r"\bslices?\b", "rebanadas"), (r"\bpieces?\b", "trozos"), (r"\bcans?\b", "latas"), (r"\bsprigs?\b", "ramitas"), (r"\bleaves\b", "hojas")]: txt = re.sub(_p, _r, txt, flags=re.IGNORECASE)
    txt = re.sub(r"\bcdtas?\.?(?=\s|$|\d)", "", txt, flags=re.IGNORECASE)
    txt = re.sub(r"\bcdas?\.?(?=\s|$|\d)", "", txt, flags=re.IGNORECASE)
    txt = re.sub(r"\bfabas\b", "fabes", txt, flags=re.IGNORECASE)
    txt = re.sub(r"\bFabas\b", "Fabes", txt)
    txt = re.sub(r"\basturianas\b", "", txt, flags=re.IGNORECASE)
    txt = re.sub(r"\s+([,.;:])", r"\1", txt)
    return re.sub(r"\s{2,}", " ", txt).strip()

def actualizar_recetas():
    recetas_previas = json.loads(RUTA_RECETAS.read_text(encoding="utf-8")) if RUTA_RECETAS.exists() else []
    script_sitemap = Path("scrapers/ampliar_sitemap.py")
    if script_sitemap.exists():
        code = script_sitemap.read_text(encoding="utf-8").replace('"web/recetas_cocina_limpias.json"', f'"{RUTA_RECETAS.as_posix()}"').replace("MAX_RECETAS_NUEVAS = 700", "MAX_RECETAS_NUEVAS = 120")
        patch_http = 'from curl_cffi import requests as cffi_req\ndef obtener_contenido(url):\n    try:\n        r = cffi_req.get(url, impersonate="chrome", timeout=20)\n        if r.status_code == 200 and r.text:\n            return r.text\n    except Exception:\n        pass\n    req = urllib.request.Request(url, headers=HEADERS)\n    with urllib.request.urlopen(req, timeout=20) as resp:\n        return resp.read().decode("utf-8", errors="ignore")\n'
        code = re.sub(r"def obtener_contenido\(url\):[\s\S]*?return resp\.read\(\)\.decode\([^\)]+\)", patch_http.strip(), code, count=1)
        tmp = Path("_tmp_ampliar_sitemap.py")
        tmp.write_text(code, encoding="utf-8")
        try:
            subprocess.run([sys.executable, str(tmp)], check=False)
        finally:
            if tmp.exists():
                tmp.unlink()

    if RUTA_RECETAS.exists():
        recetas = json.loads(RUTA_RECETAS.read_text(encoding="utf-8"))
        if len(recetas) < len(recetas_previas):
            recetas = recetas_previas
        for r in recetas:
            for k in ("titulo", "nombre", "categoria", "preparacion", "pasos_texto"):
                if isinstance(r.get(k), str):
                    r[k] = limpiar_texto_receta(r[k])
            if isinstance(r.get("ingredientes"), list):
                r["ingredientes"] = [limpiar_texto_receta(i) for i in r["ingredientes"] if limpiar_texto_receta(i)]
            if isinstance(r.get("pasos"), list):
                r["pasos"] = [limpiar_texto_receta(p) if isinstance(p, str) else p for p in r["pasos"]]
        RUTA_RECETAS.write_text(json.dumps(recetas, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"Recetas limpias: {len(recetas)}")

def debe_actualizar_recetas(dias=14):
    if "--forzar-recetas" in sys.argv:
        return True
    marca = BASE_WEB / "ultima_extraccion_recetas.txt"
    hoy = datetime.date.today()
    if marca.exists():
        try:
            if (hoy - datetime.date.fromisoformat(marca.read_text(encoding="utf-8").strip())).days < dias:
                return False
        except Exception:
            pass
    return True

if __name__ == "__main__":
    actualizar_supermercados()
    if debe_actualizar_recetas(14):
        actualizar_recetas()
        (BASE_WEB / "ultima_extraccion_recetas.txt").write_text(datetime.date.today().isoformat(), encoding="utf-8")
    if RUTA_INDEX.exists():
        hoy_v = datetime.datetime.now().strftime("%Y%m%d")
        RUTA_INDEX.write_text(re.sub(r"\?v=20\d{6}", f"?v={hoy_v}", RUTA_INDEX.read_text(encoding="utf-8")), encoding="utf-8")


# === BLINDAJE AUTOMATICO 31-12-2026 (PRECIOS/KG Y PASOS RECETAS) ===
def __mc_blindar_archivos_finales():
    import glob, json, os
    for r_json in ["web/datos.json"] + glob.glob("web/datos_super/*.json"):
        if not os.path.exists(r_json) or r_json.endswith("manifest.json"):
            continue
        try:
            data = json.load(open(r_json, encoding="utf-8"))
            if isinstance(data, list):
                mod = False
                for p in data:
                    if not isinstance(p, dict):
                        continue
                    pu = p.get("precio_unidad")
                    pr = p.get("precio")
                    um = str(p.get("unidad_medida") or "").strip().lower()
                    if isinstance(pu, (int, float)) and isinstance(pr, (int, float)):
                        if um in ("kg", "kilo", "kilos", "l", "litro", "litros") and pu > 150 and 0 < pr < 100:
                            p["precio_unidad"] = round(pu / 1000.0, 2)
                            mod = True
                if mod:
                    json.dump(data, open(r_json, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
        except Exception:
            pass

__mc_blindar_archivos_finales()
