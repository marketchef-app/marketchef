import html
import json
import re
import time
from urllib.parse import urljoin, quote
from bs4 import BeautifulSoup
from curl_cffi import requests

DOMINIO = "https://lidl.es"


def _normalizar_seccion(texto_categoria):
    t = (texto_categoria or "").lower()
    if any(k in t for k in ("fruta", "verdura", "hortaliza", "f+v")):
        return "Frutas y Verduras"
    if any(k in t for k in ("carne", "pollo", "cerdo", "ternera", "pavo", "ave")):
        return "Carnicería"
    if any(k in t for k in ("pescado", "marisco", "salmón", "salmon", "gamb", "atún", "atun", "merluza")):
        return "Pescadería"
    if any(k in t for k in ("embutido", "jamón", "jamon", "queso", "charcut")):
        return "Charcutería y Quesos"
    if any(k in t for k in ("lácteo", "lacteo", "leche", "yogur", "huevo", "mantequilla")):
        return "Lácteos y Huevos"
    if any(k in t for k in ("pan", "boller", "dulce", "turr", "galleta", "chocolat", "desayun")):
        return "Panadería y Dulces"
    if any(k in t for k in ("congelad", "helad")):
        return "Congelados"
    if any(k in t for k in ("bebida", "agua", "zumo", "refresco", "cerveza", "vino", "café", "cafe")):
        return "Bebidas"
    if any(k in t for k in ("limpieza", "detergente", "droguer", "hogar")):
        return "Limpieza y Hogar"
    if any(k in t for k in ("higiene", "cuidado", "cosmét", "cosmet", "baño")):
        return "Cuidado Personal"
    if any(k in t for k in ("mascota", "perro", "gato", "jabon", "colonia", "perfume", "laca", "maquillaje", "fregona", "estropajo", "bayeta", "carne", "pescado", "queso", "yogur", "vino", "cerveza", "chocolate")):
        return "Mascotas"
    if any(k in t for k in ("bebé", "bebe", "infantil", "pañal")):
        return "Bebé"
    return "Despensa"


def _es_alimentacion_o_super(item):
    kf = item.get("keyfacts") or {}
    cat_path = f"{kf.get('wonCategoryPrimary', '')} {kf.get('analyticsCategory', '')}".lower()
    if any(x in cat_path for x in ("bricolaje", "moda", "juguete", "deporte", "jardín", "jardin", "textil", "mueble", "herramienta", "electrodoméstic")):
        return False
    return True


def _buscar_productos_en_objeto(obj, encontrados):
    if isinstance(obj, dict):
        cand = obj.get("gridbox", {}).get("data") if isinstance(obj.get("gridbox"), dict) else obj
        if isinstance(cand, dict) and (cand.get("itemId") or cand.get("productId") or cand.get("code")) and (cand.get("fullTitle") or cand.get("title") or (isinstance(cand.get("keyfacts"), dict) and (cand["keyfacts"].get("title") or cand["keyfacts"].get("fullTitle")))):
            encontrados.append(cand)
        for v in obj.values():
            _buscar_productos_en_objeto(v, encontrados)
    elif isinstance(obj, list):
        for elem in obj:
            _buscar_productos_en_objeto(elem, encontrados)


