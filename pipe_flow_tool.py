
import csv
import json
import math
import os
import sys
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime

APP_NAME = "Pipe Flow Engineering Tool\nPowered by Avitechno"
APP_VERSION = "1.0.0"

PIPE_DATA = {
    "1/2 in - DN15": 21.3,
    "3/4 in - DN20": 26.7,
    "1 in - DN25": 33.4,
    "1 1/4 in - DN32": 42.2,
    "1 1/2 in - DN40": 48.3,
    "2 in - DN50": 60.3,
    "2 1/2 in - DN65": 73.0,
    "3 in - DN80": 88.9,
    "4 in - DN100": 114.3,
    "5 in - DN125": 141.3,
    "6 in - DN150": 168.3,
    "8 in - DN200": 219.1,
    "10 in - DN250": 273.0,
    "12 in - DN300": 323.9,
    "14 in - DN350": 355.6,
    "16 in - DN400": 406.4,
    "18 in - DN450": 457.2,
    "20 in - DN500": 508.0,
    "24 in - DN600": 609.6,
    "30 in - DN750": 762.0,
    "36 in - DN900": 914.4,
    "40 in - DN1000": 1016.0,
    "48 in - DN1200": 1219.2,
    "60 in - DN1500": 1524.0,
    "72 in - DN1800": 1828.8,
    "80 in - DN2000": 2032.0,
}

WALL_FACTORS = {
    "Schedule 5": 0.025,
    "Schedule 10": 0.035,
    "Schedule 20": 0.045,
    "Schedule 40": 0.055,
    "Schedule 80": 0.075,
    "Schedule 160": 0.110,
}

PHASES = [
    ("1. Concept and Design Basis", [
        "Define fluid composition, temperature and pressure.",
        "Establish design life, availability and operating philosophy.",
        "Select governing piping code and design standards.",
        "Prepare preliminary line list and utility summary."
    ]),
    ("2. Process Design", [
        "Develop process flow diagrams and heat/material balance.",
        "Prepare P&IDs with valves, instruments and safeguards.",
        "Define normal, start-up, shutdown and upset cases.",
        "Identify relief, drainage, venting and isolation requirements."
    ]),
    ("3. Hydraulic Engineering", [
        "Size suction and discharge piping.",
        "Calculate velocity, Reynolds number and friction loss.",
        "Check pump head, NPSH and operating point.",
        "Assess erosion, cavitation, surge and two-phase risk."
    ]),
    ("4. Detailed Piping Design", [
        "Prepare plot plan, equipment layout and 3D model.",
        "Develop piping classes and material specifications.",
        "Perform flexibility and stress analysis.",
        "Issue isometrics, support drawings and MTO."
    ]),
    ("5. Procurement and Fabrication", [
        "Prepare technical requisitions and bid evaluations.",
        "Review vendor drawings and material certificates.",
        "Control WPS/PQR and welder qualifications.",
        "Perform inspection, NDE and dimensional checks."
    ]),
    ("6. Construction and Testing", [
        "Verify routing, supports, slopes and accessibility.",
        "Manage field welds, NDE and punch listing.",
        "Conduct hydrostatic or pneumatic pressure testing.",
        "Complete flushing, cleaning and reinstatement."
    ]),
    ("7. Pre-commissioning", [
        "Confirm mechanical completion and line walkdown.",
        "Perform leak testing and system drying.",
        "Calibrate instruments and verify valve stroking.",
        "Execute flushing, blowing and chemical cleaning."
    ]),
    ("8. Commissioning and Operation", [
        "Introduce utility and process fluids safely.",
        "Start pumps and establish stable operating flow.",
        "Verify pressure, vibration, leakage and control response.",
        "Capture performance data and hand over as-built records."
    ]),
]

DEFAULTS = {
    "pipe_size": "4 in - DN100",
    "schedule": "Schedule 40",
    "flow_rate": 70.0,
    "pipe_length": 180.0,
    "density": 998.0,
    "viscosity": 1.0,
    "roughness": 0.045,
    "elevation": 4.0,
    "k_loss": 8.5,
    "efficiency": 72.0,
}

class PipeFlowApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1280x820")
        self.minsize(1050, 680)
        self.configure(bg="#0b1220")
        self.animation_running = True
        self.flow_offset = 0
        self.last_results = {}
        self._setup_style()
        self._build_ui()
        self.reset_defaults()
        self.after(80, self.animate_flow)

    def _setup_style(self):
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure(".", background="#0b1220", foreground="#e5eefc", fieldbackground="#162033")
        style.configure("TFrame", background="#0b1220")
        style.configure("Card.TFrame", background="#121b2b")
        style.configure("TLabel", background="#0b1220", foreground="#e5eefc", font=("Segoe UI", 10))
        style.configure("Card.TLabel", background="#121b2b", foreground="#e5eefc")
        style.configure("Title.TLabel", font=("Segoe UI Semibold", 19), foreground="#ffffff", background="#0b1220")
        style.configure("Section.TLabel", font=("Segoe UI Semibold", 12), foreground="#ffffff", background="#121b2b")
        style.configure("Metric.TLabel", font=("Segoe UI Semibold", 17), foreground="#55d6be", background="#121b2b")
        style.configure("Muted.TLabel", foreground="#93a4bd", background="#121b2b")
        style.configure("TButton", font=("Segoe UI Semibold", 10), padding=8)
        style.map("TButton", background=[("active", "#24435c")])
        style.configure("Accent.TButton", background="#1f9d8a", foreground="#ffffff")
        style.configure("TEntry", padding=6, fieldbackground="#182337", foreground="#ffffff")
        style.configure("TCombobox", padding=6, fieldbackground="#182337", foreground="#ffffff")
        style.configure("Treeview", background="#121b2b", fieldbackground="#121b2b", foreground="#e5eefc", rowheight=27)
        style.configure("Treeview.Heading", background="#1a2940", foreground="#ffffff", font=("Segoe UI Semibold", 10))
        style.map("Treeview", background=[("selected", "#1f6f78")])

    def _build_ui(self):
        top = ttk.Frame(self, padding=(16, 12))
        top.pack(fill="x")
        brand=ttk.Frame(top)
