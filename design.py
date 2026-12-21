import asyncio
import threading
import tkinter as tk
from tkinter import ttk

from Cinder716 import (
    run_attack,
    diagnose,
    build_report,
    Stats,
    SERVICES as ENGINE_SERVICES,
    DEFAULT_PORTS,
    DEFAULT_WORKERS,
    DEFAULT_DURATION,
    DEFAULT_TIMEOUT,
    MAX_TOTAL_HARD,
    MAX_ATTEMPTS_HARD,
    find_icon,
)

BG = "#0a0a0a"
PANEL = "#121212"
PANEL2 = "#161616"
LINE = "#2b2b2b"
BLUE = "#2e7bdb"
BLUE_DIM = "#163a66"
GRAY = "#8c8c8c"
GRAY_DIM = "#5e5e5e"
GRAY_LIGHT = "#b7b7b7"

FONT = ("Consolas", 10)
FONT_BOLD = ("Consolas", 10, "bold")
FONT_TITLE = ("Consolas", 16, "bold")

SERVICES = [s.upper() for s in ENGINE_SERVICES]

TARGET_LABELS = {
    "url": "URL :",
    "network": "Network :",
    "device": "Device :",
    "wifi": "Nom du reseau WiFi :",
}


class Cinder716(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cinder 716")
        self.configure(bg=BG)
        self.geometry("620x560")

        self.target_type = tk.StringVar(value="url")
        self.service = tk.StringVar(value="HTTP")
        self.escalate_on = tk.BooleanVar(value=False)
        self.running = False
        self.cancel_flag = False
        self.last_report = None

        self._style()
        self._build_header()
        self._build_tabs()
        self._on_target_type()
        self._on_escalate()
        self.update_idletasks()

        icon = find_icon()
        if icon is not None and icon.suffix.lower() == ".ico":
            try:
                self.iconbitmap(str(icon))
            except Exception:
                pass

    def _style(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background=PANEL2,
            foreground=GRAY,
            padding=(16, 8),
            font=FONT,
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", PANEL)],
            foreground=[("selected", BLUE)],
        )
        style.configure("TFrame", background=PANEL)
        style.configure("TLabel", background=PANEL, foreground=GRAY_LIGHT, font=FONT_BOLD)
        style.configure("Dim.TLabel", background=PANEL, foreground=GRAY_DIM, font=FONT)
        style.configure(
            "TEntry",
            fieldbackground=PANEL2,
            foreground=GRAY_LIGHT,
            insertcolor=GRAY_LIGHT,
            borderwidth=0,
            font=FONT_BOLD,
        )
        style.configure(
            "TCombobox",
            fieldbackground=PANEL2,
            foreground=GRAY_LIGHT,
            background=PANEL2,
            font=FONT_BOLD,
        )
        style.configure("TCheckbutton", background=PANEL, foreground=GRAY_LIGHT, font=FONT)
        style.map("TCheckbutton", background=[("active", PANEL)])
        style.configure("TRadiobutton", background=PANEL, foreground=GRAY, font=FONT)
        style.map("TRadiobutton", background=[("active", PANEL)])
        style.configure(
            "Blue.Horizontal.TProgressbar",
            troughcolor=PANEL2,
            background=BLUE,
            bordercolor=PANEL2,
            lightcolor=BLUE,
            darkcolor=BLUE,
        )
        style.configure(
            "Exec.TButton",
            background=PANEL2,
            foreground=BLUE,
            bordercolor=BLUE,
            font=FONT_BOLD,
            padding=8,
        )
        style.map("Exec.TButton", background=[("active", BLUE_DIM)])
        style.configure(
            "Plain.TButton",
            background=PANEL2,
            foreground=GRAY_LIGHT,
            bordercolor=GRAY_DIM,
            font=FONT_BOLD,
            padding=8,
        )

    def _build_header(self):
        top = tk.Frame(self, bg=BG)
        top.pack(fill="x", padx=16, pady=(16, 8))
        tk.Label(top, text="CINDER 716", bg=BG, fg=BLUE, font=FONT_TITLE).pack(side="left")
        tk.Label(
            top,
            text="Attacking a network that you do not own is illegal.",
            bg=BG,
            fg=GRAY_DIM,
            font=FONT,
        ).pack(side="left", padx=(8, 0))

        banner = tk.Label(
            self,
            text="For use on an authorized target only.",
            bg=PANEL2,
            fg=GRAY_LIGHT,
            font=FONT,
            wraplength=580,
            justify="left",
            padx=10,
            pady=8,
        )
        banner.pack(fill="x", padx=16, pady=(0, 10))

    def _build_tabs(self):
        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        self.settings_tab = ttk.Frame(nb, padding=18)
        self.load_tab = ttk.Frame(nb, padding=18)
        self.live_tab = ttk.Frame(nb, padding=18)

        nb.add(self.settings_tab, text="Settings")
        nb.add(self.load_tab, text="Load")
        nb.add(self.live_tab, text="Live")

        self._build_settings()
        self._build_load()
        self._build_live()

    def _build_settings(self):
        f = self.settings_tab
        ttk.Label(f, text="Target type").pack(anchor="w", pady=(0, 6))

        row = ttk.Frame(f)
        row.pack(anchor="w", pady=(0, 12))
        for val, label in [("url", "URL"), ("network", "Network"), ("device", "Device"), ("wifi", "WiFi")]:
            ttk.Radiobutton(
                row,
                text=label,
                value=val,
                variable=self.target_type,
                command=self._on_target_type,
            ).pack(side="left", padx=(0, 14))

        self.target_type_label = ttk.Label(f, text="")
        self.target_type_label.pack(anchor="w")
        self.target_type_entry = ttk.Entry(f, width=50)

        ttk.Label(f, text="Service / protocole a tester").pack(anchor="w", pady=(16, 6))
        self.service_box = ttk.Combobox(
            f,
            values=SERVICES,
            textvariable=self.service,
            state="readonly",
            width=47,
        )
        self.service_box.pack(anchor="w")
        self.service_box.set(self.service.get())

        ttk.Label(f, text="Target:").pack(anchor="w", pady=(16, 6))
        self.target_value = ttk.Entry(f, width=50)
        self.target_value.pack(anchor="w")

    def _on_target_type(self):
        label = TARGET_LABELS.get(self.target_type.get(), "")
        self.target_type_label.config(text=label)
        self.target_type_label.pack(anchor="w")
        self.target_type_entry.pack(anchor="w", pady=(0, 4))

    def _build_load(self):
        f = self.load_tab
        grid = ttk.Frame(f)
        grid.pack(fill="x")

        self.e_workers = self._labeled_entry(grid, "Workers", 0, 0)
        self.e_requests = self._labeled_entry(grid, "Requests", 0, 1)
        self.e_attempts = self._labeled_entry(grid, "Attempts", 1, 0)
        self.e_duration = self._labeled_entry(grid, "Duration (s)", 1, 1)
        self.e_port = self._labeled_entry(grid, "Port", 2, 0)

        self.e_workers.insert(0, str(DEFAULT_WORKERS))
        self.e_requests.insert(0, "50000")
        self.e_attempts.insert(0, "1")
        self.e_duration.insert(0, str(DEFAULT_DURATION))
        self.e_port.insert(0, str(DEFAULT_PORTS.get("http", 80)))

        esc_row = ttk.Frame(f)
        esc_row.pack(fill="x", pady=(16, 4))
        ttk.Checkbutton(
            esc_row,
            text="Escalate",
            variable=self.escalate_on,
            command=self._on_escalate,
        ).pack(anchor="w")

        self.esc_frame = ttk.Frame(f)
        ttk.Label(self.esc_frame, text="Start / Step / Max").pack(anchor="w", pady=(0, 6))
        esc_vals = ttk.Frame(self.esc_frame)
        esc_vals.pack(anchor="w")

        self.e_esc_start = ttk.Entry(esc_vals, width=14)
        self.e_esc_step = ttk.Entry(esc_vals, width=14)
        self.e_esc_max = ttk.Entry(esc_vals, width=14)

        for entry, placeholder in [
            (self.e_esc_start, "50"),
            (self.e_esc_step, "100"),
            (self.e_esc_max, "50000"),
        ]:
            entry.pack(side="left", padx=(0, 8))
            entry.insert(0, placeholder)

        btn_row = ttk.Frame(f)
        btn_row.pack(anchor="w", pady=(18, 0))
        ttk.Button(
            btn_row,
            text="Enregistrer les modifications",
            style="Plain.TButton",
            command=self._save_load,
        ).pack(side="left")
        self.save_msg = ttk.Label(btn_row, text="", style="Dim.TLabel")
        self.save_msg.pack(side="left", padx=10)

    def _labeled_entry(self, parent, label, r, c):
        cell = ttk.Frame(parent)
        cell.grid(row=r, column=c, sticky="w", padx=(0, 24), pady=6)
        ttk.Label(cell, text=label).pack(anchor="w")
        e = ttk.Entry(cell, width=20)
        e.pack(anchor="w", pady=(4, 0))
        return e

    def _on_escalate(self):
        if self.escalate_on.get():
            self.esc_frame.pack(fill="x", pady=(4, 0))
        else:
            self.esc_frame.pack_forget()

    def _save_load(self):
        self.save_msg.config(text="enregistre")
        self.after(1800, lambda: self.save_msg.config(text=""))

    def _build_live(self):
        f = self.live_tab
        status_row = ttk.Frame(f)
        status_row.pack(fill="x", pady=(0, 8))
        ttk.Label(status_row, text="status: ", style="Dim.TLabel").pack(side="left")
        self.status_label = ttk.Label(
            status_row,
            text="idle",
            foreground=BLUE,
            background=PANEL,
            font=FONT_BOLD,
        )
        self.status_label.pack(side="left")

        self.err_label = tk.Label(
            f,
            text="",
            bg="#0d1626",
            fg=BLUE,
            font=FONT,
            justify="left",
            anchor="w",
            wraplength=560,
            padx=10,
            pady=8,
        )

        self.progress = ttk.Progressbar(
            f,
            style="Blue.Horizontal.TProgressbar",
            maximum=100,
            value=0,
        )
        self.progress.pack(fill="x", pady=(0, 10))

        self.console = tk.Text(
            f,
            height=14,
            bg="#0d0d0d",
            fg=GRAY,
            font=("Consolas", 9),
            insertbackground=GRAY,
            bd=0,
            wrap="word",
        )
        self.console.pack(fill="both", expand=True, pady=(0, 10))
        self.console.config(state="disabled")

        btn_row = ttk.Frame(f)
        btn_row.pack(anchor="w")
        self.btn_execute = ttk.Button(
            btn_row, text="Execute", style="Exec.TButton", command=self._on_execute
        )
        self.btn_execute.pack(side="left")
        self.btn_cancel = ttk.Button(
            btn_row, text="Annuler", style="Exec.TButton", command=self._on_cancel
        )

    def _log(self, text):
        self.console.config(state="normal")
        self.console.insert("end", text + "\n")
        self.console.see("end")
        self.console.config(state="disabled")

    def _missing_fields(self):
        missing = []
        if not self.target_type.get():
            missing.append("Target type (Settings)")
        if not self.target_value.get().strip():
            missing.append("Target (Settings)")
        if not self.service.get():
            missing.append("Service to attack (Settings)")
        for label, entry in [
            ("Workers", self.e_workers),
            ("Requests", self.e_requests),
            ("Attempts", self.e_attempts),
            ("Duration", self.e_duration),
        ]:
            if not entry.get().strip():
                missing.append(f"{label} (Load)")
        if self.escalate_on.get():
            for label, entry in [
                ("Start", self.e_esc_start),
                ("Step", self.e_esc_step),
                ("Max", self.e_esc_max),
            ]:
                if not entry.get().strip():
                    missing.append(f"Escalate — {label}")
        return missing

    def _parse_int(self, entry, name, lo, hi):
        raw = entry.get().strip()
        try:
            val = int(raw)
        except ValueError:
            self._log(f"[error] {name} must be a number, got {raw!r}")
            return None
        if not (lo <= val <= hi):
            self._log(f"[error] {name} must be {lo}-{hi}, got {val}")
            return None
        return val

    def _on_execute(self):
        missing = self._missing_fields()
        if missing:
            text = "Informations manquantes :\n" + "\n".join(f" - {m}" for m in missing)
            self.err_label.config(text=text)
            self.err_label.pack(fill="x", pady=(0, 10), before=self.progress)
            return
        self.err_label.pack_forget()

        service = self.service.get().strip().lower()
        if service not in ENGINE_SERVICES:
            self._log(f"[error] unknown service {service!r}")
            return

        target = self.target_value.get().strip()
        port = self._parse_int(self.e_port, "Port", 1, 65535)
        if port is None:
            return
        workers = self._parse_int(self.e_workers, "Workers", 1, 512)
        if workers is None:
            return
        total = self._parse_int(self.e_requests, "Requests", 1, MAX_TOTAL_HARD)
        if total is None:
            return
        attempts = self._parse_int(self.e_attempts, "Attempts", 1, MAX_ATTEMPTS_HARD)
        if attempts is None:
            return
        duration = self._parse_int(self.e_duration, "Duration", 1, 3600)
        if duration is None:
            return

        if total * attempts > MAX_TOTAL_HARD:
            self._log(
                f"[error] total across attempts ({total * attempts}) exceeds {MAX_TOTAL_HARD}"
            )
            return

        escalate = self.escalate_on.get()
        esc_start = esc_step = esc_max = None
        if escalate:
            esc_start = self._parse_int(self.e_esc_start, "Escalate start", 1, MAX_TOTAL_HARD)
            esc_step = self._parse_int(self.e_esc_step, "Escalate step", 1, MAX_TOTAL_HARD)
            esc_max = self._parse_int(self.e_esc_max, "Escalate max", 1, MAX_TOTAL_HARD)
            if esc_start is None or esc_step is None or esc_max is None:
                return
            if esc_step <= 0 or esc_max < esc_start:
                self._log("[error] invalid escalation bounds")
                return

        if service in ("ip", "http"):
            url = f"http://{target}:{port}/"
        else:
            url = f"{service}://{target}:{port}"

        self.console.config(state="normal")
        self.console.delete("1.0", "end")
        self.console.config(state="disabled")
        self.progress["value"] = 0
        self.status_label.config(text="running")
        self.btn_execute.pack_forget()
        self.btn_cancel.pack(side="left")

        self.cancel_flag = False
        self.running = True
        self.last_report = None

        self._log(f"[start] service={service} target={target} port={port}")
        self._log(
            f"[start] url={url} requests={total} attempts={attempts} "
            f"duration={duration} workers={workers} escalate={escalate}"
        )

        threading.Thread(
            target=self._run_worker,
            args=(service, target, port, url, total, attempts, duration,
                  workers, escalate, esc_start, esc_step, esc_max),
            daemon=True,
        ).start()

    def _run_worker(self, service, target, port, url, total, attempts, duration,
                    workers, escalate, esc_start, esc_step, esc_max):
        try:
            if escalate:
                self._run_escalation(service, target, port, url, duration,
                                     workers, esc_start, esc_step, esc_max)
                return

            successes = 0
            last_report = None
            for attempt in range(1, attempts + 1):
                if self.cancel_flag:
                    break
                self._log(f"[attempt {attempt}/{attempts}] launching {total} requests")
                stats, before, after, dur = asyncio.run(
                    run_attack(service, target, port, url, total, duration,
                               workers, 2000, DEFAULT_TIMEOUT)
                )
                diag = diagnose(service, target, port, before, after, stats)
                report = build_report(service, target, port, url, total,
                                      stats, before, after, dur, diag)
                report["attempt"] = attempt
                report["attempts_total"] = attempts
                last_report = report
                self.after(0, self._on_attempt_report, report, diag)
                if report["dos_effect"]:
                    self._log(f"[dos_effect] reached at attempt {attempt}")
                    break
                if report["total_sent"] >= total and report["ok"] > 0:
                    successes += 1

            self.last_report = last_report
            ok_flag = last_report is not None and (
                last_report["dos_effect"] or successes == attempts
            )
            self.after(0, self._on_finish, ok_flag, successes, attempts, last_report)
        except Exception as e:
            self.after(0, self._on_error, f"{type(e).__name__}: {e}")

    def _run_escalation(self, service, target, port, url, duration, workers,
                        esc_start, esc_step, esc_max):
        step = esc_start
        idx = 1
        last_report = None
        while step <= esc_max and not self.cancel_flag:
            self._log(f"[escalate {idx}] step={step}")
            stats, before, after, dur = asyncio.run(
                run_attack(service, target, port, url, step, duration,
                           workers, 2000, DEFAULT_TIMEOUT)
            )
            diag = diagnose(service, target, port, before, after, stats)
            report = build_report(service, target, port, url, step,
                                  stats, before, after, dur, diag)
            report["escalation_step"] = step
            last_report = report
            self.after(0, self._on_attempt_report, report, diag)
            if report["dos_effect"]:
                self.after(0, self._on_finish, True, 1, 1, last_report)
                return
            step += esc_step
            idx += 1
        self.after(0, self._on_finish, False, 0, idx - 1, last_report)

    def _on_attempt_report(self, report, diag):
        sent = report["total_sent"]
        requested = report["total_requested"]
        pct = 100.0 if requested == 0 else min(100.0, 100.0 * sent / requested)
        self.progress["value"] = pct
        self._log(
            f"[result] sent={sent} ok={report['ok']} err={report['err']} "
            f"rps={report['rps_actual']} p50={report['p50_ms']}ms "
            f"p95={report['p95_ms']}ms p99={report['p99_ms']}ms"
        )
        self._log(f"[diagnostic] {diag['cause']}: {diag['explain']}")
        if report.get("errors"):
            for name, count in sorted(report["errors"].items(), key=lambda x: -x[1]):
                self._log(f"  {name}: {count}")

    def _on_finish(self, ok_flag, successes, attempts, last_report):
        self.running = False
        self.progress["value"] = 100
        self.status_label.config(text="finished" if ok_flag else "failed")
        if last_report is not None:
            self._log(
                f"[final] attempts={attempts} successes={successes} "
                f"dos_effect={last_report['dos_effect']}"
            )
        self._log("Finished" if ok_flag else "Failed")
        self.btn_cancel.pack_forget()
        self.btn_execute.pack(side="left")

    def _on_error(self, msg):
        self.running = False
        self.status_label.config(text="error")
        self._log(f"[error] {msg}")
        self._log("Failed")
        self.btn_cancel.pack_forget()
        self.btn_execute.pack(side="left")

    def _on_cancel(self):
        self.cancel_flag = True
        self.status_label.config(text="cancelling")
        self._log("[cancel] cancellation requested — waiting for current request")


if __name__ == "__main__":
    app = Cinder716()
    app.mainloop()
