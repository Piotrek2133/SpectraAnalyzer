import tkinter as tk
from tkinter import filedialog
from analyse import RFile
#variable to define if logarythmic scale is on or not
is_on = False

def choose_file():
    file_path = filedialog.askopenfilename()
    if file_path:
        if is_on:
            print("Selected file:", file_path, " \nPresented in logarythmic scale")
            file = RFile(file_path)
            file.read_file()
            file.log_scale()
            file.plot_data()
        else:
            print("Selected file:", file_path)
            file = RFile(file_path)
            file.read_file()
            file.plot_data()

    

def main():
    root = tk.Tk()
    root.title("Simple Tkinter GUI")
    root.geometry("1000x400")
    root.configure(bg="plum1")

    # Main label text
    lbl = tk.Label(root, text="SpectraAnalyzer", bg="plum1", font=("Calibri", 24))
    lbl.pack(pady=8)
    left_lbl = tk.Label(root, text="Graph plotting", bg="plum1", font=("Calibri", 18))
    left_lbl.pack(pady=9)
    left_lbl.place(relx=0.25, rely = 0.20, anchor = 'center')

    right_lbl = tk.Label(root, text="Data Analysis", bg="plum1", font=("Calibri", 18))
    right_lbl.pack(pady=9)
    right_lbl.place(relx=0.75, rely = 0.20, anchor='center')
    #defining animation of a toggle button
    def toggle():
        global is_on
        is_on = not is_on

        if is_on:
            toggle_btn.config(
                text="Logarythimic scale ON",
                bg="lightgreen",
                relief="sunken"
        )
        else:
            toggle_btn.config(
                text="Logarythimic scale OFF",
                bg="white",
                relief="raised"
        )
    
    
    # Choose File button
    choose_button = tk.Button(root, text="Choose File", command=choose_file,  width=20, height=2)
    choose_button.pack(pady=10)
    choose_button.place(relx=0.25, rely=0.40, anchor='center', x=0, y=-20)
    choose_button.configure(bg="white", fg="black", font=("Arial", 12))
    choose_button.bind("<Enter>", lambda e: choose_button.config(bg="lightgrey"))
    choose_button.bind("<Leave>", lambda e: choose_button.config(bg="white"))


   #Button switching logarythmic scale on the graph
    toggle_btn = tk.Button(text="Logarythmic scale OFF", width=20, bg="white", relief="raised", height=2, command = toggle)
    toggle_btn.pack(pady=10)
    toggle_btn.place(relx=0.25, rely=0.50, anchor='center', x=0, y=-5)
    toggle_btn.configure(bg="white", fg="black", font=("Arial", 12))





    # Exit button
    exit_button = tk.Button(root, text="Exit", command=root.quit, width=20, height=2)
    exit_button.pack(pady=10)
    exit_button.place(relx=0.25, rely=0.60, anchor='center', x=0, y=10)
    exit_button.configure(bg="white", fg="black", font=("Arial", 12))
    exit_button.bind("<Enter>", lambda e: exit_button.config(bg="lightgrey"))
    exit_button.bind("<Leave>", lambda e: exit_button.config(bg="white"))


    root.mainloop()

if __name__ == "__main__":
    main()
