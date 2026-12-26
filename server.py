import socket
import threading

HOST = "127.0.0.1"
PORT = 5555

clients = {}  # {client_socket: username}
lock = threading.Lock()


def broadcast(message, sender_socket=None):
    """Send a message to all connected clients except the sender."""
    data = message.encode("utf-8")
    with lock:
        for sock in list(clients.keys()):
            if sock is not sender_socket:
                try:
                    sock.sendall(data)
                except OSError:
                    remove_client(sock)


def remove_client(client_socket):
    """Cleanly remove a disconnected client."""
    with lock:
        username = clients.pop(client_socket, None)
    try:
        client_socket.close()
    except OSError:
        pass
    if username:
        print(f"[-] {username} disconnected.")
        broadcast(f"[SERVER] {username} left the chat.\n")


def handle_client(client_socket, addr):
    """Handle messages from a single connected client."""
    try:
        client_socket.sendall("Enter your username: ".encode("utf-8"))
        username = client_socket.recv(1024).decode("utf-8").strip()
        if not username:
            username = f"User-{addr[1]}"

        with lock:
            clients[client_socket] = username

        print(f"[+] {username} joined from {addr}")
        client_socket.sendall(
            f"[SERVER] Welcome, {username}! Type '/quit' to exit.\n".encode("utf-8")
        )
        broadcast(f"[SERVER] {username} joined the chat.\n", sender_socket=client_socket)

        while True:
            raw = client_socket.recv(1024)
            if not raw:
                break
            msg = raw.decode("utf-8").strip()
            if msg.lower() == "/quit":
                break
            if msg:
                print(f"{username}: {msg}")
                broadcast(f"{username}: {msg}\n", sender_socket=client_socket)
    except OSError:
        pass
    finally:
        remove_client(client_socket)


def main():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server.bind((HOST, PORT))
    server.listen()
    print(f"[LISTENING] Chat server running on {HOST}:{PORT}")

    try:
        while True:
            client_socket, addr = server.accept()
            thread = threading.Thread(
                target=handle_client, args=(client_socket, addr), daemon=True
            )
            thread.start()
    except KeyboardInterrupt:
        print("\n[SHUTDOWN] Stopping server...")
    finally:
        server.close()


if __name__ == "__main__":
    main()