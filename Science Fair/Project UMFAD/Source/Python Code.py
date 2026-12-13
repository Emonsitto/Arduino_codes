import time
import serial
import joblib
import numpy as np

PORT = "COM5"           
BAUD_RATE = 115200      
WINDOW_SECONDS = 0.5    

# 1. Load the saved AI model
model = joblib.load("motor_ai_model.joblib")
print("AI Model loaded! Connecting to Arduino...")

#    [0] Time_s, [1] Voltage_mV, [2] Current_mA, [3] Electrical_power_mW, [4] State
def parse_ina219_current(line):
    parts = line.split(",")
    if len(parts) < 3:
        return None
    try:
        return float(parts[2])  # Index 2 is Current_mA
    except ValueError:
        return None

try:
    with serial.Serial(PORT, BAUD_RATE, timeout=0.5) as ser:
        time.sleep(2)
        ser.reset_input_buffer()
        print(f"Connected to {PORT} at {BAUD_RATE} baud! Monitoring every {WINDOW_SECONDS}s...\n")

        while True:
            window_readings = []
            start_time = time.time()

            while (time.time() - start_time) < WINDOW_SECONDS:
                if ser.in_waiting > 0:
                    raw_line = ser.readline().decode("utf-8", errors="ignore").strip()
                    current_ma = parse_ina219_current(raw_line)
                    
                    if current_ma is not None and 100 <= current_ma <= 900:
                        window_readings.append(current_ma)

            if len(window_readings) >= 5:
                arr = np.array(window_readings)
                features = np.array([[
                    np.mean(arr),
                    np.median(arr),
                    np.std(arr),
                    np.percentile(arr, 25),
                    np.percentile(arr, 75),
                    np.max(arr),
                    np.min(arr)
                ]])

                prediction = model.predict(features)[0]
                confidence = np.max(model.predict_proba(features)[0]) * 100

                print(f"[{time.strftime('%S')}] AI PREDICTION: {prediction.upper()} ({confidence:.0f}% confidence) | Extra Information - Samples: {len(arr):3d} | Current Mean: {np.mean(arr):5.1f} mA")
            else:
                print(f"[{time.strftime('%S')}] Waiting for motor current (100–700 mA)... ({len(window_readings)} valid samples)")

except serial.SerialException as e:
    print(f"\nSerial Port Error: {e}")
    print("Error, can't connect. . .")
except KeyboardInterrupt:
    print("\nLive monitoring stopped.")

# PS: I actually used multiple cells of Jupyter notebook for the python code, but this is the one that uses the AI model (which you can download), the others just made graphs, trained the model, and whatnot.
