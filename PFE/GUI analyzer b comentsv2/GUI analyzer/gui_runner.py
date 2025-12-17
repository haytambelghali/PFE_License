import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import subprocess
import threading
import os
import sys

class LogAnalyzerRunner(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Log Analyzer Runner")
        self.geometry("900x700")
        self.configure(bg="#1f1f1f")

        self.label = tk.Label(self, text="Select a script to run:", font=("Segoe UI", 14, "bold"),
                              fg="#e0e0e0", bg="#1f1f1f")

        self.label.pack(pady=15)

        self.scripts = {
            "Pattern Analyzer": "Analyzer_pattern/analyzer_pattern.py",
            "Cluster Analyzer": "Analyzer_Cluster/analyzer_cluster.py",
            "Token Analyzer": "Analyzer_tokens/analyzer_tokens.py",            
            "Log Event Insight": "Log_Event_Insight/Log_Event_Insight.py",           
            "ML KMeans Main": "Analyze_ML_kmeans/main.py",
            "ML Regress Main": "Analyzer_ML_regress/main.py",
            "ML Isolation Forest": "ML_Isolation_Forest/main.py",
            "User Event Score": "User_Event_Count/user_event_score.py"
        }

        self.script_descriptions = {
           "Analyzer_tokens/analyzer_tokens.py": "Token Analyzer:\nThis visualization provides a comprehensive analysis of log entries by user and log type.\n- The grouped bar chart shows the count of each log type per user.\n- The pie chart displays the overall distribution of log types.\n- The time series plot illustrates how log counts vary over time for each log type.\n- This helps identify users generating more errors or warnings, overall log trends, and temporal patterns.",
          "Analyzer_Cluster/analyzer_cluster.py": "Cluster Analyzer:\nParses multiple log files and organizes logs by user and level.\nDisplays logs in a tree view with filters for user and level.\nHelps in exploring clustered log data interactively.",
           "Log_Event_Insight/Log_Event_Insight.py": "Log Event Insight:\nParses logs, performs feature engineering, and clusters log events based on log levels.\nVisualizes clusters in 2D space with resemblance lines.\nProvides insights into log event clusters and anomalies.",
         "Analyzer_pattern/analyzer_pattern.py": "Pattern Analyzer:\nDetects anomalies in logs based on known patterns and false positives.\nDisplays anomalies in a tree view with filtering and export options.\nHelps identify recurring problematic log patterns.",
           "Analyze_ML_kmeans/main.py": "ML KMeans Main:\nLoads and cleans log data, transforms to TF-IDF vectors.\nFinds optimal clusters and performs KMeans clustering.\nCalculates and normalizes anomaly scores with severity weighting.\nSaves results and visualizes clusters in 3D.",
           "Analyzer_ML_regress/main.py": "ML Regress Main:\nImplements a regression model to predict error counts in time windows.\nParses logs, extracts features, trains and evaluates the model.\nDetects anomalous time windows with high error rates.",
          "ML_Isolation_Forest/main.py": "ML Isolation Forest:\nPreprocesses logs, detects anomalies using Isolation Forest.\nVisualizes anomaly distribution to identify unusual log behavior.",
          "User_Event_Count/user_event_score.py": "User Event Score:\nParses logs by user, level, and message.\nCalculates count, level weight, and total score.\nExports results to CSV and prints top 5 messages by score."
        }

        self.selected_script = tk.StringVar(value="analyzer_tokens.py")

        # Use a frame for script selection with grid layout (no scrolling)
        self.script_frame = tk.Frame(self, bg="#1f1f1f", bd=2, relief="groove")
        self.script_frame.pack(pady=10, fill="x", padx=25)

        # Remove canvas and scrollbar for scrolling
        # Create radio buttons in a grid layout with 1 column (vertical order)
        col_count = 1
        row = 0
        col = 0
        # Define desired priority order for vertical layout
        priority_order = [
            "Analyzer_pattern/analyzer_pattern.py",
            "Analyzer_Cluster/analyzer_cluster.py",
            "Analyzer_tokens/analyzer_tokens.py",
            "User_Event_Count/user_event_score.py",
            "Log_Event_Insight/Log_Event_Insight.py",
            "Analyze_ML_kmeans/main.py",
            "Analyzer_ML_regress/main.py",
            "ML_Isolation_Forest/main.py"
        ]
        # Create a sorted list of (name, script) tuples based on priority
        sorted_scripts = []
        # Create a mapping from script path to name for quick lookup
        script_to_name = {v: k for k, v in self.scripts.items()}
        for script_path in priority_order:
            name = script_to_name.get(script_path)
            if name:
                sorted_scripts.append((name, script_path))
        # Add any scripts not in priority_order at the end
        for name, script in self.scripts.items():
            if script not in priority_order:
                sorted_scripts.append((name, script))
        # Create radio buttons in sorted order vertically
        for idx, (name, script) in enumerate(sorted_scripts):
            rb = tk.Radiobutton(self.script_frame, text=name, variable=self.selected_script, value=script,
                                fg="#e0e0e0", bg="#1f1f1f", selectcolor="#444444",
                                activebackground="#444444", activeforeground="#e0e0e0",
                                font=("Segoe UI", 12))
            rb.grid(row=idx, column=0, sticky="w", padx=20, pady=8)
            # row += 1
                
        self.log_path_frame = tk.Frame(self, bg="#1f1f1f", bd=2, relief="groove")
        self.log_path_frame.pack(pady=15, fill="x", padx=25)
    
        self.log_path_label = tk.Label(self.log_path_frame, text="Path to odoo.log:",
                                       fg="#e0e0e0", bg="#1f1f1f", font=("Segoe UI", 12))
        self.log_path_label.pack(side="left", padx=10, pady=10)

        self.log_path_var = tk.StringVar(value="")
        self.log_path_entry = tk.Entry(self.log_path_frame, textvariable=self.log_path_var,
                                      width=40, bg="#2e2e2e", fg="#e0e0e0",
                                      insertbackground="#e0e0e0", font=("Segoe UI", 12))
        self.log_path_entry.pack(side="left", padx=10, pady=10)

        self.browse_button = tk.Button(self.log_path_frame, text="Browse",
                                       command=self.browse_log_file,
                                       bg="#007acc", fg="white",
                                       font=("Segoe UI", 10, "bold"),
                                       activebackground="#005f9e",
                                       activeforeground="white", bd=0, relief="flat")
        self.browse_button.pack(side="left", padx=10, pady=10)

        self.run_button = tk.Button(self.log_path_frame, text="Run Script", command=self.run_script,
                                    bg="#007acc", fg="white",
                                    font=("Segoe UI", 14, "bold"),
                                    activebackground="#005f9e",
                                    activeforeground="white", bd=0, relief="flat")
        self.run_button.pack(side="left", padx=10, pady=10)

        self.output_text = tk.Text(self, height=15, width=80,
                                   bg="#2e2e2e", fg="#e0e0e0",
                                   insertbackground="#e0e0e0",
                                   font=("Consolas", 11), bd=2, relief="sunken")
        self.output_text.pack(padx=25, pady=10, fill="both", expand=True)

        self.scrollbar_output = ttk.Scrollbar(self, command=self.output_text.yview)
        self.scrollbar_output.pack(side=tk.RIGHT, fill="y", padx=(0, 25))
        self.output_text.config(yscrollcommand=self.scrollbar_output.set)

        # Status bar
        self.status_var = tk.StringVar()
        self.status_bar = tk.Label(self, textvariable=self.status_var, bd=1, relief=tk.SUNKEN,
                                   anchor="w", bg="#1f1f1f", fg="#e0e0e0", font=("Segoe UI", 10))
        self.status_bar.pack(side=tk.BOTTOM, fill="x")

        # Tooltip support
        # self.create_tooltips()  # Disabled to avoid error since not implemented

        # Recent files list
        self.recent_files = []
        # self.load_recent_files()  # Disabled to avoid error since not implemented

        # Progress bar
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(self, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", padx=25, pady=10)

        # Keyboard shortcuts
        self.bind_all("<Control-r>", lambda e: self.run_script())
        self.bind_all("<Control-b>", lambda e: self.browse_log_file())

        # Apply ttk styles for buttons and radio buttons
        style = ttk.Style(self)
        style.theme_use('clam')

        style.configure('TButton',
                        background='#007acc',
                        foreground='white',
                        font=('Segoe UI', 12, 'bold'),
                        borderwidth=0,
                        focusthickness=3,
                        focuscolor='none',
                        padding=8)
        style.map('TButton',
                  background=[('active', '#005f9e')],
                  foreground=[('disabled', '#a3a3a3')])

        style.configure('TRadiobutton',
                        background='#1f1f1f',
                        foreground='#e0e0e0',
                        font=('Segoe UI', 12),
                        indicatorcolor='#007acc',
                        indicatormargin=10,
                        padding=6)
        style.map('TRadiobutton',
                  background=[('active', '#2a2a2a')],
                  foreground=[('selected', '#007acc')])

        # Update buttons to use ttk.Button for better styling
        self.browse_button.destroy()
        self.browse_button = ttk.Button(self.log_path_frame, text="Browse", command=self.browse_log_file, style='TButton')
        self.browse_button.pack(side="left", padx=10, pady=10)

        self.run_button.destroy()
        self.run_button = ttk.Button(self.log_path_frame, text="Run Script", command=self.run_script, style='TButton')
        self.run_button.pack(side="left", padx=10, pady=10)

        # Update radio buttons to use ttk.Radiobutton
        for child in self.script_frame.winfo_children():
            child.destroy()

        col_count = 2
        row = 0
        col = 0
        # Define desired priority order
        priority_order = [
            "Analyzer_pattern/analyzer_pattern.py",
            "Analyzer_Cluster/analyzer_cluster.py",
            "Analyzer_tokens/analyzer_tokens.py",
            "User_Event_Count/user_event_score.py",
            "Log_Event_Insight/Log_Event_Insight.py",
            "Analyze_ML_kmeans/main.py",
            "Analyzer_ML_regress/main.py",
            "ML_Isolation_Forest/main.py"
        ]
        
        # Create a sorted list of (name, script) tuples based on priority
        sorted_scripts = []
        for script_name in priority_order:
            for name, script in self.scripts.items():
                if script == script_name:
                    sorted_scripts.append((name, script))
                    break
        # Add any scripts not in priority_order at the end
        for name, script in self.scripts.items():
            if script not in priority_order:
                sorted_scripts.append((name, script))
        # Create radio buttons in sorted order
        for idx, (name, script) in enumerate(sorted_scripts):
            rb = ttk.Radiobutton(self.script_frame, text=name, variable=self.selected_script, value=script, style='TRadiobutton')
            rb.grid(row=row, column=col, sticky="w", padx=20, pady=8)
            col += 1
            if col >= col_count:
                col = 0
                row += 1

    def browse_log_file(self):
        file_path = filedialog.askopenfilename(
            title="Select odoo.log file",
            filetypes=[("Log files", "*.log"), ("All files", "*.*")]
        )
        if file_path:
            self.log_path_var.set(file_path)
            # Add to recent files list (not implemented)

    def run_script(self):
        script = self.selected_script.get()
        log_path = self.log_path_var.get()
        if not log_path:
            messagebox.showwarning("Warning", "Please select a log file path.")
            return

        self.output_text.delete(1.0, tk.END)
        self.output_text.insert(tk.END, f"Running {script} on log file: {log_path}\n")
        self.status_var.set("Running script...")
        threading.Thread(target=self.execute_script, args=(script, log_path), daemon=True).start()

    def execute_script(self, script, log_path):
        import os
        try:
            if getattr(sys, 'frozen', False):
                base_dir = sys._MEIPASS
            else:
                base_dir = os.path.dirname(os.path.abspath(__file__))
            base_dir = os.path.join(base_dir, "log_analyser")
            script_path = os.path.join(base_dir, script)
            script_path = script_path.replace("\\", "/")

            # For ML Regress Main, capture the plot image path and display in GUI
            if script == "Analyzer_ML_regress/main.py":
                import tempfile
                import shutil
                import matplotlib.pyplot as plt

                temp_dir = tempfile.mkdtemp()
                process = subprocess.Popen(
                    ["python", script_path, log_path, "--save-images", temp_dir],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    env=os.environ
                )
                for line in process.stdout:
                    self.output_text.insert(tk.END, line)
                    self.output_text.see(tk.END)
                process.wait()
                self.status_var.set(f"{script} finished with exit code {process.returncode}")
                self.progress_var.set(100)

                # Display the saved plot image in a new window
                from PIL import Image, ImageTk
                import os

                image_path = os.path.join(temp_dir, "Analyzer_ML_regress_model.png")
                if os.path.exists(image_path):
                    top = tk.Toplevel(self)
                    top.title("ML Regression Model Visualization")
                    img = Image.open(image_path)
                    photo = ImageTk.PhotoImage(img)
                    label = tk.Label(top, image=photo)
                    label.image = photo
                    label.pack()
                else:
                    messagebox.showwarning("Warning", "Visualization image not found.")
                shutil.rmtree(temp_dir)
            else:
                process = subprocess.Popen(
                    ["python", script_path, log_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    env=os.environ
                )
                for line in process.stdout:
                    self.output_text.insert(tk.END, line)
                    self.output_text.see(tk.END)
                process.wait()
                self.status_var.set(f"{script} finished with exit code {process.returncode}")
                self.progress_var.set(100)

                # Show explanation message after completion in output text
                explanation = self.script_descriptions.get(script, "No description available for this script.")
                explanation_text = f"\n\nScript explanation:\n- {explanation}\n"
                self.output_text.insert(tk.END, explanation_text)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to run {script}:\n{e}")
            self.status_var.set("Error occurred")

if __name__ == "__main__":
    app = LogAnalyzerRunner()
    app.mainloop()
