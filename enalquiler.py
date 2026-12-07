from selenium.common.exceptions import TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from comun import ejecutar_todas, sacar_enlace, sacar_metros

# Capital -> URL del listado de pisos en alquiler (primera página)
URLS = {
    "Oviedo": "https://www.enalquiler.com/alquiler-pisos-oviedo-5-2-0-33395.html",
    "Barcelona": "https://www.enalquiler.com/alquiler-pisos-barcelona-9-2-0-4596.html",
    "Santander": "https://www.enalquiler.com/alquiler-pisos-santander-13-2-0-45355.html",
    "Mérida": "https://www.enalquiler.com/alquiler-pisos-merida-7-2-0-29350.html",
    "Palma de Mallorca": "https://www.enalquiler.com/alquiler-pisos-palma-de-mallorca-8-2-0-33766.html",
    "Santiago de Compostela": "https://www.enalquiler.com/alquiler-pisos-santiago-de-compostela-18-2-0-45403.html",
    "Logroño": "https://www.enalquiler.com/alquiler-pisos-logrono-39-2-0-26976.html",
    "Murcia": "https://www.enalquiler.com/alquiler-pisos-murcia-33-2-0-31367.html",
    "Pamplona": "https://www.enalquiler.com/alquiler-pisos-pamplona-iruna-34-2-0-33885.html",
    "Santa Cruz de Tenerife": "https://www.enalquiler.com/alquiler-pisos-santa-cruz-de-tenerife-41-2-0-44945.html",
    "Las Palmas de Gran Canaria": "https://www.enalquiler.com/alquiler-pisos-las-palmas-de-gran-canaria-37-2-0-33788.html",
    "Sevilla": "https://www.enalquiler.com/alquiler-pisos-sevilla-43-2-0-46424.html",
    "Toledo": "https://www.enalquiler.com/alquiler-pisos-toledo-47-2-0-48599.html",
    "Valencia": "https://www.enalquiler.com/alquiler-pisos-valencia-48-2-0-50692.html",
    "Valladolid": "https://www.enalquiler.com/alquiler-pisos-valladolid-49-2-0-50803.html",
    "Vitoria-Gasteiz": "https://www.enalquiler.com/alquiler-pisos-vitoria-gasteiz-1-2-0-54751.html",
    "Zaragoza": "https://www.enalquiler.com/alquiler-pisos-zaragoza-52-2-0-55267.html",
    "Madrid": "https://www.enalquiler.com/alquiler-pisos-madrid-30-2-0-27745.html",  # Madrid capital (la otra URL era la provincia)
    "Ceuta": "https://enalquiler.com/alquiler-pisos-ceuta-15-2-0.html",
    "Melilla": "https://enalquiler.com/alquiler-pisos-melilla-32-2-0.html",
}

# Sube desde el precio hasta la tarjeta completa del anuncio
JS_TARJETA = """
let card = arguments[0].closest('.propertyCard');
if (card) return card;
card = arguments[0];
while (card.parentElement && card.parentElement.tagName !== 'BODY'
       && card.parentElement.querySelectorAll('.propertyCard__price').length === 1) {
    card = card.parentElement;}
return card;
"""

# Si hay pocos pisos, Enalquiler añade al final "Otras viviendas que te pueden
# interesar" de pueblos cercanos. Esto dice si un anuncio va DESPUÉS de ese título.
JS_ES_ALTERNATIVA = """
const titulo = document.querySelector('.property-list-alternative-title');
return titulo !== null &&
       (titulo.compareDocumentPosition(arguments[0]) & Node.DOCUMENT_POSITION_FOLLOWING) !== 0;
"""

_cookies_aceptadas = False


def _aceptar_cookies(driver):
    global _cookies_aceptadas
    if _cookies_aceptadas:
        return
    try:
        WebDriverWait(driver, 6).until(
            EC.element_to_be_clickable(
                (By.ID, "CybotCookiebotDialogBodyLevelButtonLevelOptinAllowAll")
            )
        ).click()
    except TimeoutException:
        pass
    _cookies_aceptadas = True


def extraer_ciudad(driver, ciudad):
    """Devuelve [{'Precio': ..., 'Metros cuadrados': ...}, ...] (primera página)"""
    url = URLS.get(ciudad)
    if not url:
        return []

    driver.get(url)
    _aceptar_cookies(driver)  # se acepta justo después de la primera carga

    try:
        precios_el = WebDriverWait(driver, 15).until(
            EC.presence_of_all_elements_located((By.CLASS_NAME, "propertyCard__price"))
        )
    except TimeoutException:
        return []

    pisos = []
    for el in precios_el:
        try:
            precio = el.text.strip()
            if not precio:
                continue
            if driver.execute_script(JS_ES_ALTERNATIVA, el):
                continue  # anuncio de otro municipio: no lo queremos
            tarjeta = driver.execute_script(JS_TARJETA, el)
            pisos.append({
                "Precio": precio,
                "Metros cuadrados": sacar_metros(tarjeta.text),
                "Enlace": sacar_enlace(tarjeta),
            })
        except Exception:
            pass
    return pisos


if __name__ == "__main__":
    ejecutar_todas(extraer_ciudad, "Enalquiler")