def _procesar_item_lidl(item, ids_vistos, productos_lidl):
    item_id = str(item.get("itemId") or item.get("productId") or item.get("code") or "")
    if not item_id or item_id in ids_vistos:
        return False
    if not _es_alimentacion_o_super(item):
        return False

    kf = item.get("keyfacts") or {}
    nombre = re.sub(r"\s+", " ", item.get("fullTitle") or item.get("title") or kf.get("title") or kf.get("fullTitle") or "").strip()
    if not nombre:
        return False

    price_obj = item.get("price") or {}
    precio_num = price_obj.get("price")
    if precio_num is None:
        return False
    try:
        precio_num = float(precio_num)
    except (ValueError, TypeError):
        return False
    if precio_num <= 0:
        return False

    precio_antes = price_obj.get("oldPrice")
    en_oferta = False
    etiqueta_oferta = ""

    if precio_antes:
        try:
            precio_antes = float(precio_antes)
            if precio_antes > precio_num:
                en_oferta = True
                dto = round((1 - (precio_num / precio_antes)) * 100)
                etiqueta_oferta = f"-{dto}%" if dto > 0 else "Oferta"
            else:
                precio_antes = None
        except (ValueError, TypeError):
            precio_antes = None

    discount_info = price_obj.get("discount") or {}
    if not etiqueta_oferta and isinstance(discount_info, dict):
        txt_dto = discount_info.get("percentageDiscount") or discount_info.get("discountText")
        if txt_dto:
            en_oferta = True
            etiqueta_oferta = str(txt_dto)

    precio_unidad = None
    unidad_medida = ""
    base_price = price_obj.get("basePrice") or {}
    if isinstance(base_price, dict) and base_price.get("price"):
        try:
            precio_unidad = float(base_price["price"])
            u_txt = str(base_price.get("text", "")).lower()
            unidad_medida = "kg" if "kg" in u_txt else ("L" if "l" in u_txt else "ud")
        except (ValueError, TypeError):
            pass

    imagen = item.get("image") or ""
    if not imagen and isinstance(item.get("images"), list) and item["images"]:
        imagen = item["images"][0]
    if imagen.startswith("//"):
        imagen = "https:" + imagen
    elif imagen.startswith("/"):
        imagen = urljoin(DOMINIO, imagen)

    seccion = _normalizar_seccion(f"{kf.get('wonCategoryPrimary', '')} {kf.get('analyticsCategory', '')} {nombre}")

    ids_vistos.add(item_id)
    productos_lidl.append({
        "supermercado": "Lidl",
        "seccion": seccion,
        "categoria": seccion,
        "producto": nombre,
        "precio": precio_num,
        "precio_unidad": precio_unidad,
        "unidad_medida": unidad_medida,
        "en_oferta": en_oferta,
        "precio_antes": precio_antes,
        "etiqueta_oferta": etiqueta_oferta,
        "imagen": imagen,
    })
    return True


def _descubrir_rutas(sesion):
    rutas = [
        "/c/alimentacion/s10068374",
        "/c/frescos-frutas-y-verduras/s10089404",
        "/c/frescos-pescado/s10089403",
        "/c/frescos-carne/s10089402",
        "/c/panaderia/s10094507",
        "/c/limpieza-del-hogar/s10068259",
        "/c/mascotas/s10068378",
    ]
    excluir = ("bricolaje", "moda", "juguete", "deporte", "jardin", "parkside", "crivit", "esmara", "livergy", "playtive", "mueble", "textil", "bano")
    try:
        r_home = sesion.get(DOMINIO, timeout=15)
        for href in re.findall(r'href=["\'](/(?:c|h)/[^"\'?#]+)["\']', r_home.text):
            low = href.lower()
            if any(x in low for x in excluir):
                continue
            if any(k in low for k in ("aliment", "fresc", "oferta", "super", "finde", "bajad", "marcas-de-siempre", "navidad", "magia", "alesto", "mascota", "limpieza", "store", "a10", "s10")):
                if href not in rutas:
                    rutas.append(href)
    except Exception as e:
        print(f"  Aviso descubriendo rutas Lidl: {e}")
    return rutas[:90]


