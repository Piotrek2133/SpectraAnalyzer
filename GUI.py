import tkinter as tk
from tkinter import filedialog
from analyse import RFile
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

class SpectraAnalyzerGUI(tk.Tk):
    def __init__(self):
        super().__init__()

        self.title("Spectra Analyzer")
        self.geometry("1000x400")
        self.configure(bg="#1f1742")
        self.style_config = {
            "bg_color": "#1f1742",
            "text_color": "white",
            "font_main": ("Calibri", 24),
            "font_sub": ("Calibri", 18),
            "font_btn": ("Arial", 12)
        }

        container = tk.Frame(self, bg=self.style_config["bg_color"]) # holds all pages
        container.pack(side="top", fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        self.frames = {}

        # initializing all pages
        # for F in (StartPage):
        frame = StartPage(parent=container, controller=self)
        self.frames[StartPage] = frame

        frame.grid(row=0, column=0, sticky="nsew") # stacking all frames in the same cell. nsew stretches pages to all directions

        self.show_frame(StartPage)

    
    def show_frame(self, page_class):
        frame = self.frames[page_class]
        frame.tkraise()


class StartPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        style = controller.style_config
        self.is_log_scale = False
        self.configure(bg=style["bg_color"])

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

        # Toggle Scale Button
        self.toggle_btn = tk.Button(self, text="Logarithmic scale OFF", width=20, height=2, 
                                    bg="white", relief="raised", command=self.toggle_scale)
        self.toggle_btn.configure(fg="black", font=style["font_btn"])
        self.toggle_btn.place(relx=0.25, rely=0.50, anchor='center', x=0, y=-5)

        # Exit Button
        self.exit_btn = tk.Button(self, text="Exit", command=controller.quit, width=20, height=2)
        self.style_button(self.exit_btn)
        self.exit_btn.place(relx=0.25, rely=0.60, anchor='center', x=0, y=10)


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
        file_path = filedialog.askopenfilename()
        if file_path:
            file_processor = RFile(file_path)
            file_processor.read_file()
            
            if self.is_log_scale:
                print(f"Selected file: {file_path} \nPresented in logarithmic scale")
                file_processor.plot_logarithmic()
            else:
                print(f"Selected file: {file_path}")
                file_processor.plot_linear()


if __name__ == "__main__":
    app = SpectraAnalyzerGUI()
    app.mainloop()
