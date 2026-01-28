import serial
import time
import pandas as pd
import os
# ===== Cấu hình Serial =====
PORT = 'COM12'           # Windows: COMx | Linux: /dev/ttyUSB0
BAUDRATE = 115200
SEND_INTERVAL = 0.1     # 0.1s = 10Hz

# ===== Đọc file Excel =====
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
EXCEL_FILE = os.path.join(BASE_DIR, "trajectory.xlsx")
df = pd.read_excel(EXCEL_FILE)

# Kiểm tra cột
if not {'setpoint1', 'setpoint2'}.issubset(df.columns):
    print("File Excel phải có cột: setpoint1, setpoint2")
    exit()

# ===== Mở cổng Serial =====
try:
    ser = serial.Serial(PORT, BAUDRATE, timeout=1)
    time.sleep(2)  # đợi Arduino/MCU reset
except Exception as e:
    print("Không mở được cổng serial:", e)
    exit()

print("Bắt đầu gửi setpoint...")

# ===== Gửi dữ liệu =====
try:
    for _, row in df.iterrows():

        sp1 = int(row['setpoint1']* 28000 / 3.1416)
        sp2 = int(row['setpoint2']* 28000 / 3.1416)

        msg = f"{sp1} {sp2}\n"
        ser.write(msg.encode('utf-8'))

        print("Đã gửi:", msg.strip())
        time.sleep(SEND_INTERVAL)

except KeyboardInterrupt:
    print("Dừng chương trình")

finally:
    ser.close()
    print("Đã đóng cổng serial")
