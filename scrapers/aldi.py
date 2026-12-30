import re
import time
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from curl_cffi import requests

DOMINIO = "https://aldi.es"

NO_SUPER = (
    "pijama", "jersey", "pantalón", "vestido", "botas", "zapatillas",
    "calcetines", "freidora", "sartenes", "cacerola", "auriculares",
    "reloj", "mochila", "alfombra", "manta", "bata", "sujetador",
    "gorra", "bufanda", "juguete", "taladro", "almohada"
)


def _precio(txt):
    if not txt:
        return None
    m = re.search(r"(\d+[.,]\d{2})", txt)
    return float(m.group(1).replace(",", ".")) if m else None


def _seccion_desde_ruta(ruta):
    r = ruta.lower()
    if "ofertas" in r:
        return "Ofertas"
    if "fruta" in r or "verdura" in r or "hortaliza" in r:
        return "Frutas y Verduras"
    if "queso" in r or "embutido" in r or "aperitivo" in r or "charcuteria" in r:
        return "Charcutería y Quesos"
    if "carne" in r or "pollo" in r or "ave" in r:
        return "Carnicería"
    if "pescado" in r or "marisco" in r:
        return "Pescadería"
    if "plato" in r or "pizza" in r:
        return "Platos Preparados"
    if "milsani" in r or "lacteo" in r or "huevo" in r or "leche" in r or "yogur" in r:
        return "Lácteos y Huevos"
    if "congelad" in r or "helad" in r:
        return "Congelados"
    if "bebida" in r or "agua" in r or "zumo" in r or "vino" in r or "cerveza" in r:
        return "Bebidas"
    if "limpieza" in r or "hogar" in r or "drogueria" in r:
        return "Limpieza y Hogar"
    if "cuidado" in r or "higiene" in r or "cosmet" in r:
        return "Cuidado Personal"
    if "bebe" in r or "infantil" in r or "panal" in r:
        return "Bebé"
    if "mascota" in r or "perro" in r or "gato" in r:
        return "Mascotas"
    if "cafe" in r or "cacao" in r or "infusion" in r:
        return "Bebidas"
    if "desayuno" in r or "galleta" in r or "bolleria" in r or "chocolate" in r or "postre" in r or "dulce" in r or "moser" in r or "turron" in r or "panettone" in r or "roscon" in r or "polvoron" in r or "pan" in r:
        return "Panadería y Dulces"
    return "Despensa"


def _es_ruta_valida(href):
    low = href.lower()
    if not any(pref in low for pref in ("/productos/", "/gama-gourmet/", "/ofertas")):
        return False
    excluir = ("/juguetes", "/bazar", "/hogar-y-textil", "/bricolaje", "/deporte", "/moda", "/folleto")
    return not any(x in low for x in excluir)


def _descubrir_rutas():
    rutas = [
        "/ofertas.html",
        "/productos.html",
        "/gama-gourmet.html",
        "/productos/fruta-y-verdura.html",
        "/productos/carne-fresca.html",
        "/productos/pescado.html",
        "/productos/pescado-y-marisco.html",
        "/productos/congelados.html",
        "/productos/dulces-de-navidad.html",
        "/productos/productos-gourmet.html",
        "/productos/marcas/special.html",
        "/productos/marcas/milsani.html",
        "/productos/marcas/bio.html",
        "/productos/marcas/moser-roth.html"
    ]
    semillas = ["/ofertas.html", "/productos.html", "/gama-gourmet.html", "/"]

    # Nivel 1: descubrir categorías principales desde portada, ofertas y productos
    for semilla in semillas:
        try:
            r = requests.get(DOMINIO + semilla, impersonate="chrome", timeout=20)
            if r.status_code != 200:
                continue
            soup = BeautifulSoup(r.text, "html.parser")
            for a in soup.find_all("a", href=True):
                href = a["href"]
                if not _es_ruta_valida(href):
                    continue
                ruta = urlparse(href).path
                if ruta.endswith(".html") and ruta not in rutas:
                    rutas.append(ruta)
            time.sleep(0.15)
        except Exception as e:
            print(f"  Aviso descubriendo nivel 1 Aldi ({semilla}): {e}")

    # Nivel 2: entrar en las categorías descubiertas para capturar subcategorías de alimentación
    subrutas = list(rutas)
    for ruta_cat in rutas[2:80]:
        try:
            r = requests.get(DOMINIO + ruta_cat, impersonate="chrome", timeout=15)
            if r.status_code != 200:
                continue
            soup = BeautifulSoup(r.text, "html.parser")
            for a in soup.find_all("a", href=True):
                href = a["href"]
                if not _es_ruta_valida(href):
                    continue
                sub = urlparse(href).path
                if sub.endswith(".html") and sub not in subrutas:
                    subrutas.append(sub)
            time.sleep(0.1)
        except Exception:
            pass

    # Nivel 3 y sitemap oficial de Aldi para capturar todas las subcategorias de frescos
    for ruta_sub in list(subrutas):
        if any(k in ruta_sub for k in ("fruta", "verdura", "carne", "pescado", "fresc", "congelad", "lacteo", "queso", "charcut")):
            try:
                r3 = requests.get(DOMINIO + ruta_sub, impersonate="chrome", timeout=15)
                if r3.status_code == 200:
                    s3 = BeautifulSoup(r3.text, "html.parser")
                    for a in s3.find_all("a", href=True):
                        href = a["href"]
                        if _es_ruta_valida(href):
                            p3 = urlparse(href).path
                            if p3.endswith(".html") and p3 not in subrutas:
                                subrutas.append(p3)
                time.sleep(0.08)
            except Exception:
                pass
    try:
        r_sm = requests.get(DOMINIO + "/sitemap.xml", impersonate="chrome", timeout=15)
        if r_sm.status_code == 200:
            xmls = [r_sm.text]
            for sub_sm in re.findall(r"<loc>(https?://[^<]+sitemap[^<]*\.xml)</loc>", r_sm.text):
                try:
                    r_sub = requests.get(sub_sm, impersonate="chrome", timeout=15)
                    if r_sub.status_code == 200:
                        xmls.append(r_sub.text)
                except Exception:
                    pass
            for xml_txt in xmls:
                for loc in re.findall(r"<loc>(https?://[^<]+\.html)</loc>", xml_txt):
                    p_sm = urlparse(loc).path
                    if _es_ruta_valida(p_sm) and p_sm not in subrutas:
                        subrutas.append(p_sm)
    except Exception:
        pass
    return subrutas[:650]


