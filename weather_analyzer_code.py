"""
Weather Data Analyzer
----------------------
Enter daily temperature/rainfall data and generate weekly statistics.

Features:
- WeatherRecord class to hold a single day's data
- List of records (supports any number of days, weekly stats computed on 7-day chunks)
- Math functions for average, max, min, standard deviation, totals
- File read/write (CSV) so data persists between runs
- Formatted, aligned summary report

Run:
    python weather_analyzer.py
"""

import os
import math
from datetime import datetime

DATA_FILE = "weather_data.csv"


class WeatherRecord:
    """Represents one day's weather data."""

    def __init__(self, day_label, temperature, rainfall):
        self.day_label = day_label          # e.g. "Day 1" or a date string
        self.temperature = float(temperature)  # degrees (C or F, user's choice)
        self.rainfall = float(rainfall)        # mm (or inches)

    def to_csv_row(self):
        return f"{self.day_label},{self.temperature},{self.rainfall}"

    @staticmethod
    def from_csv_row(row):
        day_label, temp, rain = row.strip().split(",")
        return WeatherRecord(day_label, temp, rain)

    def __str__(self):
        return f"{self.day_label:<12} Temp: {self.temperature:6.1f}   Rainfall: {self.rainfall:6.1f}"


class WeatherAnalyzer:
    """Holds a collection of WeatherRecord objects and computes statistics."""

    def __init__(self):
        self.records = []  # list[WeatherRecord]

    # ---------- Data entry ----------
    def add_record_interactive(self):
        default_label = f"Day {len(self.records) + 1}"
        label = input(f"  Day label [{default_label}]: ").strip() or default_label

        temperature = self._read_float("  Temperature: ")
        rainfall = self._read_float("  Rainfall (0 if none): ")

        self.records.append(WeatherRecord(label, temperature, rainfall))
        print(f"  Added: {self.records[-1]}\n")

    @staticmethod
    def _read_float(prompt):
        while True:
            try:
                return float(input(prompt))
            except ValueError:
                print("  Please enter a valid number.")

    # ---------- File I/O ----------
    def save_to_file(self, filename=DATA_FILE):
        with open(filename, "w") as f:
            f.write("day_label,temperature,rainfall\n")
            for r in self.records:
                f.write(r.to_csv_row() + "\n")
        print(f"Saved {len(self.records)} record(s) to '{filename}'.")

    def load_from_file(self, filename=DATA_FILE):
        if not os.path.exists(filename):
            print(f"No file named '{filename}' found.")
            return
        with open(filename, "r") as f:
            lines = f.readlines()[1:]  # skip header
        self.records = [WeatherRecord.from_csv_row(line) for line in lines if line.strip()]
        print(f"Loaded {len(self.records)} record(s) from '{filename}'.")

    # ---------- Math / statistics helpers ----------
    @staticmethod
    def _average(values):
        return sum(values) / len(values) if values else 0.0

    @staticmethod
    def _std_dev(values):
        if len(values) < 2:
            return 0.0
        mean = WeatherAnalyzer._average(values)
        variance = sum((v - mean) ** 2 for v in values) / len(values)
        return math.sqrt(variance)

    def _chunk_into_weeks(self):
        """Split self.records into consecutive groups of 7."""
        return [self.records[i:i + 7] for i in range(0, len(self.records), 7)]

    def compute_week_stats(self, week_records):
        temps = [r.temperature for r in week_records]
        rains = [r.rainfall for r in week_records]

        stats = {
            "days": len(week_records),
            "avg_temp": self._average(temps),
            "max_temp": max(temps),
            "min_temp": min(temps),
            "temp_std": self._std_dev(temps),
            "total_rainfall": sum(rains),
            "avg_rainfall": self._average(rains),
            "rainy_days": sum(1 for r in rains if r > 0),
            "max_rainfall": max(rains),
        }
        return stats

    # ---------- Reporting ----------
    def print_summary(self):
        if not self.records:
            print("No data available. Add records or load a file first.\n")
            return

        weeks = self._chunk_into_weeks()

        print("\n" + "=" * 58)
        print(" WEATHER DATA SUMMARY".center(58))
        print("=" * 58)

        for week_num, week in enumerate(weeks, start=1):
            stats = self.compute_week_stats(week)
            print(f"\nWeek {week_num}  ({stats['days']} day(s))")
            print("-" * 58)
            for r in week:
                print(f"  {r}")
            print("-" * 58)
            print(f"  {'Average Temperature:':<25}{stats['avg_temp']:>10.2f}")
            print(f"  {'Max Temperature:':<25}{stats['max_temp']:>10.2f}")
            print(f"  {'Min Temperature:':<25}{stats['min_temp']:>10.2f}")
            print(f"  {'Temp Std Deviation:':<25}{stats['temp_std']:>10.2f}")
            print(f"  {'Total Rainfall:':<25}{stats['total_rainfall']:>10.2f}")
            print(f"  {'Average Rainfall/Day:':<25}{stats['avg_rainfall']:>10.2f}")
            print(f"  {'Max Rainfall (1 day):':<25}{stats['max_rainfall']:>10.2f}")
            print(f"  {'Rainy Days:':<25}{stats['rainy_days']:>10d}")

        # Overall stats across all records
        overall = self.compute_week_stats(self.records)
        print("\n" + "=" * 58)
        print(" OVERALL STATISTICS".center(58))
        print("=" * 58)
        print(f"  {'Total Days Recorded:':<25}{overall['days']:>10d}")
        print(f"  {'Average Temperature:':<25}{overall['avg_temp']:>10.2f}")
        print(f"  {'Max Temperature:':<25}{overall['max_temp']:>10.2f}")
        print(f"  {'Min Temperature:':<25}{overall['min_temp']:>10.2f}")
        print(f"  {'Total Rainfall:':<25}{overall['total_rainfall']:>10.2f}")
        print(f"  {'Rainy Days:':<25}{overall['rainy_days']:>10d}")
        print("=" * 58 + "\n")


