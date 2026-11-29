import serial
import time
import pandas as pd
import matplotlib.pyplot as plt

# Serial communication settings
PORT = "/dev/cu.usbserial-0001"     # Hardcoded port for my testing
#PORT = input("Enter serial port: ")
BAUD_RATE = 9600
DURATION = 60

# Open serial connection
ser = serial.Serial(port = PORT, baudrate = BAUD_RATE, bytesize = 8, timeout = 2, stopbits = serial.STOPBITS_ONE)
print("Serial connection established")

# Lists for storing recorded data
timestamps = []
intensity_readings = []
adc_readings = []

# Recording timer
start_time = None
print("Waiting for UART transmission...")

# Read incoming UART data
while True:
    
    # Stop recording after 60 seconds
    if start_time is not None:
        if time.perf_counter() - start_time >= DURATION:
            break
    
    line = ser.readline()
    
    if line:
        # Decode and clean incoming data
        line = line.decode("ascii")
        line = line.strip()
        
        # Seperate intensity and ADC
        values = line.split(",")
        
        # Validate incoming data
        if len(values) == 2:
            if values[0].isdigit() and values[1].isdigit():
                # Convert Strings to integers
                intensity = int(values[0])
                adc = int(values[1])
                
                # Validate measurement ranges
                if 0 <= intensity <= 100 and 0 <= adc <= 1023:
                    # Start timer when first valid reading arrives
                    if start_time is None:
                        start_time = time.perf_counter()
                        print("Recording started")
                        
                    # Calculate elapsed time
                    elapsed_time = time.perf_counter() - start_time
                    
                    if elapsed_time >= DURATION:
                        break
                    
                    # Store valid measurements
                    timestamps.append(elapsed_time)
                    intensity_readings.append(intensity)
                    adc_readings.append(adc)
                    
                    print(elapsed_time, intensity, adc)

# Close serial connection
ser.close()
print("Recording complete")

# Organize recorded data into a DataFrame
df = pd.DataFrame({
    "Time (s)": timestamps,
    "Intensity (%)": intensity_readings,
    "ADC Reading": adc_readings
})

# Export recorded data to CSV
df.to_csv("ENSF460-Group7.csv", index=True, index_label="Index")
print("CSV file saved")

# Plot ADC readings against time
plt.figure()
plt.plot(timestamps, adc_readings)
plt.title("ADC Reading vs. Time")
plt.xlabel("Time (s)")
plt.ylabel("ADC Reading")
plt.grid(True)

# Plot LED intensity against time
plt.figure()
plt.plot(timestamps, intensity_readings)
plt.title("LED Intensity vs. Time")
plt.xlabel("Time (s)")
plt.ylabel("LED Intensity (%)")
plt.grid(True)

# Display both graphs
plt.show()

