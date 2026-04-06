import socket
import threading

print('SERVER STARTED')

HOST = socket.gethostbyname(socket.gethostname())
print(HOST)
PORT = 1310
msg_size = 16384
server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.bind((HOST, PORT))
server.listen(5)

clients = {}


def sevto_msg(msg, send_id):
    if send_id in clients:
        try:
            clients[send_id].send(msg.encode('utf-8'))
            print('msg sent to', send_id)
        except:
            print("CLIENT DISCONNECTED")
    else:
        print("not connected")


def handle_client(client, addr):
    print("Connected:", addr)

    while True:
        try:
            data = client.recv(msg_size).decode('utf-8')
            if not data:
                break

            print("RAW:", data)

            if data.startswith('<!-WEBCHATID-!>'):
                client_id = data.removeprefix('<!-WEBCHATID-!>')
                clients[client_id] = client
                print("Registered:", client_id)

            else:
                data_list = data.split('<!-WEBCHAT-!>')

                if len(data_list) < 3:
                    print("Invalid format")
                    continue

                user_id = data_list[0]
                message = data_list[1]
                send_id = data_list[2]

                clients[user_id] = client

                print(f"{user_id} -> {send_id}: {message}")

                sevto_msg(data, send_id)

        except Exception as e:
            print("Error:", e)
            break

    client.close()
    print("Disconnected:", addr)


while True:
    client, addr = server.accept()
    thread = threading.Thread(target=handle_client, args=(client, addr))
    thread.start()