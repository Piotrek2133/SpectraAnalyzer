import tkinter as tk
from tkinter import filedialog, messagebox
from analyse import RFile
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import numpy as np
import os
import pandas as pd

class SpectraAnalyzerGUI(tk.Tk):
    def __init__(self):
        super().__init__()
        self.protocol("WM_DELETE_WINDOW", self.close_all)

        self.title("Spectra Analyzer")
        self.geometry("1000x700")
        self.configure(bg="#1f1742")
        self.style_config = {
            "bg_color": "#1f1742",
            "text_color": "white",
            "font_main": ("Calibri", 24),
            "font_sub": ("Calibri", 18),
            "font_btn": ("Arial", 12)
        }

        self.shared_data = {"rfile": None, "is_log_scale": False}

        container = tk.Frame(self, bg=self.style_config["bg_color"]) # holds all pages
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}

        # initializing all pages
        for F in (StartPage, AnalysisPage):
            frame = F(parent=container, controller=self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew") # stacking all frames in the same cell. nsew stretches pages to all directions

        self.show_frame(StartPage)

    
    def show_frame(self, page_class):
        frame = self.frames[page_class]
        frame.tkraise()
        if page_class == AnalysisPage:
            frame.update_plot_view()

    def close_all(self):
        plt.close('all')
        self.quit()
        self.destroy()


class StartPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        style = controller.style_config
        self.is_log_scale = False
        self.configure(bg=style["bg_color"])

        # Start Screen labels
        lbl = tk.Label(self, text="SpectraAnalyzer", bg=style["bg_color"], fg=style["text_color"], font=style["font_main"])
        lbl.pack(pady=8)
        left_lbl = tk.Label(self, text="Graph plotting", bg=style["bg_color"], fg=style["text_color"], font=style["font_main"])
        left_lbl.pack(pady=9)
        left_lbl.place(relx=0.25, rely = 0.20, anchor = 'center')

        right_lbl = tk.Label(self, text="Data Analysis", bg=style["bg_color"], fg=style["text_color"], font=style["font_main"])
        right_lbl.pack(pady=9)
        right_lbl.place(relx=0.75, rely = 0.20, anchor='center')
                
        # Choose file button
        self.choose_btn = tk.Button(self, text="Choose File", command=self.choose_file, width=20, height=2)
        self.style_button(self.choose_btn)
        self.choose_btn.place(relx=0.25, rely=0.40, anchor='center', x=0, y=-20)

        # Toggle log button
        self.toggle_btn = tk.Button(self, text="Logarithmic scale OFF", width=20, height=2, 
                                    bg="white", relief="raised", command=self.toggle_scale)
        self.toggle_btn.configure(fg="black", font=style["font_btn"])
        self.toggle_btn.place(relx=0.25, rely=0.50, anchor='center', x=0, y=-5)

        # Exit button
        self.exit_btn = tk.Button(self, text="Exit", command=controller.close_all, width=20, height=2)
        self.style_button(self.exit_btn)
        self.exit_btn.place(relx=0.25, rely=0.60, anchor='center', x=0, y=10)
        
        # Open analysis
        btn_analysis = tk.Button(self, text="Open Analysis Tool", command=self.open_analysis, width=20, height=2)
        self.style_button(btn_analysis)
        btn_analysis.place(relx=0.75, rely=0.40, anchor='center', x=0, y=-20)

        # Status label
        self.status_lbl = tk.Label(self, text="", bg=style["bg_color"], fg="lightgreen", font=("Arial", 10))
        self.status_lbl.pack(side="bottom", pady=20)

    def open_analysis(self):
        # ensure the current log-scale state is available to AnalysisPage
        self.controller.shared_data["is_log_scale"] = self.is_log_scale
        self.controller.show_frame(AnalysisPage)

    def style_button(self, button):
        button.configure(bg="white", fg="black", font=self.controller.style_config["font_btn"])
        button.bind("<Enter>", lambda e: button.config(bg="lightgrey"))
        button.bind("<Leave>", lambda e: button.config(bg="white"))

    def toggle_scale(self):
        self.is_log_scale = not self.is_log_scale
        if self.is_log_scale:
            self.toggle_btn.config(text="Logarithmic scale ON", bg="lightgreen", relief="sunken")
        else:
            self.toggle_btn.config(text="Logarithmic scale OFF", bg="white", relief="raised")

    def choose_file(self):
        paths = filedialog.askopenfilenames(title="Select file(s)")
        if paths:
            processors = []
            errors = []
            for p in paths:
                try:
                    rf = RFile(p)
                    rf.read_file()
                    processors.append(rf)
                except Exception as e:
                    errors.append((p, str(e)))

            if len(processors) == 1:
                self.controller.shared_data["rfile"] = processors[0]
                self.status_lbl.config(text=f"Loaded: {os.path.basename(processors[0].file_path)}")
            else:
                self.controller.shared_data["rfile"] = processors
                names = [os.path.basename(r.file_path) for r in processors]
                self.status_lbl.config(text=f"Loaded {len(processors)} files: {', '.join(names[:3])}{'...' if len(names)>3 else ''}")

            if errors:
                msg = "Some files failed to load:\n" + "\n".join([f"{os.path.basename(p)}: {err}" for p, err in errors])
                messagebox.showwarning("Partial load", msg)


class AnalysisPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        style = controller.style_config
        self.configure(bg=style["bg_color"])

        top_frame = tk.Frame(self, bg=style["bg_color"])
        top_frame.pack(side="top", fill="x", padx=10, pady=10)

        lbl = tk.Label(top_frame, text="Analysis View", font=style["font_sub"], bg=style["bg_color"], fg="white")
        lbl.pack(side="left")

        # Buttons
        btn_frame = tk.Frame(top_frame, bg=style["bg_color"])
        btn_frame.pack(side="right")

        tk.Button(btn_frame, text="Linear Plot", command=self.show_linear).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Log Plot", command=self.show_log).pack(side="left", padx=5)
        self.btn_back_home = tk.Button(btn_frame, text="Back Home", command=lambda: controller.show_frame(StartPage))
        self.btn_back_home.pack(side="left", padx=5)
        self.fig = Figure(figsize=(5, 4), dpi=100)
        self.ax = self.fig.add_subplot(111)

        content_frame = tk.Frame(self, bg=style["bg_color"])
        content_frame.pack(fill="both", expand = True, padx=10, pady=10)

        ctrl_frame = tk.Frame(content_frame, width=100, bg=style["bg_color"])
        ctrl_frame.pack(side="left", fill="y", padx=(0,10))
        ctrl_frame.pack_propagate(False)

        # keep references so we can disable/enable while waiting for user clicks
        self.btn_find_maximas = tk.Button(ctrl_frame, text="Find Maximas", command=self.find_and_plot_maximas, width = 16)
        self.btn_find_maximas.pack(pady=(20,5))
        self.btn_export_maximas = tk.Button(ctrl_frame, text="Export Maximas", command=self.export_peaks, width = 16)
        self.btn_export_maximas.pack(pady=5)
        self.btn_export_plots = tk.Button(ctrl_frame, text="Export Plots", command=self.export_plots, width = 16)
        self.btn_export_plots.pack(pady=5)


        self.btn_mode_density = tk.Button(ctrl_frame, text="Mode Density", command=self.plot_mode_density, width = 16)
        self.btn_mode_density.pack(pady=5)

        self.btn_export_density = tk.Button(ctrl_frame, text="Export Mode Density", command=self.export_mode_density, width = 16)
        self.btn_export_density.pack(pady=5)
        
        tk.Label(ctrl_frame, text="Step size (nm)", font=style["font_btn"], bg=style["bg_color"], fg="white").pack(pady=(20,5))
        self.step_var = tk.DoubleVar(value=0.004)
        self.step_input = tk.Spinbox(ctrl_frame, from_=0.001, to=10.0, increment=0.001, 
                                     textvariable=self.step_var, width=10)
        self.step_input.pack()
        self.btn_resample_plot = tk.Button(ctrl_frame, text="Resample & Plot", command=self.run_interpolation)
        self.btn_resample_plot.pack(pady=10)
        # flag used to indicate a selection operation is in progress
        self.selection_active = False
        self.display_density = False

        plot_frame = tk.Frame(content_frame, bg = style["bg_color"])
        plot_frame.pack(side="right", fill="both", expand=True)

        self.canvas = FigureCanvasTkAgg(self.fig, master=plot_frame)
        self.canvas.draw()
        self.canvas.get_tk_widget().pack(side="top", fill="both", expand=True, padx=10, pady=10)

        self.toolbar = NavigationToolbar2Tk(self.canvas, plot_frame)
        self.toolbar.update()
        self.canvas.get_tk_widget().pack_configure(padx=10, pady=(0,10))
        self.toolbar.pack(side="top", fill="x")

        self.canvas.mpl_connect('scroll_event', self._on_scroll)
        

    def update_plot_view(self):
        if self.display_density:
            self._set_density_plot_mode(False)
        rfile = self.controller.shared_data["rfile"]
        if rfile:
            is_log = self.controller.shared_data.get("is_log_scale", False)
            if is_log:
                self.show_log()
            else:
                self.show_linear()
        else:
            self.ax.clear()
            self.ax.text(0.5, 0.5, "No File Loaded", ha='center', va='center')
            self.canvas.draw()


    def show_linear(self):
        if self.display_density:
            self._set_density_plot_mode(False)
        self.clear_maximas()
        rfile = self.controller.shared_data["rfile"]
        self.controller.shared_data["is_log_scale"] = False
        self.ax.clear()
        if rfile:
            if isinstance(rfile, (list, tuple)):
                for i, rf in enumerate(rfile):
                    color = f"C{(i)%10}"
                    rf.plot_linear(ax=self.ax, clear=False, color=color, label=rf.file_name)
                self.ax.set_title("Multiple plots")
                self.ax.legend()
            else:
                rfile.plot_linear(ax=self.ax)
        self.canvas.draw()


    def show_log(self):
        if self.display_density:
            self._set_density_plot_mode(False)
        self.clear_maximas()
        rfile = self.controller.shared_data["rfile"]
        self.controller.shared_data["is_log_scale"] = True
        self.ax.clear()
        if rfile:
            if isinstance(rfile, (list, tuple)):
                for i, rf in enumerate(rfile):
                    color = f"C{(i)%10}"
                    rf.plot_logarithmic(ax=self.ax, clear=False, color=color, label=rf.file_name)
                self.ax.set_title("Multiple plots")
                self.ax.legend()
            else:
                rfile.plot_logarithmic(ax=self.ax)
        self.canvas.draw()


    def find_and_plot_maximas(self):
        rfile = self.controller.shared_data["rfile"]
        # reds = plt.cm.Reds(np.linspace(0.3, 1, 10))
        if not rfile:
            return -1

        # avoid re-entry: if a selection is active, inform the user
        if getattr(self, 'selection_active', False):
            messagebox.showinfo("Busy", "A selection is already in progress.")
            return -1

        # mark selection active and disable controls
        self._set_selection_mode(True)
        try:
            self.clear_maximas()
            # Prompt user to select two points; handle cancellation or incomplete input
            self.ax.set_title("Click two points to select peak search range")
            self.canvas.draw()
            pts = self.ax.figure.ginput(2, timeout=-1)
            # ginput may return fewer points if the user cancels/closes the window
            if not pts or len(pts) < 2:
                messagebox.showinfo("Selection cancelled", "Peak search range selection cancelled or incomplete.")
                try:
                    self.canvas.draw_idle()
                except Exception:
                    pass
                return -1
            wmin, wmax = sorted([pts[0][0], pts[1][0]])

            self.ax.set_title("Click to select peak threshold (y-value)")
            self.canvas.draw()
            threshold_pt = self.ax.figure.ginput(1, timeout=-1)
            if not threshold_pt or len(threshold_pt) < 1:
                messagebox.showinfo("Selection cancelled", "Threshold selection cancelled.")
                try:
                    self.canvas.draw_idle()
                except Exception:
                    pass
                return -1
            threshold = threshold_pt[0][1]

            if isinstance(rfile, (list, tuple)):
                self.peak_scatter = []
                for i, rf in enumerate(rfile):
                    rf.find_maximas(wmin=wmin, wmax=wmax, threshold=threshold)
                    if getattr(rf, "peak_wavelengths", None) is None:
                        continue
                    
                    sc = self.ax.scatter(rf.peak_wavelengths, rf.peak_values_log if self.controller.shared_data["is_log_scale"] else rf.peak_values_linear,
                                         color='black', marker='x', s=100, label=f"Peaks {rf.file_name}")
                    self.peak_scatter.append(sc)
                # Build legend entries: replace each file's legend label with filename + spectral width
                handles, labels = self.ax.get_legend_handles_labels()
                handle_map = {lab: h for h, lab in zip(handles, labels)}
                new_handles = []
                new_labels = []
                for rf in rfile:
                    # prefer the plotted line label (rf.file_name), fallback to plain_file_name
                    key = getattr(rf, 'file_name', None) or getattr(rf, 'plain_file_name', None)
                    h = handle_map.get(key)
                    sw = getattr(rf, 'spectral_width', None)
                    if sw is None or (isinstance(sw, float) and np.isnan(sw)):
                        sw_num = 'N/A'
                    else:
                        try:
                            sw_num = f"{float(sw):.6g}"
                        except Exception:
                            sw_num = str(sw)
                    if h is not None:
                        new_handles.append(h)
                        # two-line legend label: first line = title, second line = numeric spectral width
                        new_labels.append(f"{key}\n Spectral width: {sw_num}")
                if new_handles:
                    self.ax.legend(new_handles, new_labels)
                # when multiple files are plotted, use a short, clear title
                self.ax.set_title("Maximas — Multiple plots")
            else:
                rfile.find_maximas(wmin=wmin, wmax=wmax, threshold=threshold)
                p_w = getattr(rfile, "peak_wavelengths", None)
                if p_w is not None and len(p_w) > 0:
                    self.peak_scatter = self.ax.scatter(rfile.peak_wavelengths, rfile.peak_values_log if self.controller.shared_data["is_log_scale"] else rfile.peak_values_linear,
                                                         color='black', marker='x', s=100, label='Maximas')
                    self.ax.legend()
                # show spectral width in the axes title for single file
                sw = getattr(rfile, 'spectral_width', None)
                if sw is None:
                    self.ax.set_title(f"{rfile.file_name}\nMaximas: N/A — Spectral width: N/A")
                else:
                    self.ax.set_title(f"{rfile.file_name} — Spectral width: {sw:.6g} nm")

            self.canvas.draw()
        finally:
            # always re-enable controls
            self._set_selection_mode(False)


    def peak_scatter_is_empty(self) -> bool:
        if not hasattr(self, "peak_scatter"):
            return True
        ps = self.peak_scatter
        # list/tuple: empty if no elements
        if isinstance(ps, (list, tuple)):
            return len(ps) == 0
        # single artist: common for scatter -> PathCollection supports get_offsets()
        if ps is None:
            return True
        get_offsets = getattr(ps, "get_offsets", None)
        if callable(get_offsets):
            return len(get_offsets()) == 0
        # fallback: non-empty artist object means not empty
        return False
        
    def export_plots(self):
        if getattr(self, 'selection_active', False):
            messagebox.showinfo(
                "Busy",
                "A selection is in progress. Please finish or cancel it before exporting."
            )
            return

        # export directory
        export_dir = os.path.join(os.getcwd(), "plots")

        # ensure directory exists, else create it
        try:
            os.makedirs(export_dir, exist_ok=True)
        except Exception as e:
            messagebox.showerror("Error", f"Failed to create export directory:\n{e}")
            return

        # get reference file for naming
        rfile = self.controller.shared_data.get("rfile")
        if not rfile:
            messagebox.showerror("Error", "No data loaded. Nothing to export.")
            return

        # base filename
        try:
            base_name = rfile.plain_file_name
        except AttributeError:
            base_name = "plot"

        filename = f"{base_name}_plot.png"
        export_path = os.path.join(export_dir, filename)

        # avoid overwriting existing files
        base, ext = os.path.splitext(filename)
        i = 1
        while os.path.exists(export_path):
            export_path = os.path.join(export_dir, f"{base}_{i}{ext}")
            i += 1

        # save the figure
        try:
            self.ax.figure.savefig(
                export_path,
                dpi=300,
                bbox_inches="tight"
            )
            messagebox.showinfo("Success", f"Plot exported to:\n{export_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export plot:\n{e}")

    def export_peaks(self):
        # don't start export while interactive selection is active
        if getattr(self, 'selection_active', False):
            messagebox.showinfo("Busy", "A selection is in progress. Please finish or cancel it before exporting.")
            return

        rfile = self.controller.shared_data["rfile"]
        folder_path = filedialog.askdirectory(title="Select a folder")
        if not folder_path:
            messagebox.showinfo("Export cancelled", "No folder selected. Export cancelled.")
            return
        p_s_e = self.peak_scatter_is_empty()
        if isinstance(rfile, (list, tuple)):
            if p_s_e:
                is_found = self.find_and_plot_maximas()
                if is_found == -1:
                    messagebox.showerror(f"Failed to export peaks\n")
                    return

            for i, rf in enumerate(rfile):
                try:
                    rf.peak_wavelengths
                except AttributeError:
                    is_found = self.find_and_plot_maximas()
                    if is_found == -1:
                        messagebox.showerror(f"Failed to export peaks\n")
                        return
                if rf and rf.peak_wavelengths is not None:
                    # build a safe path and if the file exists, add a numeric suffix
                    filename = f"{rf.plain_file_name}_peaks.csv"
                    export_path = os.path.join(folder_path, filename)
                    base, ext = os.path.splitext(filename)
                    i = 1
                    while os.path.exists(export_path):
                        export_path = os.path.join(folder_path, f"{base}_{i}{ext}")
                        i += 1

                    if export_path:
                        try:
                            peak_data = {
                                'wavelength': rf.peak_wavelengths,
                                'intensity_linear': rf.peak_values_linear,
                                'intensity_logarithmic': rf.peak_values_log
                            }
                            df_peaks = pd.DataFrame(peak_data)
                            # compute numeric spectral width (NaN if missing)
                            sw = getattr(rf, 'spectral_width', None)
                            try:
                                sw_value = float(sw) if sw is not None else float('nan')
                            except Exception:
                                sw_value = float('nan')
                            # write a small header block (title, blank line, spectral width),
                            # then write the peaks table so spectral width appears on the 3rd row
                            try:
                                sw_str = 'N/A' if (sw_value is None or (isinstance(sw_value, float) and np.isnan(sw_value))) else f"{sw_value}"
                                # write header: first line is plain file name, third line contains spectral width
                                with open(export_path, 'w', newline='', encoding='utf-8') as f:
                                    f.write(f"{rf.plain_file_name}\n")
                                    f.write("\n")
                                    f.write(f"Spectral width: {sw_str}\n")
                                    f.write("\n")
                                    df_peaks.to_csv(f, index=False)
                                messagebox.showinfo("Success", f"Peaks exported to {export_path}")
                            except Exception as e:
                                messagebox.showerror("Error", f"Failed to export peaks:\n{e}")
                        except Exception as e:
                            messagebox.showerror("Error", f"Failed to export peaks:\n{e}")
                else:
                    messagebox.showwarning("No Peaks", "No peaks found to export. Please find maximas first.")
        else:
            if p_s_e:
                is_found = self.find_and_plot_maximas()
                if is_found == -1:
                    messagebox.showerror(f"Failed to export peaks\n")
                    return
            try:
                rfile.peak_wavelengths
            except AttributeError:
                is_found = self.find_and_plot_maximas()
                if is_found == -1:
                    messagebox.showerror(f"Failed to export peaks\n")
                    return
            if rfile and rfile.peak_wavelengths is not None:
                filename = f"{rfile.plain_file_name}_peaks.csv"
                export_path = os.path.join(folder_path, filename)
                base, ext = os.path.splitext(filename)
                i = 1
                while os.path.exists(export_path):
                    export_path = os.path.join(folder_path, f"{base}_{i}{ext}")
                    i += 1

                if export_path:
                    try:
                        peak_data = {
                            'wavelength': rfile.peak_wavelengths,
                            'intensity_linear': rfile.peak_values_linear,
                            'intensity_logarithmic': rfile.peak_values_log
                        }
                        df_peaks = pd.DataFrame(peak_data)
                        sw = getattr(rfile, 'spectral_width', None)
                        try:
                            sw_value = float(sw) if sw is not None else float('nan')
                        except Exception:
                            sw_value = float('nan')
                        # write a small header block (title, blank line, spectral width),
                        # then write the peaks table so spectral width appears on the 3rd row
                        try:
                            sw_str = 'N/A' if (sw_value is None or (isinstance(sw_value, float) and np.isnan(sw_value))) else f"{sw_value}"
                            with open(export_path, 'w', newline='', encoding='utf-8') as f:
                                f.write(f"{rfile.plain_file_name}\n")
                                f.write("\n")
                                f.write(f"Spectral width: {sw_str}\n")
                                f.write("\n")
                                df_peaks.to_csv(f, index=False)
                            messagebox.showinfo("Success", f"Peaks exported to {export_path}")
                        except Exception as e:
                            messagebox.showerror("Error", f"Failed to export peaks:\n{e}")
                    except Exception as e:
                        messagebox.showerror("Error", f"Failed to export peaks:\n{e}")
            else:
                messagebox.showwarning("No Peaks", "No peaks found to export. Please find maximas first.")


    def clear_maximas(self):
        ps = getattr(self, "peak_scatter", None)
        if not ps:
            return

        def _try_remove(artist):
            remover = getattr(artist, "remove", None)
            if callable(remover):
                try:
                    remover()
                    return True
                except Exception:
                    pass
            try:
                self.ax.collections.remove(artist)
                return True
            except ValueError:
                return False
            except Exception:
                return False

        if isinstance(ps, (list, tuple)):
            for a in ps:
                _try_remove(a)
            self.peak_scatter = []
        else:
            _try_remove(ps)
            self.peak_scatter = None

        # update display
        try:
            self.canvas.draw_idle()
        except Exception:
            pass

    def run_interpolation(self):
            rfile = self.controller.shared_data["rfile"]

            if not rfile:
                messagebox.showwarning("No Data", "Please load a file first.")
                return
            folder_path = filedialog.askdirectory(title="Select a folder")
            if not folder_path:
                messagebox.showinfo("Export cancelled", "No folder selected. Export cancelled.")
                return
            
            try:
                step = float(self.step_input.get())

                if isinstance(rfile, (list, tuple)):
                    for rf in rfile:
                        rf.interpolation(step, folder_path)
                else:
                    rfile.interpolation(step, folder_path)
                
                self.clear_maximas()
                self.update_plot_view()
                print(f"Resampled with step: {step} nm")
            
            except ValueError:
                messagebox.showerror("Error", "Invalid step size. Please enter a number.")
            except Exception as e:
                messagebox.showerror("Error", f"Interpolation failed: {e}")

                
    def _set_selection_mode(self, active: bool):
        """Enable/disable controls during interactive selection."""
        self.selection_active = bool(active)
        state = tk.DISABLED if active else tk.NORMAL
        for btn_name in ("btn_find_maximas", "btn_export_maximas", "btn_export_plots", "btn_back_home", "btn_mode_density", "btn_resample_plot"):
            btn = getattr(self, btn_name, None)
            if btn is not None:
                try:
                    btn.config(state=state)
                except Exception:
                    pass


    def _set_density_plot_mode(self, active: bool):
        """Enable/disable controls during interactive selection."""
        self.display_density = bool(active)
        state = tk.DISABLED if active else tk.NORMAL
        for btn_name in ("btn_find_maximas", "btn_back_home", "btn_mode_density", "btn_resample_plot"):
            btn = getattr(self, btn_name, None)
            if btn is not None:
                try:
                    btn.config(state=state)
                except Exception:
                    pass


    def plot_mode_density(self):
        rfile = self.controller.shared_data["rfile"]
        # Ensure peaks are available
        if isinstance(rfile, (list, tuple)):
            if not any(hasattr(rf, "peak_wavelengths") for rf in rfile):
                messagebox.showwarning("No Peaks", "No peaks found in one or more files. Please find maximas first.")
                return
        else:
            if not hasattr(rfile, "peak_wavelengths"):
                messagebox.showwarning("No Peaks", "No peaks found. Please find maximas first.")
                return
            
        # Enter mode density plotting mode
        self._set_density_plot_mode(True)

        # Prompt for step size
        dialog = tk.Toplevel(self)
        dialog.title("Mode Density Settings")
        dialog.geometry("300x150")
        dialog.transient(self)
        dialog.grab_set()
        tk.Label(dialog, text="Step Δλ [nm]:").pack(pady=5)

        step_var = tk.DoubleVar(value=0.5)
        step_entry = tk.Entry(dialog, textvariable=step_var, width=10)
        step_entry.pack()
        step_entry.focus_set()

        def validate_and_plot():
            # Validate step size
            try:
                step = step_var.get()
                if step <= 0:
                    raise ValueError
            except Exception:
                messagebox.showerror("Invalid Input", "Please enter a valid positive number for step Δλ.")
                return
            
            dialog.destroy()
            self.ax.clear()

            # Plot mode density for each file selected
            if isinstance(rfile, (list, tuple)):
                files = rfile if isinstance(rfile, (list, tuple)) else [rfile]
                handles = []
                labels = []
                for i, rf in enumerate(files):
                    offset = i * 0.02  # Vertical offset for clarity
                    wmin = rf.peak_range_min
                    wmax = rf.peak_range_max

                    bin_centers, counts = rf.compute_mode_density(wmin=wmin, 
                                                                wmax=wmax, 
                                                                step=step)
                    line, = self.ax.step(bin_centers, counts + offset, where="mid")
                    sw = getattr(rf, 'spectral_width', None)

                    # Build legend label with spectral width
                    if sw is None or (isinstance(sw, float) and np.isnan(sw)):
                        sw_txt = 'N/A'
                    else:
                        try:
                            sw_txt = f"{float(sw):.6g}"
                        except Exception:
                            sw_txt = str(sw)
                    label = f"{rf.file_name}\n (Spectral width: {sw_txt})"
                    handles.append(line)
                    labels.append(label)
                
                # Set labels and title
                self.ax.set_xlabel("Wavelength [nm]")
                self.ax.set_ylabel("Mode Density [counts] (offset for clarity)")
                self.ax.set_title("Mode Density Plot")
                self.ax.grid(True)

                if handles:
                    self.ax.legend(handles, labels)
                if len(files)==1:
                    self.ax.set_title(f"Mode Density")
                else:
                    self.ax.set_title("Mode Density — Multiple plots")
                max_count = max(max(counts) for rf in files for counts in [rf.compute_mode_density(wmin=rf.peak_range_min, wmax=rf.peak_range_max, step=step)[1]])
                self.ax.set_yticks(range(0, max_count + 1))

                self.canvas.draw()
                
            # Single file case
            else:
                wmin = rfile.peak_range_min
                wmax = rfile.peak_range_max

                bin_centers, counts = rfile.compute_mode_density(wmin=wmin, 
                                                                wmax=wmax, 
                                                                step=step)
                self.ax.step(bin_centers, counts, where="mid", label=rfile.file_name)
                self.ax.set_xlabel("Wavelength [nm]")
                self.ax.set_ylabel("Mode Density [counts]")
                self.ax.set_title(f"Mode Density")
                self.ax.grid(True)
                self.ax.legend()

                
                max_count = max(counts)
                self.ax.set_yticks(range(0, max_count + 1))


                self.canvas.draw()
        tk.Button(dialog, text="OK", width=10, command=validate_and_plot).pack(pady=15)

    def check_mode_density_plotted(self) -> bool:
        # check if mode density data is available
        rfile = self.controller.shared_data["rfile"]
        if isinstance(rfile, (list, tuple)):
            for rf in rfile:
                if not hasattr(rf, "counts") or not hasattr(rf, "bin_centers"):
                    return False
            return True

    def export_mode_density(self):
        # wait until mode density is plotted
        if self.check_mode_density_plotted() is False:
            messagebox.showwarning("Not in Mode Density Mode", "Please plot mode density first.")
            return
        # export directory
        rfile = self.controller.shared_data["rfile"]
        folder_path = filedialog.askdirectory(title="Select a folder")

        if not folder_path:
            messagebox.showinfo("Export cancelled", "No folder selected. Export cancelled.")
            return
        

        # export multiple mode density data
        if isinstance(rfile, (list, tuple)):
            for rf in rfile:
                if not hasattr(rf, "bin_centers") or not hasattr(rf, "counts"):
                    messagebox.showwarning("No Mode Density Data", f"No mode density data found for {rf.file_name}. Please plot mode density first.")
                    return
                filename = f"{rf.plain_file_name}_mode_density.csv"
                export_path = os.path.join(folder_path, filename)
                base, ext = os.path.splitext(filename)
                i = 1
                while os.path.exists(export_path):
                    export_path = os.path.join(folder_path, f"{base}_{i}{ext}")
                    i += 1

                if export_path:
                    try:
                        density_data = {
                            'bin_center_wavelength': rf.bin_centers,
                            'mode_density_counts': rf.counts
                        }
                        df_density = pd.DataFrame(density_data)
                        df_density.to_csv(export_path, index=False)
                        # write a small header block (title), then write the density table
                        
                        messagebox.showinfo("Success", f"Mode density exported to {export_path}")
                    except Exception as e:
                        messagebox.showerror("Error", f"Failed to export mode density:\n{e}")
        # export single mode density data
        else:
            filename = f"{rfile.plain_file_name}_mode_density.csv"
            export_path = os.path.join(folder_path, filename)
            if export_path:
                try:
                    density_data = {
                        'bin_center_wavelength': rfile.bin_centers,
                        'mode_density_counts': rfile.counts
                    }
                    df_density = pd.DataFrame(density_data)
                    df_density.to_csv(export_path, index=False)
                    # write a small header block (title), then write the density table
                    
                    messagebox.showinfo("Success", f"Mode density exported to {export_path}")
                except Exception as e:
                    messagebox.showerror("Error", f"Failed to export mode density:\n{e}")
            
        
    def _on_scroll(self, event):
        """Zoom in/out around the mouse pointer for the embedded axes."""
        ax = event.inaxes
        if ax is None or ax is not self.ax:
            return

        # base scale -- zoom in/out step
        base_scale = 1.1
        # determine direction
        if event.button == 'up' or event.step > 0:
            # zoom in
            scale_factor = 1 / base_scale
        else:
            # zoom out
            scale_factor = base_scale

        xdata = event.xdata
        ydata = event.ydata
        xleft, xright = ax.get_xlim()
        ybottom, ytop = ax.get_ylim()

        new_width = (xright - xleft) * scale_factor
        new_height = (ytop - ybottom) * scale_factor

        relx = (xdata - xleft) / (xright - xleft)
        rely = (ydata - ybottom) / (ytop - ybottom)

        new_xleft = xdata - new_width * relx
        new_xright = xdata + new_width * (1 - relx)
        new_ybottom = ydata - new_height * rely
        new_ytop = ydata + new_height * (1 - rely)

        ax.set_xlim(new_xleft, new_xright)
        ax.set_ylim(new_ybottom, new_ytop)
        self.canvas.draw_idle()

            
if __name__ == "__main__":
    app = SpectraAnalyzerGUI()
    app.mainloop()
