# comparador-alquileres-
Programa cliente-servidor (sockets TCP) que, dada una capital de España, busca pisos
en alquiler en 4 webs (Fotocasa, Habitaclia, Pisos.com y Enalquiler) y devuelve el de
menor precio por m², con el enlace al anuncio.

## Cómo funciona
1. `cliente.py` pide una capital al usuario y se la envía al servidor por un socket TCP.
2. `servidor.py` (puerto 12000) recibe el nombre y llama a `comparador.py`.
3. `comparador.py` lanza los 4 scrapers (`fotocasa.py`, `habitaclia.py`, `pisos.py`,
   `enalquiler.py`) con Selenium, convierte los textos en números, descarta los anuncios
   no válidos y calcula el €/m².
4. El servidor devuelve el mejor piso de cada web y el mejor de todas. El cliente lo
   muestra y abre el anuncio ganador en el navegador.

## Requisitos
- Python 3
- Google Chrome
- `pip install -r requirements.txt`

## Ejecución
En una terminal: `python servidor.py`
En otra terminal: `python cliente.py`

La búsqueda tarda un par de minutos. 
