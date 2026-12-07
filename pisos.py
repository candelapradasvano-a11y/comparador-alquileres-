from urllib.parse import urljoin

from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from comun import ejecutar_todas, sacar_enlace, sacar_metros

# Capital -> nombre en la URL de Pisos.com, SOLO del municipio (no de la provincia).
# Cuando la ciudad se llama igual que su provincia, Pisos.com distingue la ciudad
# con "_capital" o "_capital_zona_urbana"; sin eso buscaría en toda la provincia.
SLUGS = {
    "Sevilla": "sevilla_capital",
    "Zaragoza": "zaragoza_capital",
    "Oviedo": "oviedo",
    "Palma de Mallorca": "palma_de_mallorca",
    "Las Palmas de Gran Canaria": "las_palmas_de_gran_canaria",
    "Santa Cruz de Tenerife": "santa_cruz_de_tenerife_capital",
    "Santander": "santander",
    "Toledo": "toledo_capital_zona_urbana",
    "Valladolid": "valladolid_capital",
    "Barcelona": "barcelona_capital",
    "Valencia": "valencia_capital_zona_urbana",
    "Mérida": "merida",
    "Santiago de Compostela": "santiago_de_compostela",
    "Madrid": "madrid_capital_zona_urbana",
    "Murcia": "murcia_capital",
    "Pamplona": "pamplona_iruna",
    "Vitoria-Gasteiz": "vitoria_gasteiz_zona_urbana",
    "Logroño": "logrono",
    "Ceuta": "ceuta",
    "Melilla": "melilla",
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


def extraer_ciudad(driver, ciudad):
    """Devuelve [{'Precio': ..., 'Metros cuadrados': ...}, ...] (primera página)"""
    slug = SLUGS.get(ciudad)
    if not slug:
        return []

    driver.get(f"https://www.pisos.com/alquiler/pisos-{slug}/")
    _aceptar_cookies(driver)

    try:
        anuncios = WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "ad-preview"))
        )
    except TimeoutException:
        return []

    pisos = []
    for anuncio in anuncios:
        try:
            # Los alquileres vacacionales muestran precio por día/semana: los saltamos
            if "vacacional" in anuncio.text.lower():
                continue
            precio = anuncio.find_element(By.CLASS_NAME, "ad-preview__price").text.strip()
            if not precio:
                continue
            # Pisos.com suele guardar la ruta del anuncio en data-lnk-href (relativa)
            ruta = anuncio.get_attribute("data-lnk-href")
            enlace = urljoin("https://www.pisos.com", ruta) if ruta else sacar_enlace(anuncio)
            pisos.append({
                "Precio": precio,
                "Metros cuadrados": sacar_metros(anuncio.text),
                "Enlace": enlace,
            })
        except Exception:
            pass
    return pisos


if __name__ == "__main__":
    ejecutar_todas(extraer_ciudad, "Pisos.com")
