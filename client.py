import socket
import threading

HOST = "127.0.0.1"
PORT = 5555


def receive_messages(sock):
    """Continuously listen for messages from the server."""
    while True:
        try:
            data = sock.recv(1024)
            if not data:
                print("\n[DISCONNECTED] Server closed the connection.")
                break
            print(data.decode("utf-8"), end="", flush=True)
        except OSError:
            break


def main():
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    try:
        sock.connect((HOST, PORT))
    except ConnectionRefusedError:
        print(f"Could not connect to {HOST}:{PORT}. Start server.py first.")
        return

    recv_thread = threading.Thread(target=receive_messages, args=(sock,), daemon=True)
    recv_thread.start()

    try:
        while True:
            msg = input()
            sock.sendall((msg + "\n").encode("utf-8"))
            if msg.strip().lower() == "/quit":
                break
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        sock.close()


if __name__ == "__main__":
    main()