import json
import os
import re
import time
import urllib.request
from bs4 import BeautifulSoup

ARCHIVO_JSON = "web/recetas_cocina_limpias.json"
HOST = "www." + "directoalpaladar" + ".com"
BASE_URL = "https://" + HOST
SITEMAP_INDEX = BASE_URL + "/sitemap" + "_index.xml"
MAX_RECETAS_NUEVAS = 1200

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
    "Accept-Language": "es-ES,es;q=0.9",
}

EXCLUSIONES_ASIATICAS = (
    "asiatic", "china", "chino", "chinos", "chinas", "japones", "japonesa", "japon",
    "sushi", "ramen", "udon", "soba", "gyoza", "dim sum", "bao", "wok", "teriyaki",
    "yakisoba", "tempura", "miso", "tofu", "kimchi", "corean", "tailandes", "pad thai",
    "vietnam", "pho", "curry", "curri", "tandoori", "tikka", "masala", "naan",
    "samosa", "biryani", "pakora", "chutney", "korma", "vindaloo", "dahl",
    "indu", "india", "indio", "salsa de soja", "hoisin", "edamame", "wasabi",
    "matcha", "mochi", "dorayaki", "takoyaki", "okonomiyaki", "katsu", "tonkatsu",
    "satay", "laksa", "nasi", "char siu", "chop suey", "chow mein", "wanton", "wonton"
)

def es_excluida(texto):
    t = texto.lower()
    return any(p in t for p in EXCLUSIONES_ASIATICAS)

def limpiar_texto_reglas(t):
    t = re.sub(r"https?://\S+|\bEn\s*\|\s*\[.*?\]\(.*?\)|^#+\s*", "", t)
    t = re.sub(r"\b(count|cdta\.?|cdtas\.?|cda\.?|cdas\.?|tablespoons?|teaspoons?|cups?|cloves?|pinch)\b", "", t, flags=re.I)
    t = re.sub(r"\bfabas\b", "fabes", t, flags=re.I)
    t = re.sub(r"\basturianas\b|directo\s*al\s*paladar|dicerto", "", t, flags=re.I)
    return re.sub(r"\s+", " ", t).strip()

