import requests
import json
import os
import time

def _recorrer_productos(nodo, seccion, categoria, productos_limpios, ids_vistos):
    for item in nodo.get("products", []):
        prod_id = item.get("id")
        if prod_id in ids_vistos:
            continue
        ids_vistos.add(prod_id)

        info_precio = item.get("price_instructions", {})
        nombre = item.get("display_name")
        precio = info_precio.get("unit_price")
        precio_anterior = info_precio.get("previous_unit_price")
        precio_bulk = info_precio.get("bulk_price")
        unidad_ref = info_precio.get("reference_format")
        imagen = item.get("thumbnail", "")

        precio_f = float(precio) if precio else 0.0
        antes_f = float(precio_anterior) if precio_anterior else None
        etiqueta = None
        if antes_f and antes_f > precio_f:
            dto = round((1 - (precio_f / antes_f)) * 100)
            etiqueta = f"-{dto}%" if dto > 0 else "Oferta"

        productos_limpios.append({
            "supermercado": "Mercadona",
            "seccion": seccion,
            "categoria": categoria,
            "producto": nombre,
            "precio": precio_f,
            "precio_unidad": float(precio_bulk) if precio_bulk else None,
            "unidad_medida": unidad_ref,
            "en_oferta": antes_f is not None,
            "precio_antes": antes_f,
            "etiqueta_oferta": etiqueta,
            "imagen": imagen
        })

    for subnodo in nodo.get("categories", []):
        _recorrer_productos(subnodo, seccion, categoria, productos_limpios, ids_vistos)

def extraer_mercadona():
    dominio = "https://" + "tienda.mercadona.es"
    almacenes = ["mad1", "vlc1"]
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json, text/plain, */*",
        "Accept-Language": "es-ES,es;q=0.9"
    }

    print("Obteniendo índice de categorías de Mercadona (Madrid + general)...")
    resp_indice = requests.get(f"{dominio}/api/categories/?wh=mad1", headers=headers, timeout=20)
    if resp_indice.status_code != 200:
        print(f"Error al obtener el índice: Código {resp_indice.status_code}")
        return []

    categorias_principales = resp_indice.json().get("results", [])
    subcategorias = []

    for cat in categorias_principales:
        for sub in cat.get("categories", []):
            subcategorias.append({
                "id": sub.get("id"),
                "nombre_seccion": cat.get("name"),
                "nombre_sub": sub.get("name")
            })

    print(f"Detectadas {len(subcategorias)} subcategorías. Descargando productos...")

    productos_limpios = []
    ids_vistos = set()

    for indice, sub in enumerate(subcategorias, start=1):
        for wh in almacenes:
            url_sub = f"{dominio}/api/categories/{sub['id']}/?wh={wh}"
            try:
                resp_sub = requests.get(url_sub, headers=headers, timeout=20)
                if resp_sub.status_code == 200:
                    datos_sub = resp_sub.json()
                    _recorrer_productos(datos_sub, sub["nombre_seccion"], sub["nombre_sub"], productos_limpios, ids_vistos)
            except Exception as e:
                print(f"[{indice}/{len(subcategorias)}] Error ({wh}) en {sub['nombre_sub']}: {e}")
            time.sleep(0.15)
        if indice % 20 == 0 or indice == len(subcategorias):
            print(f"[{indice}/{len(subcategorias)}] Acumulados: {len(productos_limpios)}")

    return productos_limpios

def extraer_todo_mercadona():
    return extraer_mercadona()

if __name__ == "__main__":
    prods = extraer_mercadona()
    print(f"Total Mercadona extraídos: {len(prods)}")
