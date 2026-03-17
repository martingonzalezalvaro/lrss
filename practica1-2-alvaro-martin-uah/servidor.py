import socket
import select
import os

HOST = '0.0.0.0'
PUERTO = 8080
TIMEOUT = 10

def main():
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((HOST, PUERTO))
    server_socket.listen(5)

    print(f"Servidor iniciado. Escuchando en el puerto {PUERTO}...")
    entradas = [server_socket]

    while True:
        try:
            lecturas, _, _ = select.select(entradas, [], [], TIMEOUT)

            if not lecturas:
                print("Servidor web inactivo")
                continue

            for s in lecturas:
                if s is server_socket:
                    cliente_socket, direccion = server_socket.accept()
                    entradas.append(cliente_socket)
                else:
                    peticion = s.recv(4096).decode('utf-8', errors='ignore')
                    
                    if peticion:
                        lineas = peticion.split('\r\n')
                        primera_linea = lineas[0].split()
                        
                        if len(primera_linea) >= 2 and primera_linea[0] == "GET":
                            ruta = primera_linea[1]
                            
                            # VERSION ULTRAPRIMTIVA: Solo servimos index.html
                            if ruta == "/" or ruta == "/index.html":
                                if os.path.exists("index.html"):
                                    with open("index.html", "rb") as f:
                                        contenido = f.read()
                                    cabecera = "HTTP/1.1 200 OK\r\nContent-Type: text/html\r\nConnection: close\r\n\r\n"
                                    s.sendall(cabecera.encode() + contenido)
                                    print("Enviado: index.html")
                                else:
                                    cabecera = "HTTP/1.1 404 Not Found\r\nConnection: close\r\n\r\n"
                                    s.sendall(cabecera.encode() + b"<h1>Error 404: No hay index.html</h1>")
                            else:
                                # Si pide una imagen o cualquier otra cosa, lo ignoramos
                                cabecera = "HTTP/1.1 404 Not Found\r\nConnection: close\r\n\r\n"
                                s.sendall(cabecera.encode())
                    
                    # Cerramos siempre (no persistente)
                    entradas.remove(s)
                    s.close()

        except KeyboardInterrupt:
            print("\nApagando el servidor...")
            break
        except Exception as e:
            print(f"Error: {e}")
            if s in entradas:
                entradas.remove(s)
            s.close()

    server_socket.close()

if __name__ == "__main__":
    main()