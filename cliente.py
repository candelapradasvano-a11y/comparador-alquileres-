# CLIENTE TCP del comparador de alquileres
# Basado en el "Cliente TCP" de las transparencias de la UD5 (semana 3).
# El usuario escribe una capital, se la manda al servidor y muestra la respuesta.

import webbrowser
from socket import *

SEPARADOR = "\n###ENLACE###\n"  # el mismo que en servidor.py

serverName = "localhost"  # si el servidor está en otro ordenador, pon aquí su IP
serverPort = 12000

clientSocket = socket(AF_INET, SOCK_STREAM)      # socket TCP
clientSocket.connect((serverName, serverPort))   # establecer conexión (acuerdo de 3 pasos)

ciudad = input("Introduce una capital: ")
clientSocket.send(ciudad.encode())
print("Buscando en las webs, puede tardar un par de minutos...")

# La respuesta puede ocupar más de 1024 bytes: leemos trozos hasta que el
# servidor cierre la conexión (recv devuelve vacío)
respuesta = b""
while True:
    trozo = clientSocket.recv(1024)
    if not trozo:
        break
    respuesta += trozo
clientSocket.close()

texto, enlace = respuesta.decode().split(SEPARADOR)
print("\n" + texto)

if enlace:
    print("\nAbriendo el anuncio en tu navegador...")
    webbrowser.open(enlace)
