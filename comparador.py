import unicodedata
import webbrowser

import enalquiler
import fotocasa
import habitaclia
import pisos
from comun import CAPITALES, crear_driver, sacar_numero

# Nombre de la web -> función que extrae los pisos de UNA capital
SCRAPERS = {
    "Fotocasa": fotocasa.extraer_ciudad,
    "Habitaclia": habitaclia.extraer_ciudad,
    "Pisos.com": pisos.extraer_ciudad,
    "Enalquiler": enalquiler.extraer_ciudad,
}

# Filtros para descartar anuncios raros (habitaciones, errores, precios simbólicos...)
PRECIO_MIN = 100   # €/mes
METROS_MIN = 20    # m²
PRECIO_M2_MIN = 4  # €/m²: en una capital, menos de esto es un error o un alquiler por días
# Si el precio lleva alguna de estas palabras no es un precio mensual
PRECIO_NO_MENSUAL = ["semana", "día", "dia", "noche", "temporada"]


def normalizar(texto):
    """Minúsculas y sin tildes: 'Mérida' -> 'merida'."""
    sin_tildes = unicodedata.normalize("NFD", texto.lower())
    return "".join(c for c in sin_tildes if unicodedata.category(c) != "Mn").strip()


def buscar_capital(texto):
    """Dado lo que ha escrito el usuario, devuelve (capital, mensaje_error).
    Si la encuentra: (capital, None). Si no: (None, explicación)."""
    entrada = normalizar(texto)
    if not entrada:
        return None, "No has escrito ninguna capital."

    exactas = [c for c in CAPITALES if normalizar(c) == entrada]
    parciales = [c for c in CAPITALES if entrada in normalizar(c)]
    candidatas = exactas or parciales

    if len(candidatas) == 1:
        return candidatas[0], None
    if len(candidatas) > 1:
        return None, "Hay varias opciones, sé más concreto: " + ", ".join(candidatas)
    return None, "No reconozco esa capital. Opciones: " + ", ".join(CAPITALES)


def pedir_capital():
    """Versión por consola: pregunta hasta que escriba una capital válida."""
    while True:
        texto = input("\nIntroduce una capital (o 'salir'): ")
        if normalizar(texto) == "salir":
            return None
        capital, error = buscar_capital(texto)
        if capital:
            return capital
        print(error)


def calcular_pisos_validos(web, lista_pisos):
    """Convierte el texto en números, descarta anuncios inválidos y calcula €/m²."""
    validos = []
    for piso in lista_pisos:
        texto_precio = piso.get("Precio", "").lower()
        if any(palabra in texto_precio for palabra in PRECIO_NO_MENSUAL):
            continue  # precio por semana/día/noche: no es comparable
        precio = sacar_numero(texto_precio)
        metros = sacar_numero(piso.get("Metros cuadrados", ""))
        if precio < PRECIO_MIN or metros < METROS_MIN:
            continue
        if precio / metros < PRECIO_M2_MIN:
            continue  # demasiado barato para ser real (vacacional, error...)
        validos.append({
            "Web": web,
            "Precio": precio,
            "Metros": metros,
            "Precio_m2": precio / metros,
            "Enlace": piso.get("Enlace", ""),
        })
    return validos


def texto_piso(piso):
    """Devuelve el piso como texto (para imprimirlo o mandarlo por el socket)."""
    return (f"   {piso['Precio']:.0f} €/mes | {piso['Metros']:g} m² "
            f"-> {piso['Precio_m2']:.2f} €/m²\n"
            f"   Enlace: {piso['Enlace'] or 'no disponible'}")


def comparar(capital):
    """Recorre las webs y devuelve (mejores_por_web, mejor_de_todas).
    mejor_de_todas es None si no hay ningún piso válido."""
    driver = crear_driver()
    mejores_por_web = {}
    todos_los_validos = []

    try:
        for web, extraer in SCRAPERS.items():
            print(f"[{web}] extrayendo...")
            try:
                lista = extraer(driver, capital)
            except Exception as e:
                print(f"   FALLO en {web}: {type(e).__name__} | {str(e)[:120]}")
                continue

            validos = calcular_pisos_validos(web, lista)
            print(f"   {len(lista)} anuncios leídos, {len(validos)} válidos")
            if validos:
                mejores_por_web[web] = min(validos, key=lambda p: p["Precio_m2"])
                todos_los_validos.extend(validos)
    finally:
        driver.quit()

    mejor = None
    if todos_los_validos:
        mejor = min(todos_los_validos, key=lambda p: p["Precio_m2"])
    return mejores_por_web, mejor


def informe(capital, mejores_por_web, mejor):
    """Construye el texto con el resultado completo."""
    lineas = [f"=== PISO MÁS BARATO POR m² EN {capital.upper()} (por web) ==="]
    for web in SCRAPERS:
        if web in mejores_por_web:
            lineas.append(f"{web}:")
            lineas.append(texto_piso(mejores_por_web[web]))
        else:
            lineas.append(f"{web}: sin datos válidos")

    if mejor:
        lineas.append(f"\n=== MEJOR OPCIÓN DE LAS {len(SCRAPERS)} WEBS: {mejor['Web']} ===")
        lineas.append(texto_piso(mejor))
    else:
        lineas.append("\nNo se encontraron pisos válidos en ninguna web.")
    return "\n".join(lineas)


def main():
    """Uso sin sockets, todo desde la consola (sirve para probar)."""
    capital = pedir_capital()
    if capital is None:
        return

    print(f"\nBuscando pisos en {capital} en las {len(SCRAPERS)} webs...\n")
    mejores_por_web, mejor = comparar(capital)
    print("\n" + informe(capital, mejores_por_web, mejor))

    if mejor and mejor["Enlace"]:
        print("\nAbriendo el anuncio en tu navegador...")
        webbrowser.open(mejor["Enlace"])


if __name__ == "__main__":
    main()
