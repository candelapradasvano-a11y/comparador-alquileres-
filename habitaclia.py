import time

from selenium.common.exceptions import (
    ElementClickInterceptedException,
    TimeoutException,
)
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from comun import ejecutar_todas, sacar_enlace, sacar_metros

_cookies_aceptadas = False


def _click_elemento(driver, elemento):
    """Centra el elemento en pantalla y hace clic; si algo lo tapa, clic con JavaScript."""
    driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center', inline: 'center'});", elemento
    )
    time.sleep(0.5)
    try:
        elemento.click()
    except ElementClickInterceptedException:
        driver.execute_script("arguments[0].click();", elemento)


def _click(driver, xpath, espera=10):
    """Espera a un elemento VISIBLE que cumpla el xpath y hace clic de forma robusta."""
    try:
        elemento = WebDriverWait(driver, espera).until(
            lambda d: next(
                (e for e in d.find_elements(By.XPATH, xpath) if e.is_displayed()),
                False,
            )
        )
    except TimeoutException:
        raise TimeoutException(f"No apareció el elemento: {xpath}")
    _click_elemento(driver, elemento)


def _aceptar_cookies(driver):
    global _cookies_aceptadas
    if _cookies_aceptadas:
        return
    try:
        WebDriverWait(driver, 8).until(
            EC.element_to_be_clickable((By.ID, "didomi-notice-agree-button"))
        ).click()
        time.sleep(1)
    except TimeoutException:
        pass
    _cookies_aceptadas = True


def extraer_ciudad(driver, ciudad):
    """Busca la ciudad en el buscador de Habitaclia y devuelve su primera página."""
    driver.get("https://www.habitaclia.com/")
    _aceptar_cookies(driver)

    _click(driver, "//button[@role='radio' and contains(., 'Alquilar')]")

    ubicacion = WebDriverWait(driver, 10).until(
        EC.presence_of_element_located(
            (By.XPATH, "//input[@aria-label='Buscar una ubicación']")
        )
    )
    ubicacion.send_keys(ciudad)

    # Primera sugerencia de tipo "Municipio"
    try:
        etiqueta = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((
                By.XPATH,
                "//span[@data-panot-component='tag' and normalize-space()='Municipio']",
            ))
        )
    except TimeoutException:
        print(f"   [Habitaclia] No hay sugerencia de municipio para {ciudad}")
        return []
    _click_elemento(driver, etiqueta.find_element(By.XPATH, "../.."))
    time.sleep(2)

    # Los filtros son opcionales: si algún clic falla, seguimos con la lista sin
    # filtrar y nos quedamos solo con los anuncios que sean pisos/apartamentos.
    filtrado = True
    pasos = [
        ("Filtros", "//button[@aria-label='Filtros']"),
        ("Pisos y apartamentos", "//button[@aria-label='Pisos y apartamentos']"),
        ("Ver anuncios", "//button[contains(., 'anuncios')]"),
    ]
    for nombre_paso, xpath in pasos:
        try:
            _click(driver, xpath)
        except Exception as e:
            print(f"   [Habitaclia] Falló el paso '{nombre_paso}' "
                  f"({type(e).__name__}); sigo sin filtrar por tipo")
            filtrado = False
            ActionChains(driver).send_keys(Keys.ESCAPE).perform()  # cierra el panel
            time.sleep(1)
            break

    try:
        anuncios = WebDriverWait(driver, 15).until(
            EC.presence_of_all_elements_located((By.TAG_NAME, "article"))
        )
    except TimeoutException:
        return []

    pisos = []
    for anuncio in anuncios:
        try:
            if not filtrado:
                texto = anuncio.text.lower()
                if "piso" not in texto and "apartamento" not in texto:
                    continue
            precio = anuncio.find_element(By.CSS_SELECTOR, "span.text-display-4").text
            pisos.append({
                "Precio": precio,
                "Metros cuadrados": sacar_metros(anuncio.text),
                "Enlace": sacar_enlace(anuncio),
            })
        except Exception:
            pass
    return pisos


if __name__ == "__main__":
    ejecutar_todas(extraer_ciudad, "Habitaclia")
