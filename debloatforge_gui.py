#!/usr/bin/env python3
"""DebloatForge desktop UI (Tkinter, stdlib only). Plan first, apply second."""
import tkinter as tk
from tkinter import messagebox, ttk
import debloatforge as df

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("DebloatForge")
        self.geometry("760x520")
        self.catalog = df.load_catalog()
        self.profiles = df.load_profiles()
        self.vars = {}
        top = ttk.Frame(self); top.pack(fill="x", padx=8, pady=8)
        ttk.Label(top, text="Profile:").pack(side="left")
        self.profile = tk.StringVar(value="light")
        box = ttk.Combobox(top, textvariable=self.profile, values=list(self.profiles), state="readonly", width=10)
        box.pack(side="left", padx=4); box.bind("<<ComboboxSelected>>", lambda e: self.load_profile())
        ttk.Button(top, text="Plan (dry run)", command=self.show_plan).pack(side="left", padx=4)
        ttk.Button(top, text="Apply selected", command=self.apply).pack(side="left", padx=4)
        ttk.Button(top, text="Undo last", command=self.undo).pack(side="left", padx=4)
        frame = ttk.Frame(self); frame.pack(fill="both", expand=True, padx=8)
        canvas = tk.Canvas(frame); scroll = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        self.inner = ttk.Frame(canvas)
        self.inner.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.inner, anchor="nw")
        canvas.configure(yscrollcommand=scroll.set)
        canvas.pack(side="left", fill="both", expand=True); scroll.pack(side="right", fill="y")
        self.status = tk.StringVar(value="Plan is a dry run. Apply needs Windows and admin for HKLM tweaks.")
        ttk.Label(self, textvariable=self.status).pack(fill="x", padx=8, pady=6)
        self.load_profile()
    def load_profile(self):
        for w in self.inner.winfo_children(): w.destroy()
        chosen = {t["id"] for t in df.resolve_profile(self.profile.get(), self.profiles, self.catalog)}
        for t in self.catalog:
            var = tk.BooleanVar(value=t["id"] in chosen); self.vars[t["id"]] = var
            ttk.Checkbutton(self.inner, variable=var,
                text=f"{t['name']}  [{t['category']} / {t['risk']}]  -  {t['description']}").pack(anchor="w")
    def selected(self):
        return [t for t in self.catalog if self.vars[t["id"]].get()]
    def show_plan(self):
        plan = df.make_plan(self.selected())
        text = "\n".join(f"{p['id']}: {p['command']}" for p in plan) or "Nothing selected."
        win = tk.Toplevel(self); win.title("Dry run plan")
        txt = tk.Text(win, width=110, height=28); txt.insert("1.0", text); txt.pack(fill="both", expand=True)
    def apply(self):
        tweaks = self.selected()
        if not tweaks: return
        if not messagebox.askyesno("Apply", f"Apply {len(tweaks)} tweaks? An undo log is written first."): return
        try:
            log, results = df.apply_tweaks(tweaks, restore_point=True)
            self.status.set(f"Applied {len(results)} tweaks. Undo log: {log}")
        except Exception as exc:
            messagebox.showerror("DebloatForge", str(exc))
    def undo(self):
        log = df.latest_undo_log()
        if not log: messagebox.showinfo("DebloatForge", "No undo log found."); return
        results = df.undo_from_log(log)
        self.status.set(f"Undid {len(results)} tweaks from {log.name}")

if __name__ == "__main__":
    App().mainloop()
