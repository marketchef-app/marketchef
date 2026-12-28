import re
import time
from urllib.parse import urljoin
from playwright.sync_api import sync_playwright

BASE_URL = "https://www." + "compraonline." + "alcampo.es"

# Categorías principales confirmadas en el menú de Alcampo
CATEGORIAS_INICIALES = [
    ("OC2112", "Frescos"),
    ("OC16", "Lácteos y Huevos"),
    ("OCC10", "Despensa"),
    ("OC10", "Panadería y Dulces"),
    ("OC200220183", "Congelados"),
    ("OC20022018", "Despensa"),
    ("OC26112021", "Despensa"),
]


def _normalizar_seccion(nombre_prod, seccion_base):
    t = f"{nombre_prod} {seccion_base}".lower()
    if any(k in t for k in ("pollo", "cerdo", "ternera", "pavo", "carne", "hamburguesa", "filete", "lomo", "solomillo", "conejo", "cordero", "albóndiga")):
        return "Carnicería"
    if any(k in t for k in ("salmón", "salmon", "merluza", "gamba", "langostino", "bacalao", "atún", "pescado", "marisco", "mejillón", "pulpo", "calamar", "dorada", "lubina", "boquerón")):
        return "Pescadería"
    if any(k in t for k in ("jamón", "jamon", "queso", "chorizo", "salchichón", "fuet", "mortadela", "pavo cocido", "york", "lomo embuchado", "paté", "salchicha")):
        return "Charcutería y Quesos"
    if any(k in t for k in ("agua", "zumo", "refresco", "cerveza", "vino", "cava", "sidra", "cola", "tónica", "bebida isotónica", "bebida energética", "gaseosa")):
        return "Bebidas"
    if any(k in t for k in ("detergente", "suavizante", "lejía", "lavavajillas", "fregasuelos", "papel higiénico", "servilleta", "bolsa basura", "limpiador", "insecticida")):
        return "Limpieza y Hogar"
    if any(k in t for k in ("champú", "gel de baño", "desodorante", "dentífrico", "crema hidratante", "pañuel", "compresa", "maquinilla", "jabón manos")):
        return "Cuidado Personal"
    if any(k in t for k in ("perro", "gato", "mascota", "pienso", "arena gato")):
        return "Mascotas"
    if any(k in t for k in ("pañal", "potito", "toallita bebé", "leche infantil", "papilla")):
        return "Bebé"
    if seccion_base == "Frescos":
        return "Frutas y Verduras"
    return seccion_base


def _limpiar_precio(texto):
    if not texto:
        return None
    m = re.search(r"(\d+[.,]\d{2})", texto.replace("\xa0", " "))
    if m:
        return float(m.group(1).replace(",", "."))
    return None


def _extraer_unidad(texto_unidad):
    if not texto_unidad:
        return None, ""
    t = texto_unidad.replace("\xa0", " ").strip("() ")
    precio_u = _limpiar_precio(t)
    m_med = re.search(r"por\s+([a-zA-Z0-9áéíóúÁÉÍÓÚñÑ]+)", t)
    unidad = m_med.group(1).lower() if m_med else ""
    return precio_u, unidad
