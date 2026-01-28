import tkinter as tk
from tkinter import ttk, messagebox
import serial
import serial.tools.list_ports
import threading

class SerialApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Serial Monitor - Tkinter")
        self.root.geometry("600x400")

        self.ser = None
        self.running = False

        # ===== Serial config =====
        frame_config = ttk.LabelFrame(root, text="Serial Configuration")
        frame_config.pack(fill="x", padx=10, pady=5)

        ttk.Label(frame_config, text="Port:").grid(row=0, column=0, padx=5, pady=5)
        self.port_cb = ttk.Combobox(frame_config, width=15, state="readonly")
        self.port_cb.grid(row=0, column=1, padx=5)
        self.port_cb.bind("<Button-1>", self.on_port_click)

        ttk.Label(frame_config, text="Baudrate:").grid(row=0, column=2, padx=5)
        self.baud_cb = ttk.Combobox(
            frame_config,
            values=[9600, 19200, 38400, 57600, 115200],
            width=10
        )
        self.baud_cb.set(115200)
        self.baud_cb.grid(row=0, column=3, padx=5)

        self.btn_connect = ttk.Button(frame_config, text="Connect", command=self.connect)
        self.btn_connect.grid(row=0, column=4, padx=5)

        # ===== Send frame =====
        frame_send = ttk.LabelFrame(root, text="Send Data")
        frame_send.pack(fill="x", padx=10, pady=5)

        self.entry_send = ttk.Entry(frame_send)
        self.entry_send.pack(side="left", fill="x", expand=True, padx=5, pady=5)

        ttk.Button(frame_send, text="Send", command=self.send_data).pack(
            side="right", padx=5
        )

        # ===== Receive frame =====
        frame_recv = ttk.LabelFrame(root, text="Received Data")
        frame_recv.pack(fill="both", expand=True, padx=10, pady=5)

        self.text_recv = tk.Text(frame_recv, height=10)
        self.text_recv.pack(fill="both", expand=True, padx=5, pady=5)

        # ===== Variables input =====
        frame_vars = ttk.LabelFrame(self.root, text="Input Variables")
        frame_vars.pack(fill="x", padx=10, pady=5)
        labels = ["ω₁", "Δq₁", "ω₂", "Δq₂"]
        self.var_entries = []

        for i, name in enumerate(labels):
            ttk.Label(frame_vars, text=f"{name}:").grid(row=0, column=2*i, padx=5, pady=5)
            e = ttk.Entry(frame_vars, width=10)
            e.insert(0, "0")          # giá trị mặc định
            e.grid(row=0, column=2*i + 1, padx=5)
            self.var_entries.append(e)

        ttk.Button(
            frame_vars, text="Send Variables", command=self.send_variables
        ).grid(row=1, column=0, columnspan=8, pady=5)

    def on_port_click(self, event):
        # Không refresh khi đang connect
        if self.ser and self.ser.is_open:
            return

        ports = self.get_ports()
        current = self.port_cb.get()

        self.port_cb["values"] = ports

        # Giữ lại port đang chọn nếu còn tồn tại
        if current in ports:
            self.port_cb.set(current)
        elif ports:
            self.port_cb.set(ports[0])
        else:
            self.port_cb.set("")

    def get_ports(self):
        return sorted([p.device for p in serial.tools.list_ports.comports()])
    
    def connect(self):
        if self.ser and self.ser.is_open:
            self.running = False
            self.ser.close()
            self.btn_connect.config(text="Connect")
            return

        try:
            self.ser = serial.Serial(
                port=self.port_cb.get(),
                baudrate=int(self.baud_cb.get()),
                timeout=1
            )
            self.running = True
            self.btn_connect.config(text="Disconnect")

            threading.Thread(target=self.read_serial, daemon=True).start()

        except Exception as e:
            messagebox.showerror("Error", str(e))

    def send_data(self):
        if self.ser and self.ser.is_open:
            data = self.entry_send.get()
            self.ser.write((data + "\n").encode())
            self.entry_send.delete(0, tk.END)

    def read_serial(self):
        while self.running:
            try:
                if self.ser.in_waiting:
                    line = self.ser.readline().decode(errors="ignore")
                    self.text_recv.insert(tk.END, line)
                    self.text_recv.see(tk.END)
            except:
                break
    def send_variables(self):
        if not (self.ser and self.ser.is_open):
            return

        try:
            raw_values = []
            computed_values = []

            for i, e in enumerate(self.var_entries):
                v = e.get().strip()
                if v == "":
                    v = "0"
                raw_values.append(v)

                # ---- TÍNH TOÁN Ở ĐÂY ----
                val = float(v)
                if i in (0, 2):        # var1, var3
                    val = val * 1019
                elif i in (1, 3):      # var2, var4
                    val = val * 1019

                computed_values.append(int(round(val)))

            # Chuỗi gửi đi (giá trị sau tính toán)
            tx_data = " ".join(str(v) for v in computed_values)

            self.ser.write((tx_data + "\n").encode())

            # Hiển thị: vẫn là giá trị gốc
            self.text_recv.insert(
                tk.END,
                f"TX raw: {' '.join(raw_values)} | TX send: {tx_data}\n"
            )
            self.text_recv.see(tk.END)

        except ValueError:
            messagebox.showerror("Input error", "Giá trị nhập không hợp lệ")


if __name__ == "__main__":
    root = tk.Tk()
    app = SerialApp(root)
    root.mainloop()
