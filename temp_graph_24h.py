#!/usr/bin/env python3
import csv
import os
from datetime import datetime, timedelta
import matplotlib.pyplot as plt

# Paths
DATA_PATH = "/home/pi/conditions_log"
OUT_PATH = "/home/pi/stats"

# Time window: last 24 hours
cutoff = datetime.now() - timedelta(hours=24)

# Collect data
times, temp_in, temp_out, hum_in, hum_out = [], [], [], [], []

for days_back in (1, 0):  # yesterday and today
    filename = os.path.join(DATA_PATH, f"{(datetime.now()-timedelta(days=days_back)).strftime('%Y-%m-%d')}.csv")
    if not os.path.exists(filename):
        continue

    with open(filename, "r", encoding="utf-8") as f:
        reader = csv.reader(f, delimiter=";")
        for row in reader:
            try:
                # Parse timestamp with date
                basename = os.path.basename(filename).replace(".csv", "")
                file_date = datetime.strptime(basename, "%Y-%m-%d").date()
                row_time = datetime.strptime(row[0], "%H:%M:%S").time()
                ts = datetime.combine(file_date, row_time)

                if ts >= cutoff:
                    t_in = float(row[1])
                    h_in = float(row[2])
                    t_out = float(row[5])
                    h_out = float(row[6])

                    # Filter out unrealistic values
                    if -30 <= t_in <= 50 and -30 <= t_out <= 50 and 0 <= h_in <= 100 and 0 <= h_out <= 100:
                        times.append(ts)
                        temp_in.append(t_in)
                        hum_in.append(h_in)
                        temp_out.append(t_out)
                        hum_out.append(h_out)
                    else:
                        print(f"Skipping invalid row: {row}")
            except Exception as e:
                print("Skipping row:", row, e)

# === Plot Temperature (Indoor + Outdoor) ===
plt.figure(figsize=(10, 4))
plt.plot(times, temp_in, color="red", label="Indoor")
plt.plot(times, temp_out, color="orange", label="Outdoor")
plt.title("Temperature - Last 24 Hours")
plt.xlabel("Time")
plt.ylabel("Temperature (°C)")
plt.legend()
plt.grid(True)

if temp_in or temp_out:  # adjust axis only if data exists
    min_temp = min(temp_in + temp_out)
    max_temp = max(temp_in + temp_out)
    ymin = -1 if min_temp < 0 else 0
    ymax = max_temp + 1
    plt.ylim(ymin, ymax)

plt.tight_layout()
outfile_temp = os.path.join(
    OUT_PATH, "temperature_last24h.png"
)
plt.savefig(outfile_temp)
plt.close()
print(f"Saved: {outfile_temp}")

# === Plot Humidity (Indoor + Outdoor) ===
plt.figure(figsize=(10, 4))
plt.plot(times, hum_in, color="blue", label="Indoor")
plt.plot(times, hum_out, color="cyan", label="Outdoor")
plt.title("Humidity - Last 24 Hours")
plt.xlabel("Time")
plt.ylabel("Humidity (%)")
plt.ylim(0, 100)  # fixed y-scale for humidity
plt.legend()
plt.grid(True)
plt.tight_layout()
outfile_hum = os.path.join(
    OUT_PATH, "humidity_last24h.png"
)
plt.savefig(outfile_hum)
plt.close()
print(f"Saved: {outfile_hum}")