def extraer_aldi():
    lista = []
    vistos = set()
    rutas = _descubrir_rutas()
    print(f"  Rutas activas detectadas en Aldi (ofertas + surtido fijo): {len(rutas)}")

    for ruta in rutas:
        seccion = _seccion_desde_ruta(ruta)
        try:
            r = requests.get(DOMINIO + ruta, impersonate="chrome", timeout=20)
            if r.status_code != 200:
                continue
            soup = BeautifulSoup(r.text, "html.parser")
            nuevos = 0
            for card in soup.select(".product-tile, [data-testid='product-tile']"):
                el_nom = card.select_one("[data-testid='product-name'], h2")
                if not el_nom:
                    continue
                nombre = el_nom.get_text(strip=True)
                el_marca = card.select_one("[data-testid='brand-name']")
                marca = el_marca.get_text(strip=True) if el_marca else ""
                if marca and marca.lower() not in nombre.lower():
                    nombre = f"{marca} {nombre}"
                if any(w in nombre.lower() for w in NO_SUPER):
                    continue

                el_p = card.select_one("[data-testid='tag-current-price-amount']")
                precio = _precio(el_p.get_text(strip=True) if el_p else "")
                if not precio:
                    continue

                clave = f"{nombre.lower()}_{precio}"
                if clave in vistos:
                    continue
                vistos.add(clave)

                el_ant = card.select_one("[data-testid='tag-cross-price-label']")
                p_antes = _precio(el_ant.get_text(strip=True) if el_ant else "")
                el_dto = card.select_one("[data-testid='tag-promo-label']")
                etiq = el_dto.get_text(strip=True) if el_dto else ""
                en_oferta = bool(p_antes and p_antes > precio) or bool(etiq)

                el_info = card.select_one("[data-testid='tag-info']")
                info_txt = el_info.get_text(" ", strip=True) if el_info else ""
                m_u = re.search(r"(kg|l|ud|100\s*ml|100\s*g|capsula)\s*=\s*(\d+[.,]\d{2})", info_txt, re.I)
                p_unidad = float(m_u.group(2).replace(",", ".")) if m_u else None
                u_medida = m_u.group(1).lower() if m_u else ""

                el_img = card.select_one("img")
                img = ""
                if el_img:
                    img = el_img.get("src") or el_img.get("data-src") or ""
                    if img.startswith("/"):
                        img = urljoin(DOMINIO, img)

                lista.append({
                    "supermercado": "Aldi",
                    "seccion": seccion,
                    "categoria": seccion,
                    "producto": nombre,
                    "precio": precio,
                    "precio_unidad": p_unidad,
                    "unidad_medida": u_medida,
                    "en_oferta": en_oferta,
                    "precio_antes": p_antes,
                    "etiqueta_oferta": etiq,
                    "imagen": img,
                })
                nuevos += 1
            if nuevos > 0:
                print(f"  -> {ruta}: +{nuevos} productos")
            time.sleep(0.2)
        except Exception as e:
            print(f"  Aviso en {ruta}: {e}")
    return lista


if __name__ == "__main__":
    res = extraer_aldi()
    print(f"\nTotal extraído de Aldi: {len(res)} productos.")