brand.pack(side="left")
canvas=tk.Canvas(brand,width=52,height=52,bg="#0b1220",highlightthickness=0)
canvas.pack(side="left",padx=(0,8))
canvas.create_oval(6,6,46,46,fill="#1f9d8a",outline="#55d6be",width=2)
canvas.create_text(26,26,text="A",fill="white",font=("Segoe UI",22,"bold"))
labels=ttk.Frame(brand)
labels.pack(side="left")
ttk.Label(labels, text="Pipe Flow Engineering Tool", style="Title.TLabel").pack(anchor="w")
ttk.Label(labels,text="Powered by AVITECHNO | Developed by Avinash Kumar",foreground="#55d6be").pack(anchor="w")
        ttk.Label(top, text="ASME-based preliminary hydraulic sizing and visualisation",
                  foreground="#93a4bd").pack(side="left", padx=15, pady=(7,0))
        ttk.Button(top, text="Save Project", command=self.save_project).pack(side="right", padx=4)
        ttk.Button(top, text="Open Project", command=self.open_project).pack(side="right", padx=4)
        ttk.Button(top, text="Export CSV", command=self.export_csv).pack(side="right", padx=4)

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=14, pady=(0, 14))

        self.dashboard_tab = ttk.Frame(notebook)
        self.phases_tab = ttk.Frame(notebook)
        self.reference_tab = ttk.Frame(notebook)
        notebook.add(self.dashboard_tab, text="  Flow Dashboard  ")
        notebook.add(self.phases_tab, text="  Project Phases  ")
        notebook.add(self.reference_tab, text="  Pipe Reference  ")

        self._build_dashboard()
        self._build_phases()
        self._build_reference()

    def _build_dashboard(self):
        paned = ttk.Panedwindow(self.dashboard_tab, orient="horizontal")
        paned.pack(fill="both", expand=True, padx=10, pady=10)

        left = ttk.Frame(paned, style="Card.TFrame", padding=14)
        center = ttk.Frame(paned, style="Card.TFrame", padding=14)
        right = ttk.Frame(paned, style="Card.TFrame", padding=14)
        paned.add(left, weight=1)
        paned.add(center, weight=2)
        paned.add(right, weight=1)

        ttk.Label(left, text="Engineering Inputs", style="Section.TLabel").pack(anchor="w", pady=(0,10))
        self.vars = {
            "pipe_size": tk.StringVar(),
            "schedule": tk.StringVar(),
            "flow_rate": tk.StringVar(),
            "pipe_length": tk.StringVar(),
            "density": tk.StringVar(),
            "viscosity": tk.StringVar(),
            "roughness": tk.StringVar(),
            "elevation": tk.StringVar(),
            "k_loss": tk.StringVar(),
            "efficiency": tk.StringVar(),
        }

        self._combo(left, "Nominal pipe size", self.vars["pipe_size"], list(PIPE_DATA.keys()))
        self._combo(left, "Pipe schedule", self.vars["schedule"], list(WALL_FACTORS.keys()))
        self._entry(left, "Flow rate (m³/h)", self.vars["flow_rate"])
        self._entry(left, "Pipe length (m)", self.vars["pipe_length"])
        self._entry(left, "Fluid density (kg/m³)", self.vars["density"])
        self._entry(left, "Dynamic viscosity (mPa·s)", self.vars["viscosity"])
        self._entry(left, "Absolute roughness (mm)", self.vars["roughness"])
        self._entry(left, "Static elevation (m)", self.vars["elevation"])
        self._entry(left, "Fittings coefficient K", self.vars["k_loss"])
        self._entry(left, "Pump efficiency (%)", self.vars["efficiency"])

        btns = ttk.Frame(left, style="Card.TFrame")
        btns.pack(fill="x", pady=(12,0))
        ttk.Button(btns, text="Calculate", style="Accent.TButton", command=self.calculate).pack(side="left", fill="x", expand=True, padx=(0,4))
        ttk.Button(btns, text="Reset", command=self.reset_defaults).pack(side="left", fill="x", expand=True, padx=(4,0))

        ttk.Label(center, text="Live Piping Process", style="Section.TLabel").pack(anchor="w")
        ttk.Label(center, text="Tank → Pump → Control Valve → Process Vessel", style="Muted.TLabel").pack(anchor="w", pady=(2,8))

        self.canvas = tk.Canvas(center, bg="#0d1726", highlightthickness=1, highlightbackground="#29405f", height=350)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.draw_process())

        controls = ttk.Frame(center, style="Card.TFrame")
        controls.pack(fill="x", pady=(10,0))
        self.flow_btn = ttk.Button(controls, text="Pause Flow", command=self.toggle_animation)
        self.flow_btn.pack(side="left")
        self.status_label = ttk.Label(controls, text="Ready", style="Muted.TLabel")
        self.status_label.pack(side="right")

        ttk.Label(right, text="Calculated Results", style="Section.TLabel").pack(anchor="w", pady=(0,10))
        self.metric_labels = {}
        for key, title in [
            ("regime", "Flow regime"),
            ("re", "Reynolds number"),
            ("velocity", "Velocity"),
            ("pressure_drop", "Pressure drop"),
            ("head", "Required pump head"),
            ("friction", "Friction factor"),
            ("hydraulic_power", "Hydraulic power"),
            ("motor_power", "Estimated motor power"),
            ("od", "Outside diameter"),
            ("id", "Internal diameter"),
        ]:
            box = ttk.Frame(right, style="Card.TFrame")
            box.pack(fill="x", pady=4)
            ttk.Label(box, text=title, style="Muted.TLabel").pack(anchor="w")
            lbl = ttk.Label(box, text="-", style="Metric.TLabel")
            lbl.pack(anchor="w")
            self.metric_labels[key] = lbl

        ttk.Separator(right).pack(fill="x", pady=10)
        ttk.Label(right, text="Design Assessment", style="Section.TLabel").pack(anchor="w")
        self.assessment = tk.Text(right, height=8, bg="#0d1726", fg="#dce8f7", insertbackground="white",
                                  relief="flat", wrap="word", font=("Segoe UI", 10))
        self.assessment.pack(fill="both", expand=True, pady=(8,0))
        self.assessment.configure(state="disabled")

    def _build_phases(self):
        outer = ttk.Frame(self.phases_tab, padding=14)
        outer.pack(fill="both", expand=True)
        ttk.Label(outer, text="Full Piping Project Phase Programme", style="Title.TLabel").pack(anchor="w")
        ttk.Label(outer, text="Engineering deliverables from concept through commissioning.",
                  foreground="#93a4bd").pack(anchor="w", pady=(2,10))

        left = ttk.Frame(outer, style="Card.TFrame", padding=10)
        left.pack(side="left", fill="y")
        right = ttk.Frame(outer, style="Card.TFrame", padding=16)
        right.pack(side="left", fill="both", expand=True, padx=(10,0))

        self.phase_list = tk.Listbox(left, bg="#121b2b", fg="#e5eefc", selectbackground="#1f6f78",
                                     borderwidth=0, highlightthickness=0, width=34, font=("Segoe UI", 10))
        self.phase_list.pack(fill="y", expand=True)
        for title, _ in PHASES:
            self.phase_list.insert("end", title)
        self.phase_list.bind("<<ListboxSelect>>", self.show_phase)
        self.phase_list.selection_set(0)

        self.phase_title = ttk.Label(right, text="", style="Section.TLabel")
        self.phase_title.pack(anchor="w")
        self.phase_text = tk.Text(right, bg="#121b2b", fg="#e5eefc", relief="flat",
                                  font=("Segoe UI", 11), wrap="word")
        self.phase_text.pack(fill="both", expand=True, pady=(10,0))
        self.show_phase()

    def _build_reference(self):
        frame = ttk.Frame(self.reference_tab, padding=14)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="ASME Pipe Size Reference", style="Title.TLabel").pack(anchor="w")
        ttk.Label(frame, text="Outside diameters are based on common ASME B36.10M/B36.19M nominal sizes. Final wall thickness must be verified from the governing standard.",
                  foreground="#93a4bd", wraplength=1000).pack(anchor="w", pady=(2,10))

        columns = ("size", "od")
        tree = ttk.Treeview(frame, columns=columns, show="headings")
        tree.heading("size", text="Nominal Pipe Size")
        tree.heading("od", text="Outside Diameter (mm)")
        tree.column("size", width=260)
        tree.column("od", width=200)
        for size, od in PIPE_DATA.items():
            tree.insert("", "end", values=(size, f"{od:.1f}"))
        tree.pack(fill="both", expand=True)

    def _entry(self, parent, label, variable):
        ttk.Label(parent, text=label, style="Card.TLabel").pack(anchor="w", pady=(5,2))
        ent = ttk.Entry(parent, textvariable=variable)
        ent.pack(fill="x")
        ent.bind("<Return>", lambda e: self.calculate())

    def _combo(self, parent, label, variable, values):
        ttk.Label(parent, text=label, style="Card.TLabel").pack(anchor="w", pady=(5,2))
        combo = ttk.Combobox(parent, textvariable=variable, values=values, state="readonly")
        combo.pack(fill="x")
        combo.bind("<<ComboboxSelected>>", lambda e: self.calculate())

    def get_float(self, key):
        try:
            return float(self.vars[key].get())
        except ValueError:
            raise ValueError(f"Invalid value for {key.replace('_',' ')}")

    def calculate(self):
        try:
            size = self.vars["pipe_size"].get()
            schedule = self.vars["schedule"].get()
            od_mm = PIPE_DATA[size]
            wall_mm = max(1.5, od_mm * WALL_FACTORS[schedule])
            id_mm = max(2.0, od_mm - 2 * wall_mm)
            d = id_mm / 1000.0
            q = self.get_float("flow_rate") / 3600.0
            length = self.get_float("pipe_length")
            rho = self.get_float("density")
            mu = self.get_float("viscosity") / 1000.0
            roughness = self.get_float("roughness") / 1000.0
            elevation = self.get_float("elevation")
            k_loss = self.get_float("k_loss")
            efficiency = self.get_float("efficiency") / 100.0

            if min(d, q, length, rho, mu, efficiency) <= 0:
                raise ValueError("All principal values must be greater than zero.")

            area = math.pi * d**2 / 4
            velocity = q / area
            reynolds = rho * velocity * d / mu

            if reynolds < 2300:
                friction = 64 / reynolds
                regime = "Laminar"
            else:
                friction = 0.25 / (math.log10(roughness/(3.7*d) + 5.74/(reynolds**0.9))**2)
                regime = "Transitional" if reynolds < 4000 else "Turbulent"

            velocity_head = velocity**2 / (2 * 9.81)
            pipe_head = friction * (length/d) * velocity_head
            fittings_head = k_loss * velocity_head
            total_head = max(0.0, pipe_head + fittings_head + elevation)
            pressure_drop_bar = rho * 9.81 * (pipe_head + fittings_head) / 100000
            hydraulic_power = rho * 9.81 * q * total_head / 1000
            motor_power = hydraulic_power / efficiency

            self.last_results = {
                "Timestamp": datetime.now().isoformat(timespec="seconds"),
                "Pipe Size": size,
                "Schedule": schedule,
                "Outside Diameter mm": od_mm,
                "Estimated Wall Thickness mm": wall_mm,
                "Internal Diameter mm": id_mm,
                "Flow Rate m3/h": self.get_float("flow_rate"),
                "Pipe Length m": length,
                "Density kg/m3": rho,
                "Viscosity mPa.s": self.get_float("viscosity"),
                "Roughness mm": self.get_float("roughness"),
                "Elevation m": elevation,
                "K Loss": k_loss,
                "Pump Efficiency %": self.get_float("efficiency"),
                "Velocity m/s": velocity,
                "Reynolds Number": reynolds,
                "Flow Regime": regime,
                "Friction Factor": friction,
                "Pressure Drop bar": pressure_drop_bar,
                "Total Head m": total_head,
                "Hydraulic Power kW": hydraulic_power,
                "Estimated Motor Power kW": motor_power,
            }

            values = {
                "regime": regime,
                "re": f"{reynolds:,.0f}",
                "velocity": f"{velocity:.2f} m/s",
                "pressure_drop": f"{pressure_drop_bar:.2f} bar",
                "head": f"{total_head:.2f} m",
                "friction": f"{friction:.4f}",
                "hydraulic_power": f"{hydraulic_power:.2f} kW",
                "motor_power": f"{motor_power:.2f} kW",
                "od": f"{od_mm:.1f} mm",
                "id": f"{id_mm:.1f} mm",
            }
            for key, val in values.items():
                self.metric_labels[key].configure(text=val)

            notes = []
            if 0.6 <= velocity <= 3.0:
                notes.append("✓ Velocity is within a typical preliminary liquid-service range.")
            elif velocity < 0.6:
                notes.append("! Low velocity: review sedimentation, air pockets and minimum transport velocity.")
            else:
                notes.append("! High velocity: review erosion, noise, vibration and water hammer.")

            if pressure_drop_bar <= 3:
                notes.append("✓ Pressure drop is below the preliminary 3 bar screening limit.")
            else:
                notes.append("! High pressure drop: consider a larger pipe, shorter route or fewer fittings.")

            if reynolds < 2300:
                notes.append("! Laminar flow: verify viscosity and friction correlation.")
            elif reynolds < 4000:
                notes.append("! Transitional flow: results may be unstable.")
            else:
                notes.append("✓ Fully turbulent flow regime.")

            notes.append("Note: This tool is for preliminary engineering only. Confirm dimensions, NPSH, surge, stress, material and code compliance before construction.")
            self.assessment.configure(state="normal")
            self.assessment.delete("1.0", "end")
            self.assessment.insert("1.0", "\n\n".join(notes))
            self.assessment.configure(state="disabled")
            self.status_label.configure(text="Calculation updated")
            self.draw_process()
        except Exception as exc:
            messagebox.showerror("Calculation Error", str(exc))
            self.status_label.configure(text="Input error")

    def draw_process(self):
        c = self.canvas
        if not c.winfo_exists():
            return
        c.delete("all")
        w = max(c.winfo_width(), 600)
        h = max(c.winfo_height(), 300)
        cy = h * 0.58

        c.create_rectangle(35, cy-105, 165, cy+55, outline="#55d6be", width=3, fill="#15243a")
        c.create_rectangle(48, cy-20, 152, cy+42, outline="", fill="#1f6f78")
        c.create_text(100, cy-80, text="FEED TANK", fill="#e5eefc", font=("Segoe UI Semibold", 12))

        pump_x = w * 0.36
        valve_x = w * 0.61
        vessel_x = w - 145

        c.create_line(165, cy, pump_x-48, cy, fill="#4c688c", width=18, capstyle="round")
        c.create_line(pump_x+48, cy, valve_x-30, cy, fill="#4c688c", width=18, capstyle="round")
        c.create_line(valve_x+30, cy, vessel_x-65, cy, fill="#4c688c", width=18, capstyle="round")

        c.create_oval(pump_x-46, cy-46, pump_x+46, cy+46, outline="#55d6be", width=4, fill="#16283d")
        c.create_polygon(pump_x-20, cy-25, pump_x+28, cy, pump_x-20, cy+25, fill="#55d6be")
        c.create_text(pump_x, cy+75, text="CENTRIFUGAL PUMP", fill="#dce8f7", font=("Segoe UI", 10))

        c.create_polygon(valve_x-28, cy-28, valve_x, cy, valve_x-28, cy+28, outline="#55d6be", fill="#16283d", width=3)
        c.create_polygon(valve_x+28, cy-28, valve_x, cy, valve_x+28, cy+28, outline="#55d6be", fill="#16283d", width=3)
        c.create_line(valve_x, cy-2, valve_x, cy-62, fill="#55d6be", width=3)
        c.create_rectangle(valve_x-20, cy-82, valve_x+20, cy-62, outline="#55d6be", fill="#16283d", width=2)
        c.create_text(valve_x, cy+75, text="CONTROL VALVE", fill="#dce8f7", font=("Segoe UI", 10))

        c.create_rectangle(vessel_x-65, cy-110, vessel_x+65, cy+65, outline="#55d6be", width=3, fill="#15243a")
        c.create_rectangle(vessel_x-52, cy-15, vessel_x+52, cy+50, outline="", fill="#1f6f78")
        c.create_text(vessel_x, cy-85, text="PROCESS VESSEL", fill="#e5eefc", font=("Segoe UI Semibold", 12))

        segments = [(175, pump_x-58), (pump_x+58, valve_x-40), (valve_x+40, vessel_x-75)]
        for start, end in segments:
            length = max(1, end-start)
            x = start + (self.flow_offset % max(24, int(length)))
            while x < end:
                c.create_oval(x-5, cy-5, x+5, cy+5, fill="#55d6be", outline="")
                x += 26

        if self.last_results:
            v = self.last_results.get("Velocity m/s", 0)
            p = self.last_results.get("Pressure Drop bar", 0)
            c.create_text(w/2, 25, text=f"Velocity {v:.2f} m/s   |   Pressure Drop {p:.2f} bar",
                          fill="#93a4bd", font=("Segoe UI", 11))

    def animate_flow(self):
        if self.animation_running:
            self.flow_offset = (self.flow_offset + 4) % 500
            self.draw_process()
        self.after(80, self.animate_flow)

    def toggle_animation(self):
        self.animation_running = not self.animation_running
        self.flow_btn.configure(text="Pause Flow" if self.animation_running else "Resume Flow")

    def reset_defaults(self):
        for key, value in DEFAULTS.items():
            self.vars[key].set(str(value))
        self.calculate()

    def show_phase(self, event=None):
        selection = self.phase_list.curselection()
        idx = selection[0] if selection else 0
        title, items = PHASES[idx]
        self.phase_title.configure(text=title)
        self.phase_text.configure(state="normal")
        self.phase_text.delete("1.0", "end")
        self.phase_text.insert("1.0", "\n\n".join(f"• {item}" for item in items))
        self.phase_text.configure(state="disabled")

    def save_project(self):
        path = filedialog.asksaveasfilename(
            title="Save Pipe Flow Project",
            defaultextension=".pflow",
            filetypes=[("Pipe Flow Project", "*.pflow"), ("JSON", "*.json")]
        )
        if not path:
            return
        data = {key: var.get() for key, var in self.vars.items()}
        data["results"] = self.last_results
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        messagebox.showinfo("Saved", "Project saved successfully.")

    def open_project(self):
        path = filedialog.askopenfilename(
            title="Open Pipe Flow Project",
            filetypes=[("Pipe Flow Project", "*.pflow *.json"), ("All Files", "*.*")]
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            for key, var in self.vars.items():
                if key in data:
                    var.set(str(data[key]))
            self.calculate()
            messagebox.showinfo("Opened", "Project opened successfully.")
        except Exception as exc:
            messagebox.showerror("Open Error", str(exc))

    def export_csv(self):
        if not self.last_results:
            self.calculate()
        path = filedialog.asksaveasfilename(
            title="Export Calculation",
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")]
        )
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Parameter", "Value"])
            for key, value in self.last_results.items():
                writer.writerow([key, value])
        messagebox.showinfo("Export Complete", "Calculation exported to CSV.")

if __name__ == "__main__":
    app = PipeFlowApp()
    app.mainloop()
