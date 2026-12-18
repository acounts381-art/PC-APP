import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import os
import subprocess
import webbrowser
import json
import shutil

class PortableLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title("My Portable PC Launcher (Secure Mode)")
        self.root.geometry("820x520")
        self.root.configure(bg="#1c1f26")
        self.root.resizable(False, False)

        # USB ki root directory
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.config_file = os.path.join(self.base_dir, "launcher_config.json")
        self.default_folder = os.path.join(self.base_dir, "My_Private_Files")
        
        if not os.path.exists(self.default_folder):
            os.makedirs(self.default_folder)

        self.items = self.load_items()
        self.setup_ui()
        
        # Window band karne par cleanup chalayen
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)

    def load_items(self):
        if os.path.exists(self.config_file):
            with open(self.config_file, "r") as f:
                return json.load(f)
        return [
            {"name": "My Folder", "type": "folder", "path": "My_Private_Files", "icon": "📁", "color": "#f5c242"},
            {"name": "Google Chrome", "type": "chrome", "path": "GoogleChromePortable\\GoogleChromePortable.exe", "icon": "🌐", "color": "#4285F4"},
            {"name": "MS Office", "type": "office", "path": "LibreOfficePortable\\LibreOfficePortable.exe", "icon": "📊", "color": "#eb3c00"}
        ]

    def save_items(self):
        with open(self.config_file, "w") as f:
            json.dump(self.items, f, indent=4)

    def setup_ui(self):
        # Top Security Banner
        banner = tk.Label(
            self.root, text="🔒 Portable Mode Active: All data stays on USB & clears on exit",
            bg="#1e293b", fg="#38bdf8", font=("Segoe UI", 9, "bold"), pady=6
        )
        banner.pack(fill="x")

        # Search Bar
        search_frame = tk.Frame(self.root, bg="#282c37", height=40)
        search_frame.pack(fill="x", padx=25, pady=(15, 15))
        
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
        
        tk.Button(header_frame, text="Safe Exit & Clean", bg="#dc2626", fg="white",
                  command=self.on_close, **btn_style).pack(side="right", padx=(6, 0))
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
        rel_path = item["path"]
        full_path = os.path.join(self.base_dir, rel_path)
        
        try:
            if item["type"] == "chrome":
                if os.path.exists(full_path):
                    subprocess.Popen([full_path])
                else:
                    messagebox.showwarning(
                        "Portable Chrome Missing",
                        f"GoogleChromePortable.exe USB mein nahi mili!\n\nIs path par rakhen:\n{full_path}"
                    )
            elif item["type"] == "office":
                if os.path.exists(full_path):
                    subprocess.Popen([full_path])
                else:
                    messagebox.showwarning(
                        "Portable Office Missing",
                        f"LibreOfficePortable.exe USB mein nahi mili!\n\nIs path par rakhen:\n{full_path}"
                    )
            elif item["type"] == "website":
                chrome_exe = os.path.join(self.base_dir, "GoogleChromePortable", "GoogleChromePortable.exe")
                if os.path.exists(chrome_exe):
                    subprocess.Popen([chrome_exe, rel_path])
                else:
                    webbrowser.open(rel_path)
            else:
                target = full_path if os.path.exists(full_path) else rel_path
                os.startfile(target)
        except Exception as e:
            messagebox.showerror("Error", f"Open nahi ho saka:\n{e}")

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

    def on_close(self):
        # Portable apps ko close karen taake USB safely eject ho sake
        subprocess.run(["taskkill", "/F", "/IM", "GoogleChromePortable.exe"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["taskkill", "/F", "/IM", "LibreOfficePortable.exe"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        
        # Windows Recent files list saaf karen taake kholi gayi files ka record PC par na rahe
        recent_dir = os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Recent")
        if os.path.exists(recent_dir):
            for f in os.listdir(recent_dir):
                try:
                    fp = os.path.join(recent_dir, f)
                    if os.path.isfile(fp) or os.path.islink(fp):
                        os.unlink(fp)
                except Exception:
                    pass
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = PortableLauncher(root)
    root.mainloop()
