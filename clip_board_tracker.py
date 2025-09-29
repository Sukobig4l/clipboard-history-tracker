import pyperclip
import time
import os
import atexit
import json
import tkinter as tk
import customtkinter as ctk
import threading

history_file="./clip_history/clip_history.json"

# ---------------- Delete history on shutdown ---------------- #
def delete_history():
    try:
        os.remove(history_file)
        print("Clipboard history deleted.")
    except FileNotFoundError:
        pass

atexit.register(delete_history)


# ---------------- Clipboard Tracker ---------------- #
def track_clipboard(history_file="./clip_history/clip_history.json", max_items=20):
 
    clip_history = []

    # Checks if folder exist
    folder = os.path.dirname(history_file)
    if folder:
        os.makedirs(folder, exist_ok=True)

    # Load history from file if it exists
    if os.path.exists(history_file):
        with open(history_file, "r") as f:
            try:
                clip_history = json.load(f)
            except json.JSONDecodeError:
                clip_history = []
    else:
        clip_history = []

    # Trim copied texts on startup
    if len(clip_history) > max_items:
        clip_history = clip_history[:max_items]

    last_clip = pyperclip.paste()

   
    while True:
        current_clip = pyperclip.paste()

        if current_clip.strip() and current_clip != last_clip:
            print("Clipboard content changed to:", current_clip)
            clip_history.insert(0, current_clip.strip())

            # Enforce size limit
            if len(clip_history) > max_items:
                clip_history = clip_history[:max_items]

            last_clip = current_clip

            # Save updated history
            with open(history_file, "w") as f:
                json.dump(clip_history, f, indent=4)

        time.sleep(0.5)


# ---------------- GUI Viewer ---------------- #
def start_gui(history_file="./clip_history/clip_history.json"):
    """Start a GUI to display clipboard history from JSON."""

    def load_history():
        if os.path.exists(history_file):
            with open(history_file, "r") as f:
                try:
                    return json.load(f)
                except json.JSONDecodeError:
                    return []
        return []

    def update_list():
        # Clear previous widgets
        for widget in scrollable_frame.winfo_children():
            widget.destroy()

        data = load_history()
        for item in data[:50]:
            lbl = ctk.CTkLabel(scrollable_frame, text=item, wraplength=scrollable_frame.winfo_width()-20, justify="left")
            lbl.pack(fill="x", padx=5, pady=(5,0))
            
            # Bind click event
            lbl.bind("<Button-1>", lambda e, t=item: copy_to_clipboard(e, t))
            
            # Separator for good visualization
            sep = ctk.CTkFrame(scrollable_frame, height=4, fg_color="gray")
            sep.pack(fill="x", padx=5, pady=(2,5))
            
        root.after(2000, update_list)

    def copy_to_clipboard(event, text):
        pyperclip.copy(text)
        print("Copied to clipboard:", text)

    # ---------------- UI ---------------- #
    ctk.set_appearance_mode("system") 
    ctk.set_default_color_theme("dark-blue")  

    root = ctk.CTk()
    root.title("Clipboard History Tracker")
    root.geometry("280x380")
    root.resizable(False, False)

    # Top frame for description and instruction
    top_frame = ctk.CTkFrame(root, height=50)
    top_frame.pack(side="top", fill="x")
    title_label = ctk.CTkLabel(top_frame, text="Clipboard History 📋", font=("Helvetica", 16))
    title_label.pack(pady=10)

    instruction_label = ctk.CTkLabel(top_frame, text="Click on any item to copy it to clipboard", font=("Helvetica", 12))
    instruction_label.pack(pady=(0,2))

    #  Clip History Content
    container = ctk.CTkScrollableFrame(root)
    container.pack(fill="both", expand=True, padx=10, pady=10)
    scrollable_frame = container

    update_list()
    root.mainloop()



if __name__ == "__main__":
    tracker_thread = threading.Thread(target=track_clipboard, daemon=True)
    tracker_thread.start()

    start_gui()