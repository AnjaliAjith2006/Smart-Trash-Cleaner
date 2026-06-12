import os
import time
import hashlib
import shutil
import tkinter as tk
from tkinter import filedialog, messagebox



files_to_delete = []
trash_folder = os.path.join(os.getcwd(), ".trash")

if not os.path.exists(trash_folder):
    os.makedirs(trash_folder)


def select_folder():
    folder = filedialog.askdirectory()
    path_entry.delete(0, tk.END)
    path_entry.insert(0, folder)


def get_file_hash(filepath):
    hasher = hashlib.md5()
    try:
        with open(filepath, 'rb') as f:
            while chunk := f.read(4096):
                hasher.update(chunk)
        return hasher.hexdigest()
    except:
        return None


def scan_files():
    folder = path_entry.get()

    try:
        days = int(days_entry.get())
    except ValueError:
        messagebox.showerror("Error", "Enter a valid number for days")
        return

    if not folder or not os.path.exists(folder):
        messagebox.showerror("Error", "Select a valid folder")
        return

    now = time.time()
    old_files, duplicates = [], []
    hashes = {}

    for file in os.listdir(folder):
        path = os.path.join(folder, file)

        if os.path.isfile(path):

            if (now - os.path.getmtime(path)) > days * 86400:
                old_files.append(path)

            h = get_file_hash(path)

            if h:
                if h in hashes:
                    duplicates.append(path)
                else:
                    hashes[h] = path

    global files_to_delete
    files_to_delete = list(set(old_files + duplicates))

    result_box.delete("1.0", tk.END)
    result_box.insert(tk.END, f"--- SCAN COMPLETE ---\n\n")
    result_box.insert(tk.END, f"Found {len(old_files)} old files.\n")
    result_box.insert(tk.END, f"Found {len(duplicates)} duplicate files.\n")
    result_box.insert(
        tk.END,
        f"\nTotal unique files flagged: {len(files_to_delete)}"
    )


def delete_files():
    if not files_to_delete:
        messagebox.showwarning("Warning", "Nothing to delete!")
        return

    for file in files_to_delete:
        try:
            shutil.move(file, trash_folder)
        except:
            pass

    messagebox.showinfo("Done", "Moved to Trash")


def undo_delete():
    target_folder = path_entry.get()

    if not target_folder:
        messagebox.showerror(
            "Error",
            "No target folder specified to restore to."
        )
        return

    for file in os.listdir(trash_folder):
        try:
            shutil.move(
                os.path.join(trash_folder, file),
                target_folder
            )
        except:
            pass

    messagebox.showinfo("Undo", "Restored")


# ---------- GUI ----------

root = tk.Tk()
root.geometry("700x650")
root.title("Smart Trash Cleaner")

root.configure(bg="#21252b")

# Colors

BG_COLOR = "#21252b"
CARD_COLOR = "#2d333b"
ACCENT_BLUE = "#3eafc8"
ACCENT_RED = "#9e2a2b"
ACCENT_GREEN = "#387d44"
TEXT_COLOR = "#abb2bf"

# Title

title = tk.Label(
    root,
    text="Smart Trash Cleaner",
    font=("Segoe UI Light", 32),
    bg=BG_COLOR,
    fg="#56b6c2"
)

title.pack(pady=(40, 20))

# Path Selection

input_frame = tk.Frame(root, bg=BG_COLOR)
input_frame.pack(pady=10)

path_entry = tk.Entry(
    input_frame,
    width=35,
    font=("Segoe UI", 12),
    bg="#1b1d23",
    fg="white",
    insertbackground="white",
    relief="flat",
    highlightthickness=1,
    highlightbackground="#3e4451"
)

path_entry.grid(row=0, column=0, padx=10, ipady=8)

browse_btn = tk.Button(
    input_frame,
    text="📁 Browse",
    command=select_folder,
    bg="#2c3e50",
    fg="white",
    font=("Segoe UI", 10, "bold"),
    activebackground=ACCENT_BLUE,
    relief="flat",
    padx=15,
    pady=5
)

browse_btn.grid(row=0, column=1)

# Days Setting

days_label = tk.Label(
    root,
    text="Delete files older than (days)",
    bg=BG_COLOR,
    fg=TEXT_COLOR,
    font=("Segoe UI", 10)
)

days_label.pack(pady=(10, 5))

days_entry = tk.Entry(
    root,
    width=15,
    font=("Segoe UI", 14),
    justify="center",
    bg="#1b1d23",
    fg=ACCENT_BLUE,
    relief="flat",
    highlightthickness=1,
    highlightbackground="#3e4451"
)

days_entry.insert(0, "30")
days_entry.pack(pady=5, ipady=5)

# Buttons Frame

btn_frame = tk.Frame(root, bg=BG_COLOR)
btn_frame.pack(pady=30)


def create_styled_button(parent, text, color, cmd):
    return tk.Button(
        parent,
        text=text,
        command=cmd,
        bg=color,
        fg="white",
        font=("Segoe UI", 11, "bold"),
        width=12,
        relief="flat",
        activebackground="white",
        cursor="hand2"
    )


scan_btn = create_styled_button(
    btn_frame,
    "Scan",
    "#282c34",
    scan_files
)

scan_btn.config(
    highlightthickness=2,
    highlightbackground=ACCENT_BLUE
)

scan_btn.grid(row=0, column=0, padx=10)

delete_btn = create_styled_button(
    btn_frame,
    "🗑 Delete",
    ACCENT_RED,
    delete_files
)

delete_btn.grid(row=0, column=1, padx=10)

undo_btn = create_styled_button(
    btn_frame,
    "Undo",
    ACCENT_GREEN,
    undo_delete
)

undo_btn.grid(row=0, column=2, padx=10)

# Result Box

result_box = tk.Text(
    root,
    height=10,
    width=65,
    bg="#1b1d23",
    fg="#98c379",
    font=("Consolas", 11),
    relief="flat",
    padx=20,
    pady=20,
    highlightthickness=1,
    highlightbackground="#3e4451"
)

result_box.pack(pady=20)

result_box.insert("1.0", "Ready to scan...")

root.mainloop()