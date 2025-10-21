import tkinter as tk
from tkinter import messagebox, simpledialog
from datetime import datetime

ROWS = 10
COLS = 6
import tkinter as tk
from tkinter import messagebox, simpledialog
from datetime import datetime

ROWS = 10
COLS = 6
ALLOWED_COLS = [0, 2, 3, 5]
MAX_CAPACITY = len(ALLOWED_COLS) * ROWS
LOG_FILE = "parking_log.txt"


class Vehicle:
    def __init__(self, vehicle_type, vehicle_number, row, col):
        self.vehicle_type = vehicle_type
        self.vehicle_number = vehicle_number
        self.in_time = datetime.now()
        self.row = row
        self.col = col


class ParkingLot:
    def __init__(self):
        self.grid = [[None for _ in range(COLS)] for _ in range(ROWS)]
        self.vehicles = {}

    def is_slot_available(self, row, col):
        return 0 <= row < ROWS and 0 <= col < COLS and col in ALLOWED_COLS and self.grid[row][col] is None

    def add_vehicle(self, vehicle_type, vehicle_number, row, col):
        if len(self.vehicles) >= MAX_CAPACITY:
            return "Parking lot is full!"
        if not self.is_slot_available(row, col):
            return "Selected slot is not available."
        if vehicle_number in self.vehicles:
            return "Vehicle number already parked."
        vehicle = Vehicle(vehicle_type, vehicle_number, row, col)
        self.grid[row][col] = vehicle
        self.vehicles[vehicle_number] = vehicle
        self.log_entry(vehicle)
        return "Vehicle added successfully."

    def remove_vehicle(self, vehicle_number):
        vehicle = self.vehicles.get(vehicle_number)
        if not vehicle:
            return "Vehicle not found."
        row, col = vehicle.row, vehicle.col
        self.grid[row][col] = None
        del self.vehicles[vehicle_number]
        out_time = datetime.now()
        total_minutes = int((out_time - vehicle.in_time).total_seconds() / 60)
        rate = 0.5 if vehicle.vehicle_type == "2" else 0.75
        charges = total_minutes * rate
        self.log_exit(vehicle, out_time, total_minutes, charges)
        return (
            f"Vehicle Type   : {vehicle.vehicle_type} wheeler\n"
            f"Vehicle Number : {vehicle.vehicle_number}\n"
            f"Parked At      : Row {row+1}, Column {col+1}\n"
            f"Entry Time     : {vehicle.in_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"Exit Time      : {out_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
            f"Duration       : {total_minutes} minutes\n"
            f"Charge         : Rs {charges:.2f}"
        )

    def get_vehicles_info(self):
        if not self.vehicles:
            return "Parking lot is empty."
        return "\n".join(
            f"{v.vehicle_number} ({v.vehicle_type} wheeler) at Row {v.row+1}, Col {v.col+1} | In: {v.in_time.strftime('%H:%M:%S')}"
            for v in self.vehicles.values()
        )

    def log_entry(self, vehicle):
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(
                f"ENTRY,{vehicle.vehicle_number},{vehicle.vehicle_type},{vehicle.row},{vehicle.col},"
                f"{vehicle.in_time.strftime('%Y-%m-%d %H:%M:%S')}\n"
            )

    def log_exit(self, vehicle, exit_time, duration_minutes, charges):
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(
                f"EXIT,{vehicle.vehicle_number},{vehicle.vehicle_type},{vehicle.row},{vehicle.col},"
                f"{vehicle.in_time.strftime('%Y-%m-%d %H:%M:%S')},{exit_time.strftime('%Y-%m-%d %H:%M:%S')},"
                f"{duration_minutes},{charges:.2f}\n"
            )

    def get_history(self):
        try:
            with open(LOG_FILE, "r", encoding="utf-8") as f:
                content = f.read()
            return content if content.strip() else "No history found."
        except FileNotFoundError:
            return "No history found."


class ParkingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Parking Lot System (Matrix View)")
        self.lot = ParkingLot()
        self.vehicle_number = ""
        self.vehicle_type = ""

        tk.Label(root, text="Parking Lot System", font=("Arial", 16, "bold")).pack(pady=10)
        tk.Button(root, text="Vehicle Entry", width=20, command=self.vehicle_entry).pack(pady=5)
        tk.Button(root, text="Vehicle Exit", width=20, command=self.vehicle_exit).pack(pady=5)
        tk.Button(root, text="Show Parked Vehicles", width=20, command=self.display_vehicles).pack(pady=5)
        tk.Button(root, text="Show History", width=20, command=self.show_history).pack(pady=5)

        self.output_text = tk.Text(root, height=15, width=70)
        self.output_text.pack(pady=10)

        self.slot_count_label = tk.Label(root, text="", font=("Arial", 12, "bold"))
        self.slot_count_label.pack(pady=5)
        self.update_free_slots()

    def vehicle_entry(self):
        number = simpledialog.askstring("Vehicle Number", "Enter vehicle number:")
        if not number:
            return
        self.vehicle_number = number.strip()
        type_window = tk.Toplevel(self.root)
        type_window.title("Select Vehicle Type")
        tk.Label(type_window, text="Choose Vehicle Type:").pack(pady=5)
        tk.Button(type_window, text="2-Wheeler", command=lambda: self.select_type("2", type_window)).pack(pady=5)
        tk.Button(type_window, text="4-Wheeler", command=lambda: self.select_type("4", type_window)).pack(pady=5)

    def select_type(self, vehicle_type, type_window):
        self.vehicle_type = vehicle_type
        type_window.destroy()
        self.open_matrix()

    def open_matrix(self):
        matrix_window = tk.Toplevel(self.root)
        matrix_window.title("Select Parking Slot")
        tk.Label(matrix_window, text="Click an available (green) slot to park").pack(pady=5)
        frame = tk.Frame(matrix_window)
        frame.pack()
        for r in range(ROWS):
            for c in range(COLS):
                vehicle = self.lot.grid[r][c]
                slot_text = f"{r+1},{c+1}"
                if c not in ALLOWED_COLS:
                    color, state = "gray", tk.DISABLED
                elif vehicle:
                    color, state = "red", tk.DISABLED
                    slot_text = vehicle.vehicle_number
                else:
                    color, state = "lightgreen", tk.NORMAL
                btn = tk.Button(frame, text=slot_text, width=9, height=2, bg=color, state=state)
                btn.config(command=lambda rr=r, cc=c, win=matrix_window: self.confirm_parking(rr, cc, win))
                btn.grid(row=r, column=c, padx=2, pady=2)

    def confirm_parking(self, row, col, window):
        result = self.lot.add_vehicle(self.vehicle_type, self.vehicle_number, row, col)
        messagebox.showinfo("Parking Info", result)
        self.update_free_slots()
        window.destroy()

    def vehicle_exit(self):
        number = simpledialog.askstring("Vehicle Exit", "Enter vehicle number to exit:")
        if not number:
            return
        result = self.lot.remove_vehicle(number.strip())
        messagebox.showinfo("Receipt", result)
        self.update_free_slots()

    def display_vehicles(self):
        info = self.lot.get_vehicles_info()
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, info)

    def show_history(self):
        history = self.lot.get_history()
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert(tk.END, history)

    def update_free_slots(self):
        free = MAX_CAPACITY - len(self.lot.vehicles)
        self.slot_count_label.config(text=f"Free Slots: {free} / {MAX_CAPACITY}")


def run_gui():
    root = tk.Tk()
    app = ParkingApp(root)
    root.mainloop()


if __name__ == "__main__":
    run_gui()