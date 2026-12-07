# SERVIDOR TCP del comparador de alquileres
# Basado en el "Servidor TCP" de las transparencias de la UD5 (semana 3).
# Espera a que un cliente le mande el nombre de una capital, recorre las 4 webs
# y le devuelve el piso con mejor precio por m².

from socket import *

from comparador import buscar_capital, comparar, informe

SEPARADOR = "\n###ENLACE###\n"  # separa el texto del resultado y el enlace del ganador

serverPort = 12000
serverSocket = socket(AF_INET, SOCK_STREAM)    # socket TCP de recepción
serverSocket.setsockopt(SOL_SOCKET, SO_REUSEADDR, 1)  # poder reiniciar el servidor sin esperar
serverSocket.bind(("", serverPort))            # enlazar al puerto 12000
serverSocket.listen(1)                         # dispuesto a escuchar peticiones
print("El servidor está listo para recibir")

while True:
    # accept() espera a un cliente y crea un socket NUEVO solo para él
    connectionSocket, addr = serverSocket.accept()
    print(f"\nCliente conectado desde {addr}")

    texto = connectionSocket.recv(1024).decode()
    print(f"Ha pedido: {texto}")

    capital, error = buscar_capital(texto)
    if error:
        respuesta = "ERROR: " + error + SEPARADOR
    else:
        mejores_por_web, mejor = comparar(capital)
        enlace = mejor["Enlace"] if mejor else ""
        respuesta = informe(capital, mejores_por_web, mejor) + SEPARADOR + enlace

    connectionSocket.sendall(respuesta.encode())  # sendall: manda TODO aunque sea largo
    connectionSocket.close()  # cierra la conexión con este cliente (no la de recepción)
    print("Respuesta enviada")
