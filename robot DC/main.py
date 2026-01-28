import tkinter as tk
from tkinter import ttk, messagebox
import serial
import serial.tools.list_ports
import threading
import time

# ================= SERIAL =================
ser = None
running = False

# ================= FUNCTIONS =================
def list_com_ports():
    ports = serial.tools.list_ports.comports()
    return [p.device for p in ports]

def connect_serial():
    global ser, running
    try:
        port = com_var.get()
        baud = int(baud_var.get())
        ser = serial.Serial(port, baud, timeout=0.1)
        running = True
        threading.Thread(target=read_serial, daemon=True).start()
        status_label.config(text="Connected", foreground="green")
    except Exception as e:
        messagebox.showerror("Serial Error", str(e))

def disconnect_serial():
    global running
    running = False
    if ser and ser.is_open:
        ser.close()
    status_label.config(text="Disconnected", foreground="red")

def read_serial():
    global ser
    buffer = ""
    while running:
        try:
            if ser.in_waiting:
                buffer += ser.read(ser.in_waiting).decode(errors="ignore")
                if "\n" in buffer:
                    line, buffer = buffer.split("\n", 1)
                    process_serial_data(line.strip())
        except:
            pass
        time.sleep(0.01)

def process_serial_data(line):
    """
    Nhận dạng: e1 e2 c1 c2
    """
    try:
        # ----- hiển thị raw data -----
        monitor_text.configure(state="normal")
        monitor_text.insert("end", line + "\n")
        monitor_text.see("end")

        # giới hạn 200 dòng
        if int(monitor_text.index('end-1c').split('.')[0]) > 50:
            monitor_text.delete("1.0", "2.0")

        monitor_text.configure(state="disabled")

        # ----- xử lý dữ liệu -----
        data = list(map(float, line.split()))
        if len(data) == 4:
            e1_var.set(round(data[0]*3.1416/28000, 3))
            e2_var.set(round(data[1]*3.1416/28000, 3))
            c1_var.set(round(data[2]*12/255, 3))
            c2_var.set(round(data[3]*12/255, 3))
    except:
        pass

def send_data():
    if not ser or not ser.is_open:
        return
    try:
        v1 = float(send1_entry.get())
        v2 = float(send2_entry.get())

        # ===== xử lý trước khi gửi (ví dụ) =====
        v1 = int(v1 * 28000 / 3.1416)
        v2 = int(v2 * 28000 / 3.1416)

        msg = f"{v1} {v2}\n"
        ser.write(msg.encode())
    except:
        messagebox.showerror("Error", "Invalid input")

# ================= GUI =================
root = tk.Tk()
root.title("Serial Tkinter Control")
root.geometry("600x400")

# ----------- Serial Config -----------
frame_serial = ttk.LabelFrame(root, text="Serial Config")
frame_serial.pack(fill="x", padx=10, pady=5)

com_var = tk.StringVar()
baud_var = tk.StringVar(value="115200")

ttk.Label(frame_serial, text="COM").grid(row=0, column=0, padx=5, pady=5)
com_combo = ttk.Combobox(frame_serial, textvariable=com_var, values=list_com_ports(), width=10)
com_combo.grid(row=0, column=1)

ttk.Label(frame_serial, text="Baudrate").grid(row=0, column=2, padx=5)
baud_entry = ttk.Entry(frame_serial, textvariable=baud_var, width=10)
baud_entry.grid(row=0, column=3)

ttk.Button(frame_serial, text="Connect", command=connect_serial).grid(row=0, column=4, padx=5)
ttk.Button(frame_serial, text="Disconnect", command=disconnect_serial).grid(row=0, column=5)

status_label = ttk.Label(frame_serial, text="Disconnected", foreground="red")
status_label.grid(row=0, column=6, padx=5)

# ----------- Receive Data -----------
frame_rx = ttk.LabelFrame(root, text="Received Data")
frame_rx.pack(fill="x", padx=10, pady=5)

style = ttk.Style()
style.configure("Value.TLabel", font=("Segoe UI", 20, "bold"))
style.configure("Name.TLabel", font=("Segoe UI", 24, "bold"))
style.configure("Unit.TLabel", font=("Segoe UI", 20))

e1_var = tk.DoubleVar()
e2_var = tk.DoubleVar()
c1_var = tk.DoubleVar()
c2_var = tk.DoubleVar()

def create_value_box(parent, name, var, unit, col):
    box = ttk.Frame(parent, padding=10, relief="ridge")
    box.grid(row=0, column=col, padx=5, pady=5, sticky="nsew")

    ttk.Label(box, text=name, style="Name.TLabel").pack()

    value_frame = ttk.Frame(box)
    value_frame.pack()

    ttk.Label(value_frame, textvariable=var, style="Value.TLabel").pack(side="left")
    ttk.Label(value_frame, text=f" {unit}", style="Unit.TLabel").pack(side="left")

create_value_box(frame_rx, "q₁", e1_var, "rad", 0)
create_value_box(frame_rx, "q₂", e2_var, "rad", 1)
create_value_box(frame_rx, "U₁", c1_var, "V",   2)
create_value_box(frame_rx, "U₂", c2_var, "V",   3)

for i in range(4):
    frame_rx.columnconfigure(i, weight=1)
    
# ----------- Send Data -----------
frame_tx = ttk.LabelFrame(root, text="Send Data")
frame_tx.pack(fill="x", padx=10, pady=5)

ttk.Label(frame_tx, text="Setpoint 1").grid(row=0, column=0, padx=5)
send1_entry = ttk.Entry(frame_tx, width=10)
send1_entry.grid(row=0, column=1)

ttk.Label(frame_tx, text="Setpoint 2").grid(row=0, column=2, padx=5)
send2_entry = ttk.Entry(frame_tx, width=10)
send2_entry.grid(row=0, column=3)

ttk.Button(frame_tx, text="Send", command=send_data).grid(row=0, column=4, padx=10)

frame_monitor = ttk.LabelFrame(root, text="Serial Monitor")
frame_monitor.pack(fill="both", expand=True, padx=10, pady=5)

monitor_text = tk.Text(frame_monitor, height=8, wrap="none")
monitor_text.pack(side="left", fill="both", expand=True)

scrollbar = ttk.Scrollbar(frame_monitor, orient="vertical", command=monitor_text.yview)
scrollbar.pack(side="right", fill="y")

monitor_text.configure(yscrollcommand=scrollbar.set)
monitor_text.configure(state="disabled")

root.mainloop()
