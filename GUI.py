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
    root.geometry("300x150")

    # Choose File button
    choose_button = tk.Button(root, text="Choose File", command=choose_file)
    choose_button.pack(pady=10)

    # Exit button
    exit_button = tk.Button(root, text="Exit", command=root.quit)
    exit_button.pack(pady=10)

    root.mainloop()

if __name__ == "__main__":
    main()
