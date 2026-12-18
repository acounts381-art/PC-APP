import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import os
import subprocess
import webbrowser
import json

CONFIG_FILE = "launcher_config.json"

class PortableLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("My Portable PC Launcher")
        self.root.geometry("820x520")
        self.root.configure(bg="#1c1f26")
        self.root.resizable(False, False)

        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.default_folder = os.path.join(self.base_dir, "My_USB_Files")
        if not os.path.exists(self.default_folder):
            os.makedirs(self.default_folder)

        self.items = self.load_items()
        self.setup_ui()

    def load_items(self):
        if os.path.exists(CONFIG_FILE):
            with open(CONFIG_FILE, "r") as f:
                return json.load(f)
        return [
            {"name": "My Folder", "type": "folder", "path": self.default_folder, "icon": "📁", "color": "#f5c242"},
            {"name": "Google Chrome", "type": "app", "path": "chrome", "icon": "🌐", "color": "#4285F4"},
            {"name": "MS Office", "type": "app", "path": "office", "icon": "📊", "color": "#eb3c00"}
        ]

    def save_items(self):
        with open(CONFIG_FILE, "w") as f:
            json.dump(self.items, f, indent=4)

    def setup_ui(self):
        # Search Bar
        search_frame = tk.Frame(self.root, bg="#282c37", height=40)
        search_frame.pack(fill="x", padx=25, pady=(20, 15))
        
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *args: self.render_grid())
        search_entry = tk.Entry(
            search_frame, textvariable=self.search_var, bg="#282c37", fg="white",
            insertbackground="white", font=("Segoe UI", 11), bd=0
        )
        search_entry.pack(fill="both", expand=True, padx=12, pady=8)

        # Header & Action Buttons
        header_frame = tk.Frame(self.root, bg="#1c1f26")
        header_frame.pack(fill="x", padx=25, pady=(0, 20))

        title_lbl = tk.Label(
            header_frame, text="My files, folders, and websites",
            bg="#1c1f26", fg="white", font=("Segoe UI", 13, "bold")
        )
        title_lbl.pack(side="left")

        btn_style = {"font": ("Segoe UI", 9, "bold"), "bd": 0, "padx": 12, "pady": 6, "cursor": "hand2"}
        
        tk.Button(header_frame, text="Add a website", bg="#2d323e", fg="white",
                  command=self.add_website, **btn_style).pack(side="right", padx=(6, 0))
        tk.Button(header_frame, text="Add a folder", bg="#2d323e", fg="white",
                  command=self.add_folder, **btn_style).pack(side="right", padx=(6, 0))
        tk.Button(header_frame, text="Add a file", bg="#3b82f6", fg="white",
                  command=self.add_file, **btn_style).pack(side="right")

        # Icons Grid
        self.grid_frame = tk.Frame(self.root, bg="#1c1f26")
        self.grid_frame.pack(fill="both", expand=True, padx=25)
        self.render_grid()

    def render_grid(self):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        query = self.search_var.get().lower()
        filtered = [item for item in self.items if query in item["name"].lower()]

        row, col = 0, 0
        for item in filtered:
            card = tk.Frame(self.grid_frame, bg="#1c1f26", width=110, height=110, cursor="hand2")
            card.grid(row=row, column=col, padx=12, pady=12)
            card.pack_propagate(False)

            icon_lbl = tk.Label(card, text=item["icon"], bg="#1c1f26", fg=item["color"], font=("Segoe UI Emoji", 32))
            icon_lbl.pack(pady=(10, 4))

            name_lbl = tk.Label(card, text=item["name"], bg="#1c1f26", fg="#e2e8f0", font=("Segoe UI", 9), wraplength=100)
            name_lbl.pack()

            for w in (card, icon_lbl, name_lbl):
                w.bind("<Button-1>", lambda e, i=item: self.launch_item(i))

            col += 1
            if col > 5:
                col = 0
                row += 1

    def launch_item(self, item):
        path = item["path"]
        try:
            if path == "chrome":
                chrome_paths = [
                    os.path.join(self.base_dir, "GoogleChromePortable", "GoogleChromePortable.exe"),
                    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
                ]
                for p in chrome_paths:
                    if os.path.exists(p):
                        subprocess.Popen([p])
                        return
                webbrowser.open("https://google.com")
            elif path == "office":
                office_paths = [
                    r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
                    r"C:\Program Files (x86)\Microsoft Office\root\Office16\WINWORD.EXE"
                ]
                for p in office_paths:
                    if os.path.exists(p):
                        subprocess.Popen([p])
                        return
                webbrowser.open("https://office.com")
            elif item["type"] == "website":
                webbrowser.open(path)
            else:
                os.startfile(path)
        except Exception as e:
            messagebox.showerror("Error", f"Could not open {item['name']}:\n{e}")

    def add_file(self):
        file_path = filedialog.askopenfilename()
        if file_path:
            name = os.path.basename(file_path)
            self.items.append({"name": name, "type": "file", "path": file_path, "icon": "📄", "color": "#94a3b8"})
            self.save_items()
            self.render_grid()

    def add_folder(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            name = os.path.basename(folder_path)
            self.items.append({"name": name, "type": "folder", "path": folder_path, "icon": "📁", "color": "#f5c242"})
            self.save_items()
            self.render_grid()

    def add_website(self):
        url = simpledialog.askstring("Add Website", "Enter Website URL (e.g., https://google.com):")
        if url:
            if not url.startswith("http"):
                url = "https://" + url
            name = simpledialog.askstring("Website Name", "Enter Display Name:") or url
            self.items.append({"name": name, "type": "website", "path": url, "icon": "🌍", "color": "#38bdf8"})
            self.save_items()
            self.render_grid()

if __name__ == "__main__":
    root = tk.Tk()
    app = PortableLauncher(root)
    root.mainloop()
