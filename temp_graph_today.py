#!/usr/bin/env python3
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import csv
import datetime
import numpy as np
import sys
from datetime import datetime

#print "startet"

x = [] # Time
y = [] # Room Temperature
z = [] # Room humidity

w = [] # Kernel temperature
v = [] # Outdoor temperature
c = [] # Conditionin on/off
d = [] # Outdoor Humidity

now = datetime.now()
current_date = now.strftime("%Y-%m-%d")

if len(sys.argv) > 1:
        current_date = sys.argv[1]


srcfile = "/home/pi/conditions_log/" + current_date + ".csv"
outpath = "/home/pi/stats/"
tempfile = "temperature_today.png"
humfile = "humidity_today.png"

try:
        with open(srcfile, 'r') as csvfile:
                readCSV = csv.reader(csvfile, delimiter=';')
    
                for row in readCSV:
                        try:
                                timestamp = row[0] #int(datetime.time(row[0]).total_seconds())
                                temperature = float(row[1])
                                humidity = float(row[2])
                                kernel_temperature = float(row[3])
                                weather_temperature = float(row[5])
                                weather_humditiy = float(row[6])
                                weather_clouds = float(row[7])

                                hours,minutes,seconds = timestamp.split(":")
                                minutes = int(hours)*60+int(minutes)
                                seconds = minutes*60+int(seconds)

                                n = len(y)
                                if n > 2:
                                        if (seconds < x[-1]):
                                                break

                                #print "Found entry:", timestamp, temperature, humidity, kernel
                                time = 24*(float(seconds)/86399.0)
                                x.append(time)
                                y.append(temperature)
                                z.append(humidity)
                                w.append(kernel_temperature)
                                v.append(weather_temperature)
                                d.append(weather_humditiy)
                        except ValueError:
                                print('Value Error ' + str(row))
                                next(readCSV)
                        except TypeError:
                                print('Type Error ' + str(row))
                                next(readCSV)
        print('Found entries:' + str(len(x)))

        fig, ax = plt.subplots()
        plt.plot(x, y, 'b')
        # kernel temperature
        #plt.plot(x, w, 'r')
        plt.plot(x, v, 'g')
        #minTemp = min(y)-1
        minTempIn = min(y)-1
        minTempOut = min(v)-1
        minTemp = min([0, minTempIn, minTempOut])
        maxTempIn = max(y)+1
        maxTempKernel = max(w)+1
        maxTempOut = max(v)+1
        maxTemp = max([maxTempIn, maxTempOut])
        v1 = [0, 24, minTemp, maxTemp]
        plt.axis(v1)
        plt.xticks(np.arange(0, 24, 2.0))
        ax.grid(color='r', linestyle='-', linewidth=0.2)
        ax.set(xlabel='Daytime', ylabel='Temperature [deg C]', title='Temperature')
        fig.savefig(outpath + tempfile)

        fig3, ax3 = plt.subplots()
        plt.plot(x, z, 'b')
        plt.plot(x, d, 'g')
        minHum = 0
        maxHum = 100
        v3 = [0, 24, minHum, maxHum]
        plt.axis(v3)
        plt.xticks(np.arange(0, 24, 2.0))
        ax3.grid(color='r', linestyle='-', linewidth=0.2)
        ax3.set(xlabel='Daytime', ylabel='Humidity [%]', title='Humidity')
        fig3.savefig(outpath + humfile)
except IOError:
    print("File " + srcfile + " not accessible")