def extraer_lidl(max_paginas=18):
    sesion = requests.Session(impersonate="chrome")
    print("Conectando con Lidl España...")
    rutas = _descubrir_rutas(sesion)
    print(f"  Rutas activas detectadas en Lidl: {len(rutas)}")

    productos_lidl = []
    ids_vistos = set()

    # 1. Recorrido por rutas de categorías y promociones
    for ruta in rutas:
        base_url = urljoin(DOMINIO, ruta)
        nuevos_ruta = 0
        for pag in range(max_paginas):
            offset = pag * 24
            url = base_url if offset == 0 else f"{base_url}?offset={offset}"
            try:
                r = sesion.get(url, timeout=15)
                if r.status_code != 200:
                    break

                soup = BeautifulSoup(r.text, "html.parser")
                objetos_crudos = []

                for tag in soup.find_all(attrs=True):
                    for val in tag.attrs.values():
                        if isinstance(val, str) and "itemId" in val and "keyfacts" in val:
                            try:
                                data = json.loads(html.unescape(val))
                                _buscar_productos_en_objeto(data, objetos_crudos)
                            except Exception:
                                pass

                for sc in soup.find_all("script"):
                    txt = sc.string or ""
                    if "itemId" in txt and "keyfacts" in txt:
                        try:
                            data = json.loads(txt)
                            _buscar_productos_en_objeto(data, objetos_crudos)
                        except Exception:
                            pass

                if not objetos_crudos:
                    break

                nuevos_pag = 0
                for item in objetos_crudos:
                    if _procesar_item_lidl(item, ids_vistos, productos_lidl):
                        nuevos_ruta += 1
                        nuevos_pag += 1

                if nuevos_pag == 0:
                    break
                time.sleep(0.2)
            except Exception as e:
                print(f"  Aviso en {url}: {e}")
                break

        if nuevos_ruta > 0:
            print(f"  -> {ruta}: +{nuevos_ruta} productos")

    # 2. Ampliación mediante API de búsqueda de Lidl para básicos de supermercado
    terminos_busqueda = [
        "leche", "huevos", "pan", "aceite", "oliva", "girasol", "arroz", "pasta",
        "macarrones", "espaguetis", "fideos", "pollo", "pavo", "cerdo", "ternera",
        "carne", "hamburguesa", "salchicha", "jamon", "chorizo", "salchichon", "lomo",
        "queso", "mozzarella", "cheddar", "yogur", "kefir", "natillas", "flan",
        "mantequilla", "margarina", "nata", "pescado", "salmon", "atun", "merluza",
        "bacalao", "sardina", "anchoa", "gamba", "langostino", "mejillon", "calamar",
        "tomate", "patata", "cebolla", "ajo", "zanahoria", "pimiento", "calabacin",
        "pepino", "lechuga", "espinaca", "brocoli", "champinon", "fruta", "verdura",
        "platano", "manzana", "naranja", "mandarina", "pera", "fresa", "uva", "limon",
        "aguacate", "agua", "zumo", "refresco", "cola", "tonica", "cafe", "infusion",
        "te", "cacao", "cerveza", "vino", "cava", "sidra", "vermut", "azucar", "sal",
        "harina", "levadura", "vinagre", "mayonesa", "ketchup", "mostaza", "especias",
        "lentejas", "garbanzos", "alubias", "guisantes", "maiz", "aceitunas", "conserva",
        "galletas", "cereales", "avena", "mermelada", "miel", "chocolate", "bombon",
        "turron", "polvoron", "mantecado", "panettone", "roscon", "navidad", "deluxe",
        "favorina", "alesto", "milbona", "ocean sea", "solevita", "vemondo",
        "frutos secos", "nueces", "almendras", "anacardos", "pistachos", "patatas fritas",
        "pizza", "lasana", "croquetas", "helado", "detergente", "suavizante", "lavavajillas",
        "lejia", "limpiador", "papel higienico", "papel cocina", "servilletas",
        "gel", "champu", "desodorante", "pasta dientes", "crema", "panales", "perro", "gato", "jabon", "colonia", "perfume", "laca", "maquillaje", "fregona", "estropajo", "bayeta", "carne", "pescado", "queso", "yogur", "vino", "cerveza", "chocolate"
    ]
    nuevos_api = 0
    for q in terminos_busqueda:
        for offset in (0, 48, 96, 144, 192):
            api_url = f"{DOMINIO}/q/api/search?q={quote(q)}&assortment=ES&locale=es_ES&version=v2.0.0&fetchsize=48&offset={offset}"
            try:
                r_api = sesion.get(api_url, timeout=12)
                if r_api.status_code != 200:
                    break
                data_api = r_api.json()
                objetos_api = []
                _buscar_productos_en_objeto(data_api, objetos_api)
                if not objetos_api:
                    break
                nuevos_lote = 0
                for item in objetos_api:
                    if _procesar_item_lidl(item, ids_vistos, productos_lidl):
                        nuevos_api += 1
                        nuevos_lote += 1
                if nuevos_lote == 0 and len(objetos_api) < 48:
                    break
                time.sleep(0.12)
            except Exception:
                break

    if nuevos_api > 0:
        print(f"  -> API búsqueda Lidl: +{nuevos_api} productos adicionales")

    return productos_lidl


if __name__ == "__main__":
    lista = extraer_lidl()
    print(f"\nTotal extraído de Lidl: {len(lista)} productos.")
