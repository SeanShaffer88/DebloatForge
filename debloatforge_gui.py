#!/usr/bin/env python3
"""DebloatForge desktop UI (Tkinter, stdlib only).

Dark Mode with a Light/Dark toggle, tweaks sorted into nested
categories (Category > Risk > tweak), a progress bar for Apply and
Undo, and an Undo button for the last run. Plan first, apply second.
"""
import json
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk
import debloatforge as df

SETTINGS = Path.home() / ".debloatforge" / "settings.json"
THEMES = {
    "dark":  {"bg": "#1e1e1e", "fg": "#e6e6e6", "panel": "#252526", "accent": "#0e639c"},
    "light": {"bg": "#f3f3f3", "fg": "#1a1a1a", "panel": "#ffffff", "accent": "#0e639c"},
}

def load_theme():
    try:
        return json.loads(SETTINGS.read_text(encoding="utf-8")).get("theme", "dark")
    except Exception:
        return "dark"

def save_theme(name):
    SETTINGS.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS.write_text(json.dumps({"theme": name}), encoding="utf-8")

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DebloatForge")
        self.geometry("820x600")
        self.catalog = df.load_catalog()
        self.profiles = df.load_profiles()
        self.vars = {}
        self.theme_name = load_theme()
        top = ttk.Frame(self); top.pack(fill="x", padx=8, pady=8)
        ttk.Label(top, text="Profile:").pack(side="left")
        self.profile = tk.StringVar(value=df.DEFAULT_PROFILE)
        box = ttk.Combobox(top, textvariable=self.profile, values=list(self.profiles), state="readonly", width=12)
        box.pack(side="left", padx=4); box.bind("<<ComboboxSelected>>", lambda e: self.load_profile())
        ttk.Button(top, text="Plan (dry run)", command=self.show_plan).pack(side="left", padx=4)
        ttk.Button(top, text="Apply selected", command=self.apply).pack(side="left", padx=4)
        self.undo_btn = ttk.Button(top, text="Undo last run", command=self.undo)
        self.undo_btn.pack(side="left", padx=4)
        self.theme_btn = ttk.Button(top, text="Light mode" if self.theme_name == "dark" else "Dark mode", command=self.toggle_theme)
        self.theme_btn.pack(side="right", padx=4)
        frame = ttk.Frame(self); frame.pack(fill="both", expand=True, padx=8)
        self.canvas = tk.Canvas(frame, highlightthickness=0)
        scroll = ttk.Scrollbar(frame, orient="vertical", command=self.canvas.yview)
        self.inner = ttk.Frame(self.canvas)
        self.inner.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas.create_window((0, 0), window=self.inner, anchor="nw")
        self.canvas.configure(yscrollcommand=scroll.set)
        self.canvas.pack(side="left", fill="both", expand=True); scroll.pack(side="right", fill="y")
        bottom = ttk.Frame(self); bottom.pack(fill="x", padx=8, pady=6)
        self.progress = ttk.Progressbar(bottom, mode="determinate", maximum=100)
        self.progress.pack(side="left", fill="x", expand=True)
        self.progress_label = tk.StringVar(value="0%")
        ttk.Label(bottom, textvariable=self.progress_label, width=6).pack(side="left", padx=4)
        self.status = tk.StringVar(value="Plan is a dry run. Items marked Plan only cannot be applied.")
        ttk.Label(self, textvariable=self.status).pack(fill="x", padx=8, pady=(0, 6))
        self.load_profile()
        self.apply_theme()
        self.refresh_undo_state()

    def apply_theme(self):
        t = THEMES[self.theme_name]
        style = ttk.Style(self)
        try: style.theme_use("clam")
        except tk.TclError: pass
        self.configure(bg=t["bg"])
        self.canvas.configure(bg=t["panel"])
        for name in ("TFrame", "TLabelframe"):
            style.configure(name, background=t["bg"])
        style.configure("TLabel", background=t["bg"], foreground=t["fg"])
        style.configure("TCheckbutton", background=t["bg"], foreground=t["fg"])
        style.configure("TButton", background=t["panel"], foreground=t["fg"])
        style.configure("TLabelframe.Label", background=t["bg"], foreground=t["fg"])
        style.configure("Horizontal.TProgressbar", troughcolor=t["panel"], background=t["accent"])
        self.theme_btn.configure(text="Light mode" if self.theme_name == "dark" else "Dark mode")

    def toggle_theme(self):
        self.theme_name = "light" if self.theme_name == "dark" else "dark"
        save_theme(self.theme_name)
        self.apply_theme()

    def load_profile(self):
        for w in self.inner.winfo_children(): w.destroy()
        chosen = {t["id"] for t in df.resolve_profile(self.profile.get(), self.profiles, self.catalog)}
        risk_name = {"low": "Low risk", "medium": "Medium risk", "high": "High risk"}
        for category, risks in df.group_tweaks(self.catalog).items():
            outer = ttk.Labelframe(self.inner, text=category.capitalize())
            outer.pack(fill="x", padx=4, pady=4, anchor="w")
            for risk, tweaks in risks.items():
                ttk.Label(outer, text=risk_name.get(risk, risk)).pack(anchor="w", padx=6)
                for t in tweaks:
                    var = tk.BooleanVar(value=t["id"] in chosen); self.vars[t["id"]] = var
                    badge = " [Plan only]" if t["id"] not in df.recovery.OPERATIONS else ""
                    ttk.Checkbutton(outer, variable=var,
                        text=f"{t['name']}{badge}  -  {t['description']}").pack(anchor="w", padx=16)

    def selected(self):
        return [t for t in self.catalog if self.vars[t["id"]].get()]

    def set_progress(self, done, total, tid):
        pct = int(done * 100 / total) if total else 100
        self.progress["value"] = pct
        self.progress_label.set(f"{pct}%")
        self.status.set(f"{done}/{total}: {tid}")
        self.update_idletasks()

    def show_plan(self):
        plan = df.make_plan(self.selected())
        lines = []
        for item in plan:
            operation = item["operation"]
            if operation:
                detail = f"{operation['key']} / {operation['value']} = {operation['dword']}"
            else:
                detail = "Plan only"
            lines.append(f"{item['id']}: {detail}")
        text = "\n".join(lines) or "Nothing selected."
        win = tk.Toplevel(self); win.title("Dry run plan")
        txt = tk.Text(win, width=110, height=28); txt.insert("1.0", text); txt.pack(fill="both", expand=True)

    def refresh_undo_state(self):
        self.undo_btn.state(["!disabled"] if df.latest_undo_log() else ["disabled"])

    def apply(self):
        tweaks = self.selected()
        if not tweaks:
            return
        unsupported = [t["name"] for t in tweaks if t["id"] not in df.recovery.OPERATIONS]
        if unsupported:
            messagebox.showerror("Apply not available",
                                 "Select the reversible profile or deselect the plan-only entries. "
                                 "Nothing was changed.")
            return
        if not messagebox.askyesno("Apply", f"Apply {len(tweaks)} tweaks? "
                                   "Apply stops if a restore point cannot be verified."):
            return
        self.progress["value"] = 0; self.progress_label.set("0%")
        try:
            log, results = df.apply_tweaks(tweaks, restore_point=True, on_progress=self.set_progress)
            changed = sum(r.get("changed", False) for r in results)
            self.status.set(f"Changed {changed}/{len(tweaks)} tweaks. Undo log: {log}")
            for r in results:
                if r["returncode"]:
                    messagebox.showerror("Apply stopped", f"{r['id']}: {r['error']}\nJournal: {log}")
        except Exception as exc:
            messagebox.showerror("DebloatForge", str(exc))
        self.refresh_undo_state()

    def undo(self):
        log = df.latest_undo_log()
        if not log: messagebox.showinfo("DebloatForge", "No undo log found."); return
        if not messagebox.askyesno("Undo", f"Undo the last run from {log.name}?"): return
        self.progress["value"] = 0; self.progress_label.set("0%")
        try:
            results = df.undo_from_log(log, on_progress=self.set_progress)
            self.progress["value"] = 100; self.progress_label.set("100%")
            self.status.set(f"Undid {len(results)} tweaks from {log.name}")
        except Exception as exc:
            messagebox.showerror("Undo stopped", str(exc))
        self.refresh_undo_state()

if __name__ == "__main__":
    App().mainloop()
