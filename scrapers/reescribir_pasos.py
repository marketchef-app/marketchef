import json
import os
import re
import shutil

RUTA_OBJETIVO = "web/recetas_cocina_limpias.json"
RUTA_BACKUP = "web/recetas_cocina_limpias_backup.json"

# Frases de relleno o estilo blog que eliminamos
RELLENO = [
    r"en primer lugar,?\s*",
    r"para empezar,?\s*",
    r"a continuación,?\s*",
    r"por último,?\s*",
    r"finalmente,?\s*",
    r"como veis,?\s*",
    r"si queréis,?\s*",
    r"si lo deseas,?\s*",
    r"os recomiendo que\s*",
    r"te recomiendo que\s*",
    r"veréis qué rico queda\.?",
    r"¡listo!?",
    r"¡a disfrutar!?",
    r"¡buen provecho!?",
    r"¡que aproveche!?",
    r"espero que os guste\.?",
]

# Transforma verbos personales ("picamos", "añadimos") a infinitivo esquemático
REEMPLAZOS_VERBOS = {
    r"\bpicamos\b": "Picar",
    r"\btroceamos\b": "Trocear",
    r"\bcortamos\b": "Cortar",
    r"\bpelamos\b": "Pelar",
    r"\blavamos\b": "Lavar",
    r"\bañadimos\b": "Añadir",
    r"\bincorporamos\b": "Incorporar",
    r"\bagregamos\b": "Agregar",
    r"\bechamos\b": "Echar",
    r"\bvertemos\b": "Verter",
    r"\bmezclamos\b": "Mezclar",
    r"\bremovemos\b": "Remover",
    r"\bbatimos\b": "Batir",
    r"\bsalpimentamos\b": "Salpimentar",
    r"\bsofreímos\b": "Sofreír",
    r"\bpochamos\b": "Pochar",
    r"\bdoramos\b": "Dorar",
    r"\bfreímos\b": "Freír",
    r"\bcocinamos\b": "Cocinar",
    r"\bhervimos\b": "Hervir",
    r"\bcubrimos\b": "Cubrir",
    r"\btapamos\b": "Tapar",
    r"\bhorneamos\b": "Hornear",
    r"\bprecalentamos\b": "Precalentar",
    r"\bcalentamos\b": "Calentar",
    r"\bservimos\b": "Servir",
    r"\bemplatamos\b": "Emplatar",
    r"\bdejamos\b": "Dejar",
    r"\breservamos\b": "Reservar",
    r"\bcolocamos\b": "Colocar",
    r"\bponemos\b": "Poner",
    r"\bretiramos\b": "Retirar",
    r"\bescurrimos\b": "Escurrir",
    r"\btrituramos\b": "Triturar",
    r"\bprogramamos\b": "Programar",
}

def limpiar_ingrediente(txt):
    t = re.sub(r"(\d)([a-zA-Z])", r"\1 \2", str(txt))
    t = re.sub(r"\bteaspoons?\b", "cucharadita", t, flags=re.IGNORECASE)
    t = re.sub(r"\btablespoons?\b", "cucharada", t, flags=re.IGNORECASE)
    t = re.sub(r"\bcups?\b", "taza", t, flags=re.IGNORECASE)
    t = re.sub(r"\bgrams?\b", "g", t, flags=re.IGNORECASE)
    return re.sub(r"\s+", " ", t).strip()

def limpiar_paso(texto):
    t = texto.strip()
    if re.search(r"https?://", t, flags=re.IGNORECASE) or re.match(r"^(\d+\.\s*)?(En\s*\|?\s*)?\[.+\]\(.*\)$", t, flags=re.IGNORECASE):
        return ""
    t = re.sub(r"^\d+\.\s*", "", t)
    t = re.sub(r"^#+\s*", "", t).strip()
    t = re.sub(r"\[([^\]]+)\]\(https?://[^\)]+\)", r"\1", t)
    for patron in RELLENO:
        t = re.sub(patron, "", t, flags=re.IGNORECASE)

    for patron, reemplazo in REEMPLAZOS_VERBOS.items():
        t = re.sub(patron, reemplazo, t, flags=re.IGNORECASE)

    t = re.sub(r"\s+", " ", t).strip(" ,;-")
    if t:
        t = t[0].upper() + t[1:]
        if not t.endswith("."):
            t += "."
    return t

def main():
    if not os.path.exists(RUTA_OBJETIVO):
        print(f"⚠️ No se encontró {RUTA_OBJETIVO}")
        return

    # 1. Crear copia de seguridad antes de tocar nada
    shutil.copy2(RUTA_OBJETIVO, RUTA_BACKUP)
    print(f"📦 Copia de seguridad creada en {RUTA_BACKUP}")

    with open(RUTA_OBJETIVO, "r", encoding="utf-8") as f:
        data = json.load(f)

    es_dict = isinstance(data, dict) and "recetas" in data
    recetas = data["recetas"] if es_dict else data

    procesadas_nuevas = 0

    for receta in recetas:
        # Limpiar unidades en inglés de ingredientes en todas las recetas
        if "ingredientes" in receta and isinstance(receta["ingredientes"], list):
            ings_limpios = []
            for ing in receta["ingredientes"]:
                if isinstance(ing, str):
                    ings_limpios.append(limpiar_ingrediente(ing))
                elif isinstance(ing, dict):
                    if "original" in ing:
                        ing["original"] = limpiar_ingrediente(ing["original"])
                    ings_limpios.append(ing)
            receta["ingredientes"] = ings_limpios

        # Procesar pasos solo si la receta aún no estaba marcada como esquemática
        if not receta.get("pasos_esquematicos"):
            pasos_orig = receta.get("pasos", [])
            pasos_esquematicos = []
            for paso in pasos_orig:
                frases = re.split(r'(?<=[.!?])\s+', str(paso))
                for frase in frases:
                    limpia = limpiar_paso(frase)
                    if len(limpia) > 12:
                        pasos_esquematicos.append(limpia)
            receta["pasos"] = pasos_esquematicos
            receta["pasos_esquematicos"] = True
            procesadas_nuevas += 1

    salida = {"recetas": recetas} if es_dict else recetas
    with open(RUTA_OBJETIVO, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=2)

    print(f"✅ ¡Listo! Total recetas: {len(recetas)} | Nuevas transformadas ahora: {procesadas_nuevas}")

if __name__ == "__main__":
    main()