def _leer_tarjetas_visibles(page, seccion_base, vistos, productos_alcampo):
    nuevos = 0
    tarjetas = page.query_selector_all("li:has([data-test='fop-body']), article:has([data-test='fop-body']), div[data-test='fop-wrapper']")
    if not tarjetas:
        tarjetas = page.query_selector_all("[data-test='fop-body']")

    for card in tarjetas:
        try:
            el_titulo = card.query_selector("[data-test='fop-title'], h3, a[href*='/products/']")
            nombre = (el_titulo.inner_text() if el_titulo else "").strip()
            nombre = re.sub(r"\s+Producto Alcampo\.?$", "", nombre).strip()
            if not nombre or len(nombre) < 3:
                continue

            el_precio = card.query_selector("[data-test='fop-price'], [data-test='fop-price-wrapper']")
            txt_precio = el_precio.inner_text() if el_precio else card.inner_text()
            precio = _limpiar_precio(txt_precio)

            el_unidad = card.query_selector("[data-test='fop-price-per-unit']")
            txt_unidad = el_unidad.inner_text() if el_unidad else ""
            precio_unidad, unidad_medida = _extraer_unidad(txt_unidad)

            if precio is None and precio_unidad is not None:
                precio = precio_unidad
            if precio is None:
                continue

            clave = f"{nombre.lower()}_{precio}"
            if clave in vistos:
                continue

            el_antes = card.query_selector("[data-test='fop-original-price'], del, s")
            precio_antes = _limpiar_precio(el_antes.inner_text()) if el_antes else None

            el_oferta = card.query_selector("[data-test='fop-offer-text'], [data-test*='promotion']")
            etiqueta_oferta = (el_oferta.inner_text() if el_oferta else "").strip()
            en_oferta = bool(precio_antes and precio_antes > precio) or ("oferta" in card.inner_text().lower()) or bool(etiqueta_oferta)
            if en_oferta and not etiqueta_oferta:
                etiqueta_oferta = "Oferta"

            imagen = ""
            el_img = card.query_selector("img[src*='images-v3'], img")
            if not el_img:
                parent = card.evaluate_handle("el => el.parentElement")
                if parent:
                    el_img = parent.query_selector("img[src*='images-v3'], img")
            if el_img:
                imagen = el_img.get_attribute("src") or el_img.get_attribute("data-src") or ""
                if imagen.startswith("/"):
                    imagen = urljoin(BASE_URL, imagen)

            seccion_final = _normalizar_seccion(nombre, seccion_base)

            vistos.add(clave)
            productos_alcampo.append({
                "supermercado": "Alcampo",
                "seccion": seccion_final,
                "categoria": seccion_final,
                "producto": nombre,
                "precio": precio,
                "precio_unidad": precio_unidad,
                "unidad_medida": unidad_medida,
                "en_oferta": en_oferta,
                "precio_antes": precio_antes,
                "etiqueta_oferta": etiqueta_oferta,
                "imagen": imagen,
            })
            nuevos += 1
        except Exception:
            continue
    return nuevos