import tkinter as tk
from tkinter import messagebox

analyzer = WeatherAnalyzer()

# ---------------- Functions ----------------

def add_record():
    day = day_entry.get().strip()
    temp = temp_entry.get().strip()
    rain = rain_entry.get().strip()

    if day == "":
        day = f"Day {len(analyzer.records)+1}"

    try:
        temp = float(temp)
        rain = float(rain)
    except ValueError:
        messagebox.showerror("Error", "Enter valid numbers.")
        return

    analyzer.records.append(WeatherRecord(day, temp, rain))

    

    refresh_records()

    day_entry.delete(0, tk.END)
    temp_entry.delete(0, tk.END)
    rain_entry.delete(0, tk.END)

    status.config(text="Status : Record Added")


def refresh_records():
    record_list.delete(0, tk.END)

    for record in analyzer.records:
        record_list.insert(tk.END, str(record))


def save_data():
    analyzer.save_to_file()
    status.config(text="Status : Data Saved")
    messagebox.showinfo("Saved", "Data saved successfully.")


def load_data():
    analyzer.load_from_file()
    refresh_records()
    status.config(text="Status : Data Loaded")
    messagebox.showinfo("Loaded", "Data loaded successfully.")


def show_summary():

    if not analyzer.records:
        messagebox.showwarning("No Data", "Please add records first.")
        return
    
def delete_record():
    selected = record_list.curselection()

    if not selected:
        messagebox.showwarning("Warning", "Please select a record to delete.")
        return

    index = selected[0]

    # Remove from the analyzer list
    analyzer.records.pop(index)

    # Refresh the Listbox
    refresh_records()

    # Clear the summary (optional)
    summary.delete("1.0", tk.END)

    status.config(text="Status : Record Deleted")

    stats = analyzer.compute_week_stats(analyzer.records)

    summary.delete("1.0", tk.END)

    summary.insert(tk.END, f"Total Days : {stats['days']}\n")
    summary.insert(tk.END, f"Average Temperature : {stats['avg_temp']:.2f}\n")
    summary.insert(tk.END, f"Maximum Temperature : {stats['max_temp']:.2f}\n")
    summary.insert(tk.END, f"Minimum Temperature : {stats['min_temp']:.2f}\n")
    summary.insert(tk.END, f"Temperature Std Dev : {stats['temp_std']:.2f}\n")
    summary.insert(tk.END, f"Total Rainfall : {stats['total_rainfall']:.2f}\n")
    summary.insert(tk.END, f"Average Rainfall : {stats['avg_rainfall']:.2f}\n")
    summary.insert(tk.END, f"Maximum Rainfall : {stats['max_rainfall']:.2f}\n")
    summary.insert(tk.END, f"Rainy Days : {stats['rainy_days']}\n")

    status.config(text="Status : Summary Generated")


# ---------------- Window ----------------

root = tk.Tk()
root.title("Weather Data Analyzer")
root.geometry("700x620")
root.resizable(False, False)

title = tk.Label(
    root,
    text="WEATHER DATA ANALYZER",
    font=("Arial", 16, "bold")
)
title.pack(pady=10)

frame = tk.Frame(root)
frame.pack()

tk.Label(frame, text="Day Label").grid(row=0, column=0, pady=5)

day_entry = tk.Entry(frame, width=25)
day_entry.grid(row=0, column=1)

tk.Label(frame, text="Temperature").grid(row=1, column=0, pady=5)

temp_entry = tk.Entry(frame, width=25)
temp_entry.grid(row=1, column=1)

tk.Label(frame, text="Rainfall").grid(row=2, column=0, pady=5)

rain_entry = tk.Entry(frame, width=25)
rain_entry.grid(row=2, column=1)

tk.Button(
    root,
    text="Add Record",
    width=20,
    command=add_record
).pack(pady=10)

tk.Button(
    root,
    text="Delete Record",
    width=20,
    command=delete_record
).pack(pady=5)

tk.Label(
    root,
    text="Weather Records",
    font=("Arial",12,"bold")
).pack()

record_list = tk.Listbox(root, width=80, height=10)
record_list.pack()

button_frame = tk.Frame(root)
button_frame.pack(pady=10)

tk.Button(
    button_frame,
    text="Save",
    width=12,
    command=save_data
).grid(row=0,column=0,padx=5)

tk.Button(
    button_frame,
    text="Load",
    width=12,
    command=load_data
).grid(row=0,column=1,padx=5)

tk.Button(
    button_frame,
    text="Show Summary",
    width=15,
    command=show_summary
).grid(row=0,column=2,padx=5)

tk.Label(
    root,
    text="Summary",
    font=("Arial",12,"bold")
).pack()

summary = tk.Text(root, width=70, height=8)
summary.pack()

status = tk.Label(
    root,
    text="Status : Ready",
    bd=1,
    relief=tk.SUNKEN,
    anchor="w"
)
status.pack(side=tk.BOTTOM, fill=tk.X)

root.mainloop()
