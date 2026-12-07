import time

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from comun import ejecutar_todas, sacar_enlace, sacar_metros

# Capital -> formato en la URL de Fotocasa
# (Ceuta y Melilla: no estaban en tu código; si Fotocasa no las tiene, devolverá [])
SLUGS = {
    "Sevilla": "sevilla-capital",
    "Zaragoza": "zaragoza-capital",
    "Oviedo": "oviedo",
    "Palma de Mallorca": "palma-de-mallorca",
    "Santa Cruz de Tenerife": "santa-cruz-de-tenerife-capital",
    "Las Palmas de Gran Canaria": "las-palmas-de-gran-canaria",
    "Santander": "santander",
    "Valladolid": "valladolid-capital",
    "Toledo": "toledo-capital",
    "Barcelona": "barcelona-capital",
    "Mérida": "merida-capital",
    "Santiago de Compostela": "santiago-de-compostela",
    "Madrid": "madrid-capital",
    "Murcia": "murcia-capital",
    "Pamplona": "pamplona-iruna",
    "Valencia": "valencia-capital",
    "Logroño": "logrono",
    "Vitoria-Gasteiz": "vitoria-gasteiz",
    "Ceuta": "ceuta-capital",
    "Melilla": "melilla-capital",
}

_cookies_aceptadas = False


def _aceptar_cookies(driver):
    global _cookies_aceptadas
    if _cookies_aceptadas:
        return
    try:
        WebDriverWait(driver, 8).until(
            EC.element_to_be_clickable((By.ID, "didomi-notice-agree-button"))
        ).click()
    except TimeoutException:
        pass
    _cookies_aceptadas = True


def elegir_precio(texto):
    """De todas las líneas con '€', se queda con la del precio del alquiler.
    Ignora avisos tipo 'Ha bajado 50 €' y precios por m² ('15 €/m²')."""
    candidatas = []
    for linea in texto.split("\n"):
        l = linea.lower()
        if "€" not in l or "baj" in l or "€/m²" in l.replace(" ", ""):
            continue
        if "mes" in l:          # '1.200 €/mes' es seguro el precio
            return linea
        candidatas.append(linea)
    return candidatas[0] if candidatas else None


def extraer_ciudad(driver, ciudad):
    """Devuelve [{'Precio': '1.200 €/mes', 'Metros cuadrados': '62 m²'}, ...]"""
    slug = SLUGS.get(ciudad)
    if not slug:
        return []

    driver.get(f"https://www.fotocasa.es/es/alquiler/pisos/{slug}/todas-las-zonas/l")
    _aceptar_cookies(driver)
    time.sleep(2)

    # Scroll para que carguen los anuncios (carga perezosa)
    for scroll in range(1, 12):
        driver.execute_script(f"window.scrollTo(0, {scroll * 800});")
        time.sleep(0.5)

    try:
        anuncios = WebDriverWait(driver, 15).until(
            EC.presence_of_all_elements_located((By.TAG_NAME, "article"))
        )
    except TimeoutException:
        return []

    pisos = []
    for anuncio in anuncios:
        try:
            texto = anuncio.text
            precio = elegir_precio(texto)
            if not precio:
                continue
            pisos.append({
                "Precio": precio,
                "Metros cuadrados": sacar_metros(texto),
                "Enlace": sacar_enlace(anuncio),
            })
        except Exception:
            pass
    return pisos


if __name__ == "__main__":
    ejecutar_todas(extraer_ciudad, "Fotocasa")
