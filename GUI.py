import tkinter as tk
from tkinter import filedialog
from analyse import RFile


def choose_file():
    file_path = filedialog.askopenfilename()
    if file_path:
        print("Selected file:", file_path)
        file = RFile(file_path)
        file.read_file()
        file.plot_data()

def main():
    root = tk.Tk()
    root.title("Simple Tkinter GUI")
    root.geometry("600x400")
    root.configure(bg="lightblue")

    # Main label text
    lbl = tk.Label(root, text="SpectraAnalyzer", bg="lightblue", font=("Arial", 24))
    lbl.pack(pady=8)
    
    # Choose File button
    choose_button = tk.Button(root, text="Choose File", command=choose_file, width=20, height=2)
    choose_button.pack(pady=10)
    choose_button.place(relx=0.5, rely=0.45, anchor='center', x=0, y=-10)
    choose_button.configure(bg="white", fg="black", font=("Arial", 12))
    choose_button.bind("<Enter>", lambda e: choose_button.config(bg="lightgrey"))
    choose_button.bind("<Leave>", lambda e: choose_button.config(bg="white"))

    # Exit button
    exit_button = tk.Button(root, text="Exit", command=root.quit, width=20, height=2)
    exit_button.pack(pady=10)
    exit_button.place(relx=0.5, rely=0.55, anchor='center', x=0, y=10)
    exit_button.configure(bg="white", fg="black", font=("Arial", 12))
    exit_button.bind("<Enter>", lambda e: exit_button.config(bg="lightgrey"))
    exit_button.bind("<Leave>", lambda e: exit_button.config(bg="white"))


    root.mainloop()

if __name__ == "__main__":
    main()
