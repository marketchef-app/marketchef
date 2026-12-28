import time
from curl_cffi import requests

API_SEARCH = "https://api." + "empathy" + ".co" + "/search/v1/query/carrefour/search"
HEADERS = {
    "Accept": "application/json",
    "Origin": "https://www.carrefour.es",
    "Referer": "https://www.carrefour.es/",
}

# Búsquedas organizadas por sección de supermercado para cubrir todo el catálogo
CONSULTAS_SECCION = {
    "Lácteos y Huevos": ["leche", "yogur", "huevos", "mantequilla", "nata", "batido"],
    "Charcutería y Quesos": ["queso", "jamon", "fuet", "chorizo", "salchichon", "pavo"],
    "Carnicería": ["pollo", "ternera", "cerdo", "carne picada", "hamburguesa", "lomo"],
    "Pescadería": ["salmon", "merluza", "atun", "langostinos", "bacalao", "mejillones", "lubina", "dorada", "rape", "lenguado", "rodaballo", "gambas", "calamar", "pulpo", "sepia", "boqueron", "sardina", "trucha", "emperador", "pescadilla", "pescado fresco"],
    "Frutas y Verduras": ["platano", "manzana", "tomate", "patata", "cebolla", "lechuga", "limon", "naranja", "mandarina", "uva", "calabacin", "pimiento", "zanahoria", "pera", "fresa", "aguacate"],
    "Panadería y Dulces": ["pan", "galletas", "chocolate", "magdalenas", "cereales", "croissant"],
    "Despensa": ["aceite", "arroz", "pasta", "macarrones", "tomate frito", "legumbres", "cafe", "conservas", "harina", "azucar"],
    "Bebidas": ["agua", "cerveza", "vino", "refresco", "zumo", "cola"],
    "Congelados": ["pizza", "helado", "croquetas", "patatas congeladas", "guisantes"],
    "Limpieza y Hogar": ["detergente", "suavizante", "lejia", "lavavajillas", "papel higienico"],
    "Perfumería e Higiene": ["champu", "gel de baño", "pasta de dientes", "desodorante", "crema"],
}


def extraer_carrefour():
    lista = []
    vistos = set()
    print("  Consultando catálogo de supermercado Carrefour...")

    for seccion, terminos in CONSULTAS_SECCION.items():
        nuevos_seccion = 0
        for termino in terminos:
            try:
                params = {
                    "query": termino,
                    "scope": "desktop",
                    "lang": "es",
                    "rows": 48,
                    "start": 0,
                    "origin": "default",
                    "f.document_type": "food",
                }
                r = requests.get(
                    API_SEARCH,
                    params=params,
                    headers=HEADERS,
                    impersonate="chrome",
                    timeout=20,
                )
                if r.status_code != 200:
                    continue

                productos = r.json().get("catalog", {}).get("content", [])
                for item in productos:
                    # Solo productos activos de alimentación/supermercado
                    if not item.get("active_food", True):
                        continue

                    nombre = (item.get("display_name") or "").strip()
                    precio = item.get("active_price")
                    if not nombre or precio is None:
                        continue

                    precio = float(precio)
                    prod_id = item.get("product_id") or f"{nombre.lower()}_{precio}"
                    if prod_id in vistos:
                        continue
                    vistos.add(prod_id)

                    # Cálculo exacto del precio por kg / litro / unidad
                    factor = item.get("unit_conversion_factor")
                    u_medida = (item.get("measure_unit") or item.get("unit_short_name") or "").lower()
                    p_unidad = None
                    if factor and float(factor) > 0:
                        p_unidad = round(precio / float(factor), 2)

                    # Imagen HD
                    img_dict = item.get("image_path") or {}
                    img = img_dict.get("food") or item.get("image_for_play_service") or ""

                    lista.append({
                        "supermercado": "Carrefour",
                        "seccion": seccion,
                        "categoria": seccion,
                        "producto": nombre,
                        "precio": precio,
                        "precio_unidad": p_unidad,
                        "unidad_medida": u_medida,
                        "en_oferta": False,
                        "precio_antes": None,
                        "etiqueta_oferta": "",
                        "imagen": img,
                    })
                    nuevos_seccion += 1

                time.sleep(0.15)
            except Exception as e:
                print(f"  Aviso en Carrefour ('{termino}'): {e}")

        if nuevos_seccion > 0:
            print(f"  -> {seccion}: +{nuevos_seccion} productos")

    return lista


if __name__ == "__main__":
    res = extraer_carrefour()
    print(f"\nTotal extraído de Carrefour: {len(res)} productos.")
