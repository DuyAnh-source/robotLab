import serial
import time
import pandas as pd
import os

# ===== Cấu hình =====
PORT = 'COM6'
BAUDRATE = 115200
SEND_INTERVAL = 0.1      # chu kỳ gửi (giây)

# ===== Đọc Excel =====
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_FILE = os.path.join(BASE_DIR, "QD3.xlsx")
df = pd.read_excel(EXCEL_FILE)

# ===== Mở Serial =====
ser = serial.Serial(PORT, BAUDRATE, timeout=0.1)
time.sleep(2)

print("Serial connected. Start sending data from Excel...")
while(1):
    try:
        for index, row in df.iterrows():
            var1 = int(row['Var1']*1019)
            var2 = int(-row['Var2']*1019)
            var3 = int(row['Var3']*1019)
            var4 = int(-row['Var4']*1019)

            tx_data = f"{var1} {var2} {var3} {var4}\n"
            ser.write(tx_data.encode('utf-8'))

            print(f"Row {index} TX:", tx_data.strip())

            # ===== Nhận dữ liệu trả về =====
            while ser.in_waiting > 0:
                rx_data = ser.readline().decode('utf-8', errors='ignore').strip()
                if rx_data:
                    print("RX:", rx_data)

            time.sleep(SEND_INTERVAL)

        for index, row in df.iloc[::-1].iterrows():
            var1 = int(row['Var1'] * 1019)
            var2 = int(row['Var2'] * 1019)
            var3 = int(row['Var3'] * 1019)
            var4 = int(row['Var4'] * 1019)

            tx_data = f"{var1} {var2} {var3} {var4}\n"
            ser.write(tx_data.encode('utf-8'))

            print(f"Row {index} TX:", tx_data.strip())

            # ===== Nhận dữ liệu trả về =====
            while ser.in_waiting > 0:
                rx_data = ser.readline().decode('utf-8', errors='ignore').strip()
                if rx_data:
                    print("RX:", rx_data)

            time.sleep(SEND_INTERVAL)

        ser.close()
    except KeyboardInterrupt:
        print("Stop program")

