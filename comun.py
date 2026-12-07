import json
import re

from selenium import webdriver
from selenium.webdriver.common.by import By

# Las 17 capitales autonómicas (Canarias tiene dos) + Ceuta y Melilla
CAPITALES = [
    "Sevilla", "Zaragoza", "Oviedo", "Palma de Mallorca",
    "Las Palmas de Gran Canaria", "Santa Cruz de Tenerife", "Santander",
    "Valladolid", "Toledo", "Barcelona", "Valencia", "Mérida",
    "Santiago de Compostela", "Logroño", "Madrid", "Murcia", "Pamplona",
    "Vitoria-Gasteiz", "Ceuta", "Melilla",
]


def crear_driver():
    driver = webdriver.Chrome()
    driver.maximize_window()
    return driver


def sacar_numero(texto):
    """'1.200 € /mes' -> 1200.0 | '62,5 m²' -> 62.5 | 'No especificado' -> 0.0"""
    m = re.search(r"\d[\d.,]*", str(texto))
    if not m:
        return 0.0
    n = m.group(0).rstrip(".,")
    if re.fullmatch(r"\d{1,3}(\.\d{3})+", n):      # 1.200 o 1.200.000 (miles)
        n = n.replace(".", "")
    elif "," in n:                                  # 1.200,50 o 62,5 (decimal)
        n = n.replace(".", "").replace(",", ".")
    return float(n)


# Si justo antes de los m² aparece una de estas palabras, esos metros NO son del piso
PALABRAS_NO_PISO = ["terraza", "jardín", "jardin", "parcela", "solar", "garaje", "trastero", "patio"]


def sacar_metros(texto):
    """Busca '62 m²', '70m2' o '75,5 m²' en un texto. No confunde '15 €/m²'.
    Se salta los metros de terraza, jardín, parcela... y devuelve los del piso."""
    for m in re.finditer(r"(\d+(?:[.,]\d+)?)\s*m\s*(?:²|2)(?!\d)", texto):
        antes = texto[max(0, m.start() - 20):m.start()].lower()  # 20 letras anteriores
        if any(palabra in antes for palabra in PALABRAS_NO_PISO):
            continue
        return f"{m.group(1)} m²"
    return "No especificado"


# Enlaces que NO son el anuncio (la ficha de la inmobiliaria, etc.)
ENLACES_NO_ANUNCIO = ["/inmobiliaria/", "/inmobiliarias/", "/agencia/", "/profesional/"]


def sacar_enlace(tarjeta):
    """Devuelve la URL (absoluta) del primer enlace del anuncio dentro de la tarjeta.
    Se salta los enlaces a la página de la inmobiliaria."""
    for a in tarjeta.find_elements(By.TAG_NAME, "a"):
        href = a.get_attribute("href") or ""
        if not href.startswith("http") or href.rstrip("/").endswith("#"):
            continue
        if any(trozo in href for trozo in ENLACES_NO_ANUNCIO):
            continue
        return href
    return ""


def ejecutar_todas(extraer_ciudad, nombre_web):
    """Para probar un scraper suelto: recorre todas las capitales y guarda un JSON."""
    driver = crear_driver()
    resultado = {}
    try:
        for ciudad in CAPITALES:
            print(f"[{nombre_web}] Extrayendo {ciudad}...")
            try:
                resultado[ciudad] = extraer_ciudad(driver, ciudad)
            except Exception as e:
                print(f"   FALLO: {type(e).__name__} | {str(e)[:150]}")
                resultado[ciudad] = []
    finally:
        driver.quit()

    print("\nEXTRACCIÓN FINALIZADA\n")
    for capital, pisos in resultado.items():
        print(f"=== {capital} ({len(pisos)} pisos) ===")
        print(pisos)
        print()

    with open(f"diccionario_{nombre_web.lower()}.json", "w", encoding="utf-8") as f:
        json.dump(resultado, f, ensure_ascii=False, indent=2)
    return resultado
