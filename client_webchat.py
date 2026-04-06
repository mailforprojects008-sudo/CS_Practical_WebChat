import socket
import threading
import customtkinter as ctk
 
HOST = '10.198.215.239'   # use this for local testing '172.22.254.239'
PORT = 1310

client_id = '1234'

client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
conn = False
while not conn:
    try:
        client.connect((HOST, PORT))
        conn = True
        break
    except:
        pass



# Send message
def msgto_server(user_id, message, send_id):
    msg_out = user_id + '<!-WEBCHAT-!>' + message.strip() + '<!-WEBCHAT-!>' + send_id
    try:
        client.send(msg_out.encode('utf-8'))
        print("msg sent")
    except Exception as e:
        print("Send error:", e)


# 🔹 Receive messages
def msg_recv():
    while True:
        try:
            msg_data = client.recv(4096).decode('utf-8')
            msg = msg_data.split('<!-WEBCHAT-!>')
            open_chat_window()
            if not msg:
                print("Disconnected from server")
                break
            print("\nReceived:", msg)
            open_chat_window()
        except Exception as e:
            print("Receive error:", e)
            break


# 🔹 Register client ID with server
def register():
    try:
        linkout = '<!-WEBCHATID-!>' + client_id
        client.send(linkout.encode('utf-8'))
    except Exception as e:
        print("Register error:", e)


#Start receive thread AFTER connection
recv_thread = threading.Thread(target=msg_recv, daemon=True)
recv_thread.start()

#Register client
register()


#-----UI PART--------
sendto_id = None

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")

app = ctk.CTk()
app.geometry("900x550")
app.title("WhatsApp UI Clone")

# ---------------- SIDEBAR ---------------- #
sidebar = ctk.CTkFrame(app, width=450, corner_radius=0)
sidebar.pack(side="left", fill="y")

title = ctk.CTkLabel(sidebar, text="Chats", font=("Arial", 20, "bold"))
title.pack(pady=10)

# Sample contacts
contacts = {"Alice":'789', "Bob":'456', "Charlie":'987'}
def set_send_id(name):
    global sendto_id
    sendto_id = name
    #print(name)
    print(sendto_id)

def open_chat_window(username, user_id):
    chat_win = ctk.CTkToplevel(app)
    chat_win.geometry("500x500")
    chat_win.title(f"Chat with {username}")

    # Scrollable chat
    chat_frame = ctk.CTkScrollableFrame(chat_win)
    chat_frame.pack(fill="both", expand=True, padx=10, pady=10)

    # Input area
    input_frame = ctk.CTkFrame(chat_win)
    input_frame.pack(fill="x", padx=10, pady=10)

    entry = ctk.CTkEntry(input_frame, placeholder_text="Type a message...")
    entry.pack(side="left", fill="x", expand=True, padx=(0, 10))

    # Add message function (LOCAL to window)
    def add_message(msg, sender="me"):
        bubble_color = "#DCF8C6" if sender == "me" else "#2A2F32"
        anchor = "e" if sender == "me" else "w"

        frame = ctk.CTkFrame(chat_frame, fg_color="transparent")
        frame.pack(fill="x", pady=5)

        bubble = ctk.CTkLabel(
            frame,
            text=msg,
            fg_color=bubble_color,
            corner_radius=10,
            text_color="black" if sender == "me" else "white",
            padx=10,
            pady=5
        )
        bubble.pack(anchor=anchor)

    # Send function for THIS USER ONLY
    def send_message():
        msg = entry.get()
        if msg.strip():
            msgto_server(client_id, msg, send_id=user_id)  # ✅ correct user
            add_message(msg, "me")
            entry.delete(0, "end")

    send_btn = ctk.CTkButton(input_frame, text="Send", command=send_message)
    send_btn.pack(side="right")

contact = []
for name, uid in contacts.items():
    btn = ctk.CTkButton(
        sidebar,
        text=name,
        command=lambda n=name, u=uid: open_chat_window(n, u)
    )
    btn.pack(fill="x", padx=10, pady=5)

# ---------------- CHAT AREA ---------------- #
# ---------------- SIMPLE ANIMATION ---------------- #
def fade_in(widget, alpha=0):
    alpha += 0.1
    if alpha <= 1:
        widget.configure(text_color=(
            int(255 * alpha),
            int(255 * alpha),
            int(255 * alpha)
        ))
        app.after(30, lambda: fade_in(widget, alpha))


# ---------------- RUN ---------------- #
app.mainloop()