def obtener_contenido(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read().decode("utf-8", errors="ignore")

def limpiar_ingrediente_busqueda(texto_original):
    limpio = texto_original.lower()
    limpio = re.sub(r"\b\d+([.,]\d+)?\s*(g|gr|kg|ml|l|cl|dl|cc|unidades?|ud|cucharadas?|cucharaditas?|teaspoon|tablespoon|dientes?|hojas?|latas?|pizca|chorrito|al gusto)\b", "", limpio)
    limpio = re.sub(r"^\d+([.,]\d+)?\s+", "", limpio)
    limpio = re.sub(r"\(.*?\)", "", limpio)
    limpio = re.sub(r"[^a-záéíóúñ\s]", " ", limpio)
    return re.sub(r"\s+", " ", limpio).strip()

def limpiar_pasos(pasos_raw):
    pasos_limpios = []
    for p in pasos_raw:
        texto = p.get("text", "") if isinstance(p, dict) else str(p)
        texto = BeautifulSoup(texto, "html.parser").get_text(" ", strip=True)
        texto = limpiar_texto_reglas(texto)
        if len(texto) > 10:
            pasos_limpios.append(texto)
    return pasos_limpios

def extraer_receta(url):
    html = obtener_contenido(url)
    soup = BeautifulSoup(html, "html.parser")

    # PLAN A: JSON-LD Recipe
    for script in soup.find_all("script", type="application/ld+json"):
        if not script.string:
            continue
        try:
            data = json.loads(script.string)
            items = data if isinstance(data, list) else data.get("@graph", [data])
            for item in items:
                tipo = item.get("@type")
                if tipo == "Recipe" or (isinstance(tipo, list) and "Recipe" in tipo):
                    titulo = limpiar_texto_reglas(item.get("name", "").strip())
                    ings_raw = item.get("recipeIngredient", [])
                    ingredientes = []
                    for i in ings_raw:
                        orig = BeautifulSoup(str(i), "html.parser").get_text(" ", strip=True)
                        if orig:
                            ingredientes.append({
                                "original": orig,
                                "producto_busqueda": limpiar_ingrediente_busqueda(orig) or orig.lower()
                            })
                    pasos = limpiar_pasos(item.get("recipeInstructions", []))
                    tiempo = item.get("totalTime", "")
                    raciones_raw = item.get("recipeYield", "")
                    if isinstance(raciones_raw, list):
                        raciones_raw = raciones_raw[0] if raciones_raw else ""
                    raciones = re.sub(r"[^\d]", "", str(raciones_raw)) or "4"
                    cat_schema = item.get("recipeCategory", "General")
                    cat_final = cat_schema[0] if isinstance(cat_schema, list) and cat_schema else (cat_schema or "General")

                    if titulo and ingredientes and pasos:
                        return {
                            "fuente": "Directo al Paladar",
                            "categoria": cat_final,
                            "titulo": titulo,
                            "url": url,
                            "ingredientes": ingredientes,
                            "tiempo_total": tiempo,
                            "raciones": raciones,
                            "pasos": pasos
                        }
        except Exception:
            continue

    # PLAN B: HTML directo (recetas básicas sin JSON-LD, como huevos fritos)
    h1 = soup.find("h1")
    if not h1:
        return None
    titulo = h1.get_text(" ", strip=True)

    ruta_rel = url.split(HOST)[-1].strip("/")
    partes = ruta_rel.split("/")
    cat_url = partes[0].replace("recetas-de-", "").replace("-", " ").capitalize() if partes else "General"

    ingredientes = []
    pasos = []

    for h2 in soup.find_all(["h2", "h3"]):
        txt_h2 = h2.get_text(" ", strip=True).lower()
        if "ingrediente" in txt_h2:
            ul = h2.find_next("ul")
            if ul:
                for li in ul.find_all("li"):
                    orig = li.get_text(" ", strip=True)
                    if orig and len(orig) < 120:
                        ingredientes.append({
                            "original": orig,
                            "producto_busqueda": limpiar_ingrediente_busqueda(orig) or orig.lower()
                        })
        elif any(k in txt_h2 for k in ["cómo hacer", "como hacer", "elaboración", "preparación"]):
            siguiente = h2.find_next_sibling()
            while siguiente and siguiente.name not in ["h2", "h3"]:
                if siguiente.name == "p":
                    txt_p = siguiente.get_text(" ", strip=True)
                    if len(txt_p) > 20:
                        pasos.append(txt_p)
                elif siguiente.name in ["ol", "ul"]:
                    for li in siguiente.find_all("li"):
                        txt_li = li.get_text(" ", strip=True)
                        if len(txt_li) > 15:
                            pasos.append(txt_li)
                siguiente = siguiente.find_next_sibling()

    if titulo and len(ingredientes) >= 2 and len(pasos) >= 1:
        return {
            "fuente": "Directo al Paladar",
            "categoria": cat_url,
            "titulo": titulo,
            "url": url,
            "ingredientes": ingredientes,
            "tiempo_total": "",
            "raciones": "4",
            "pasos": pasos[:10]
        }
    return None

def main():
    if os.path.exists(ARCHIVO_JSON):
        with open(ARCHIVO_JSON, "r", encoding="utf-8") as f:
            recetas = json.load(f)
    else:
        recetas = []

    urls_existentes = {r.get("url", "").split("#")[0] for r in recetas}
    titulos_existentes = {r.get("titulo", "").strip().lower() for r in recetas}
    print(f"📦 Recetas previas cargadas: {len(recetas)}")

    print(f"🗺️ Descargando {SITEMAP_INDEX}...")
    xml_index = obtener_contenido(SITEMAP_INDEX)
    sitemaps = re.findall(r"<loc>(https?://[^<]+\.xml[^<]*)</loc>", xml_index)
    print(f"   Encontrados {len(sitemaps)} sub-sitemaps.")

    prefijos_recetas = (
        "/recetas-", "/postres/", "/curso-de-cocina/", "/ingredientes-y-alimentos/",
        "/pinchos-y-tapas/", "/cocina-tradicional/", "/recetas/"
    )

    candidatos = []
    # Revisa desde los más recientes hacia atrás (hasta 10 archivos XML)
    for sm_url in sitemaps[:120]:
        try:
            sm_xml = obtener_contenido(sm_url)
            urls_sm = re.findall(r"<loc>(https?://[^<]+)</loc>", sm_xml)
            nuevas_en_sm = 0
            for u in urls_sm:
                u = u.strip()
                if u not in urls_existentes and not es_excluida(u) and any(p in u for p in prefijos_recetas):
                    candidatos.append(u)
                    urls_existentes.add(u)
                    nuevas_en_sm += 1
            print(f"   Leído {sm_url.split('/')[-1]} -> +{nuevas_en_sm} candidatas (total: {len(candidatos)})")
            if len(candidatos) >= MAX_RECETAS_NUEVAS * 2:
                break
        except Exception as e:
            print(f"   ⚠️ Error en {sm_url}: {e}")

    print(f"\n🔎 Extrayendo hasta {MAX_RECETAS_NUEVAS} recetas de {len(candidatos)} candidatas...")
    anadidas = 0

    for idx, url in enumerate(candidatos, 1):
        if anadidas >= MAX_RECETAS_NUEVAS:
            break
        try:
            receta = extraer_receta(url)
            texto_chk = receta["titulo"] + " " + " ".join(x["original"] for x in receta["ingredientes"])
            if receta and not es_excluida(texto_chk) and receta["titulo"].strip().lower() not in titulos_existentes:
                recetas.append(receta)
                titulos_existentes.add(receta["titulo"].strip().lower())
                anadidas += 1
                print(f"[{anadidas}/{MAX_RECETAS_NUEVAS}] ✅ ({receta['categoria']}) {receta['titulo']}")

                if anadidas % 25 == 0:
                    with open(ARCHIVO_JSON, "w", encoding="utf-8") as f:
                        json.dump(recetas, f, ensure_ascii=False, indent=2)
            time.sleep(0.4)
        except Exception:
            continue

    with open(ARCHIVO_JSON, "w", encoding="utf-8") as f:
        json.dump(recetas, f, ensure_ascii=False, indent=2)

    print(f"\n🎉 ¡Completado! Se añadieron {anadidas} recetas nuevas. Total actual: {len(recetas)} recetas.")

if __name__ == "__main__":
    main()
