import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import os


# read sensor data from CSV file and strip whitespace from column names
data = pd.read_csv('sensor_data.csv')
data.columns = data.columns.str.strip()

# extract raw sensor readings (y values)
ambient_temp_pt100 = data['Ambient_Temp_PT100'].to_numpy(dtype=float)
liquid_temp_pt1000 = data['Liquid_Temp_PT1000'].to_numpy(dtype=float)
holder_temp_pt100 = data['Holder_Temp_PT100'].to_numpy(dtype=float)

# x values are just all data point
x = np.arange(len(data))

# plot raw data together with increaseing time
plt.figure(figsize=(12, 8))
plt.subplot(2, 1, 1)
plt.plot(x, ambient_temp_pt100, label='Ambient Temp PT100', color='blue')
plt.plot(x, liquid_temp_pt1000, label='Liquid Temp PT1000', color='orange')
plt.plot(x, holder_temp_pt100, label='Holder Temp PT100', color='green')
plt.xlabel('Data Point Index')
plt.ylabel('Temperature (°C)')

plt.title('Raw Sensor Data Over Time')
plt.legend()
plt.grid()


# select only some ranges of data for calibration
# at 5 degrees -> index 6300 - 6800
# at 15 degrees -> index 9900 - 10150
# at 25 degrees -> index 12650 - 12850
# at 50 degrees -> index 15300 - 15550

ambient_temp_pt100_5 = np.mean(ambient_temp_pt100[6300:6800])
ambient_temp_pt100_15 = np.mean(ambient_temp_pt100[9900:10150])
ambient_temp_pt100_25 = np.mean(ambient_temp_pt100[12650:12850])
ambient_temp_pt100_50 = np.mean(ambient_temp_pt100[15300:15550])

liquid_temp_pt1000_5 = np.mean(liquid_temp_pt1000[6300:6800])
liquid_temp_pt1000_15 = np.mean(liquid_temp_pt1000[9900:10150])
liquid_temp_pt1000_25 = np.mean(liquid_temp_pt1000[12650:12850])
liquid_temp_pt1000_50 = np.mean(liquid_temp_pt1000[15300:15550])

holder_temp_pt100_5 = np.mean(holder_temp_pt100[6300:6800])
holder_temp_pt100_15 = np.mean(holder_temp_pt100[9900:10150])
holder_temp_pt100_25 = np.mean(holder_temp_pt100[12650:12850])
holder_temp_pt100_50 = np.mean(holder_temp_pt100[15300:15550])

# plot the selected regions by vertical lines
plt.axvline(x=6300, color='red', linestyle='--', label='5°C Range Start')
plt.axvline(x=6800, color='red', linestyle='--', label='5°C Range End')
plt.axvline(x=9900, color='purple', linestyle='--', label='15°C Range Start')
plt.axvline(x=10150, color='purple', linestyle='--', label='15°C Range End')
plt.axvline(x=12650, color='green', linestyle='--', label='25°C Range Start')
plt.axvline(x=12850, color='green', linestyle='--', label='25°C Range End')
plt.axvline(x=15300, color='blue', linestyle='--', label='50°C Range Start')
plt.axvline(x=15550, color='blue', linestyle='--', label='50°C Range End')


# 2-point calibration (offset and gain) at 5 and 50 degrees
# y = mx + b
# where y is the calibrated temperature, x is the raw sensor reading,
# m is the gain, and b is the offset.

# ambient_temp_pt100
Y = np.array([5.0, 50.0])  # known temperatures
X = np.array([ambient_temp_pt100_5, ambient_temp_pt100_50])
# compute the offsets and gains for each sensor
m_ambient, b_ambient = np.polyfit(X, Y, 1)
print(f"ambient_pt100_gain: {m_ambient:.5f}, ambient_pt100_offset: {b_ambient:.5f}")

# liquid_temp_pt1000
Y = np.array([5.0, 50.0])  # known temperatures
X = np.array([liquid_temp_pt1000_5, liquid_temp_pt1000_50])
# compute the offsets and gains for each sensor
m_liquid, b_liquid = np.polyfit(X, Y, 1)
print(f"liquid_pt1000_gain: {m_liquid:.5f}, liquid_pt1000_offset: {b_liquid:.5f}")

# holder_temp_pt100
Y = np.array([5.0, 50.0])  # known temperatures
X = np.array([holder_temp_pt100_5, holder_temp_pt100_50])
# compute the offsets and gains for each sensor
m_holder, b_holder = np.polyfit(X, Y, 1)
print(f"holder_pt100_gain: {m_holder:.5f}, holder_pt100_offset: {b_holder:.5f}")

# apply calibration to all data points
ambient_temp_pt100_calibrated = m_ambient * ambient_temp_pt100 + b_ambient
liquid_temp_pt1000_calibrated = m_liquid * liquid_temp_pt1000 + b_liquid
holder_temp_pt100_calibrated = m_holder * holder_temp_pt100 + b_holder
plt.subplot(2, 1, 2)
plt.plot(x, ambient_temp_pt100_calibrated, label='Ambient Temp PT100 (Calibrated)', color='blue')
plt.plot(x, liquid_temp_pt1000_calibrated, label='Liquid Temp PT1000 (Calibrated)', color='orange')
plt.plot(x, holder_temp_pt100_calibrated, label='Holder Temp PT100 (Calibrated)', color='green')
plt.axvline(x=6300, color='red', linestyle='--')
plt.axvline(x=6800, color='red', linestyle='--')
plt.axvline(x=9900, color='purple', linestyle='--')
plt.axvline(x=10150, color='purple', linestyle='--')
plt.axvline(x=12650, color='green', linestyle='--')
plt.axvline(x=12850, color='green', linestyle='--')
plt.axvline(x=15300, color='blue', linestyle='--')
plt.axvline(x=15550, color='blue', linestyle='--')
plt.xlabel('Data Point Index')
plt.ylabel('Temperature (°C)')
plt.title('Calibrated Sensor Data Over Time')
plt.grid()
# put gain and offset values in the legend
ambient_temp_pt100_calibrated_label = f"ambient_pt100_gain: {m_ambient:.5f}, ambient_pt100_offset: {b_ambient:.5f}"
liquid_temp_pt1000_calibrated_label = f"liquid_pt1000_gain: {m_liquid:.5f}, liquid_pt1000_offset: {b_liquid:.5f}"
holder_temp_pt100_calibrated_label = f"holder_pt100_gain: {m_holder:.5f}, holder_pt100_offset: {b_holder:.5f}"
plt.legend([ambient_temp_pt100_calibrated_label, liquid_temp_pt1000_calibrated_label, holder_temp_pt100_calibrated_label])

plt.show()