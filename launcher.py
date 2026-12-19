import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import os
import subprocess
import json

class PortableLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("My Portable PC Launcher")
        self.root.attributes("-fullscreen", True)
        self.root.configure(bg="#1c1f26")

        self.home_dir = os.path.expanduser("~")
        self.default_folder = os.path.join(self.home_dir, "My_Private_Files")
        os.makedirs(self.default_folder, exist_ok=True)
        self.config_file = os.path.join(self.home_dir, "launcher_config.json")

        self.items = self.load_items()
        self.setup_ui()

    def load_items(self):
        if os.path.exists(self.config_file):
            with open(self.config_file, "r") as f:
                return json.load(f)
        return [
            {"name": "My Folder", "type": "folder", "path": self.default_folder, "icon": "📁", "color": "#f5c242"},
            {"name": "Google Chrome", "type": "chrome", "path": "google-chrome", "icon": "🌐", "color": "#4285F4"},
            {"name": "MS Office", "type": "office", "path": "libreoffice", "icon": "📊", "color": "#eb3c00"}
        ]

    def save_items(self):
        with open(self.config_file, "w") as f:
            json.dump(self.items, f, indent=4)

    def setup_ui(self):
        # Top Security Banner
        banner = tk.Label(
            self.root,
            text="🔒 LIVE RAM SESSION: No data is saved to host PC. Shutdown/Unplug wipes everything.",
            bg="#0f172a", fg="#38bdf8", font=("Sans", 10, "bold"), pady=8
        )
        banner.pack(fill="x")

        # Main Container
        container = tk.Frame(self.root, bg="#1c1f26")
        container.pack(fill="both", expand=True, padx=60, pady=40)

        # Search Bar
        search_frame = tk.Frame(container, bg="#282c37", height=45)
        search_frame.pack(fill="x", pady=(0, 25))

        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *args: self.render_grid())
        search_entry = tk.Entry(
            search_frame, textvariable=self.search_var, bg="#282c37", fg="white",
            insertbackground="white", font=("Sans", 12), bd=0
        )
        search_entry.pack(fill="both", expand=True, padx=15, pady=10)

        # Header & Action Buttons
        header_frame = tk.Frame(container, bg="#1c1f26")
        header_frame.pack(fill="x", pady=(0, 25))

        tk.Label(
            header_frame, text="My files, folders, and websites",
            bg="#1c1f26", fg="white", font=("Sans", 15, "bold")
        ).pack(side="left")

        btn_style = {"font": ("Sans", 10, "bold"), "bd": 0, "padx": 14, "pady": 8, "cursor": "hand2"}

        tk.Button(header_frame, text="Power Off & Wipe", bg="#dc2626", fg="white",
                  command=self.power_off, **btn_style).pack(side="right", padx=(8, 0))
        tk.Button(header_frame, text="Add a website", bg="#2d323e", fg="white",
                  command=self.add_website, **btn_style).pack(side="right", padx=(8, 0))
        tk.Button(header_frame, text="Add a folder", bg="#2d323e", fg="white",
                  command=self.add_folder, **btn_style).pack(side="right", padx=(8, 0))
        tk.Button(header_frame, text="Add a file", bg="#3b82f6", fg="white",
                  command=self.add_file, **btn_style).pack(side="right")

        # Icons Grid
        self.grid_frame = tk.Frame(container, bg="#1c1f26")
        self.grid_frame.pack(fill="both", expand=True)
        self.render_grid()

    def render_grid(self):
        for widget in self.grid_frame.winfo_children():
            widget.destroy()

        query = self.search_var.get().lower()
        filtered = [item for item in self.items if query in item["name"].lower()]

        row, col = 0, 0
        for item in filtered:
            card = tk.Frame(self.grid_frame, bg="#252932", width=130, height=130, cursor="hand2")
            card.grid(row=row, column=col, padx=15, pady=15)
            card.pack_propagate(False)

            icon_lbl = tk.Label(card, text=item["icon"], bg="#252932", fg=item["color"], font=("Sans", 36))
            icon_lbl.pack(pady=(15, 6))

            name_lbl = tk.Label(card, text=item["name"], bg="#252932", fg="#e2e8f0", font=("Sans", 10, "bold"), wraplength=115)
            name_lbl.pack()

            for w in (card, icon_lbl, name_lbl):
                w.bind("<Button-1>", lambda e, i=item: self.launch_item(i))

            col += 1
            if col > 5:
                col = 0
                row += 1

    def launch_item(self, item):
        try:
            if item["type"] == "chrome":
                subprocess.Popen(["google-chrome", "--no-sandbox", "--no-first-run"])
            elif item["type"] == "office":
                subprocess.Popen(["libreoffice"])
            elif item["type"] == "folder":
                subprocess.Popen(["pcmanfm", item["path"]])
            elif item["type"] == "website":
                subprocess.Popen(["google-chrome", "--no-sandbox", item["path"]])
            else:
                subprocess.Popen(["xdg-open", item["path"]])
        except Exception as e:
            messagebox.showerror("Error", f"Launch failed:\n{e}")

    def add_file(self):
        path = filedialog.askopenfilename()
        if path:
            self.items.append({"name": os.path.basename(path), "type": "file", "path": path, "icon": "📄", "color": "#94a3b8"})
            self.save_items()
            self.render_grid()

    def add_folder(self):
        path = filedialog.askdirectory()
        if path:
            self.items.append({"name": os.path.basename(path), "type": "folder", "path": path, "icon": "📁", "color": "#f5c242"})
            self.save_items()
            self.render_grid()

    def add_website(self):
        url = simpledialog.askstring("Add Website", "Enter URL (e.g., https://google.com):")
        if url:
            if not url.startswith("http"):
                url = "https://" + url
            name = simpledialog.askstring("Name", "Display Name:") or url
            self.items.append({"name": name, "type": "website", "path": url, "icon": "🌍", "color": "#38bdf8"})
            self.save_items()
            self.render_grid()

    def power_off(self):
        if messagebox.askyesno("Power Off", "Shutdown PC and wipe all session data?"):
            os.system("sudo poweroff")

if __name__ == "__main__":
    root = tk.Tk()
    app = PortableLauncher(root)
    root.mainloop()