def extraer_alcampo(pasos_scroll=30):
    productos_alcampo = []
    vistos = set()

    p = sync_playwright().start()
    browser = p.chromium.launch(
        headless=True,
        args=["--headless=new", "--disable-blink-features=AutomationControlled"]
    )
    context = browser.new_context(
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        viewport={"width": 1440, "height": 1000},
        locale="es-ES"
    )
    page = context.new_page()

    try:
        print("Conectando con Alcampo y detectando categorías...")
        page.goto(f"{BASE_URL}/categories", wait_until="domcontentloaded", timeout=25000)
        page.wait_for_timeout(2500)

        # Descubrir todas las categorías y subcategorías de alimentación/supermercado del menú
        rutas = list(CATEGORIAS_INICIALES)
        codigos_vistos = {oc for oc, _ in rutas}

        for a in page.query_selector_all("a[href*='/categories/']"):
            href = a.get_attribute("href") or ""
            txt = (a.inner_text() or "").strip()
            m_oc = re.search(r"/(OC[A-Za-z0-9]+)", href)
            if not m_oc or not txt or len(txt) > 55:
                continue
            oc = m_oc.group(1)
            tl = txt.lower()
            if any(x in tl for x in ("cesta", "juguete", "electro", "decoraci", "regalo", "folleto", "tecnolog")):
                continue
            if oc not in codigos_vistos:
                sec = "Despensa"
                if any(k in tl for k in ("fresc", "fruta", "verdura", "carne", "pescad", "charcut")):
                    sec = "Frescos"
                elif any(k in tl for k in ("leche", "lácteo", "lacteo", "yogur", "huevo")):
                    sec = "Lácteos y Huevos"
                elif any(k in tl for k in ("desayun", "pan", "dulce", "boller", "turr", "navid", "polvor", "mantecad")):
                    sec = "Panadería y Dulces"
                elif "congelad" in tl:
                    sec = "Congelados"
                elif any(k in tl for k in ("bebida", "bodega", "agua", "cerveza", "vino")):
                    sec = "Bebidas"
                elif any(k in tl for k in ("limpieza", "droguer", "hogar")):
                    sec = "Limpieza y Hogar"
                elif any(k in tl for k in ("perfumer", "higiene", "parafarmacia", "cuidado")):
                    sec = "Cuidado Personal"
                elif "mascota" in tl:
                    sec = "Mascotas"
                elif "bebé" in tl or "bebe" in tl:
                    sec = "Bebé"
                codigos_vistos.add(oc)
                rutas.append((oc, sec))

        print(f"Total categorías a explorar: {len(rutas)}")

        # Asegurar búsquedas específicas de condimentos y especias que suelen quedar al fondo
        consultas_extra = ["pimenton", "pimienta", "especias", "oregano", "comino", "lubina", "dorada", "salmon", "merluza", "bacalao", "rape", "gambas", "langostinos", "calamar", "pulpo", "sepia", "boqueron", "sardina", "pescadilla"]
        for q in consultas_extra:
            try:
                page.goto(f"{BASE_URL}/search?q={q}", wait_until="domcontentloaded", timeout=20000)
                page.wait_for_timeout(1500)
                for _ in range(4):
                    _leer_tarjetas_visibles(page, "Despensa", vistos, productos_alcampo)
                    page.mouse.wheel(0, 1800)
                    page.wait_for_timeout(600)
            except Exception:
                pass

        # Asegurar búsquedas específicas de condimentos y especias que suelen quedar al fondo
        consultas_extra = ["pimenton", "pimienta", "especias", "oregano", "comino", "lubina", "dorada", "salmon", "merluza", "bacalao", "rape", "gambas", "langostinos", "calamar", "pulpo", "sepia", "boqueron", "sardina", "pescadilla"]
        for q in consultas_extra:
            try:
                page.goto(f"{BASE_URL}/search?q={q}", wait_until="domcontentloaded", timeout=20000)
                page.wait_for_timeout(1500)
                for _ in range(4):
                    _leer_tarjetas_visibles(page, "Despensa", vistos, productos_alcampo)
                    page.mouse.wheel(0, 1800)
                    page.wait_for_timeout(600)
            except Exception:
                pass

        for codigo_oc, seccion_base in rutas:
            url_cat = f"{BASE_URL}/categories/{codigo_oc}"
            try:
                page.goto(url_cat, wait_until="domcontentloaded", timeout=20000)
                page.wait_for_timeout(2000)

                nuevos_cat = _leer_tarjetas_visibles(page, seccion_base, vistos, productos_alcampo)

                # Scroll gradual capturando productos en cada pantalla antes de que Ocado los recicle
                sin_cambios = 0
                for _ in range(pasos_scroll):
                    page.evaluate("window.scrollBy(0, 650)")
                    page.wait_for_timeout(350)
                    añadidos = _leer_tarjetas_visibles(page, seccion_base, vistos, productos_alcampo)
                    nuevos_cat += añadidos
                    if añadidos == 0:
                        sin_cambios += 1
                        if sin_cambios >= 4:
                            break
                    else:
                        sin_cambios = 0

                if nuevos_cat > 0:
                    print(f"  -> {codigo_oc} ({seccion_base}): +{nuevos_cat} productos")

            except Exception:
                continue

    finally:
        browser.close()
        p.stop()

    return productos_alcampo


if __name__ == "__main__":
    inicio = time.time()
    lista = extraer_alcampo()
    print(f"\nTotal extraído de Alcampo: {len(lista)} productos en {round(time.time() - inicio, 1)}s.")
    if lista:
        print("Ejemplo de producto:", lista[0])
