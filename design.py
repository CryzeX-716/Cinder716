#!/usr/bin/env python3
# language: Python 3, file: design.py
# Cinder 716 — panneau PySide6, moteur dans Cinder716.py.

import asyncio
import sys
import threading
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QTabWidget, QLabel, QLineEdit, QCheckBox, QComboBox, QSlider,
    QPushButton, QTableWidget, QTableWidgetItem, QButtonGroup,
    QRadioButton, QGroupBox, QHeaderView, QMessageBox, QTextEdit
)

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

BLACK = "#0a0a0a"
GRAY = "#8a8a8a"
GRAY_DARK = "#1c1c1c"
GRAY_MID = "#2a2a2a"
RED = "#e42031"
RED_DIM = "#8f141f"

STYLESHEET = f"""
QMainWindow, QWidget {{
    background-color: {BLACK};
    color: {RED};
    font-family: "Consolas", "Fira Code", monospace;
    font-size: 11pt;
}}
QTabWidget::pane {{
    border: 1px solid {GRAY_MID};
    background-color: {BLACK};
}}
QTabBar::tab {{
    background-color: {GRAY_DARK};
    color: {GRAY};
    padding: 8px 20px;
    border: 1px solid {GRAY_MID};
    border-bottom: none;
}}
QTabBar::tab:selected {{
    background-color: {BLACK};
    color: {RED};
    border-bottom: 2px solid {RED};
}}
QLabel {{
    color: {GRAY};
    background: transparent;
}}
QLabel[accent="true"] {{
    color: {RED};
    font-weight: bold;
}}
QLineEdit, QComboBox, QTextEdit {{
    background-color: {GRAY_DARK};
    color: {RED};
    border: 1px solid {GRAY_MID};
    padding: 4px;
    selection-background-color: {RED_DIM};
}}
QLineEdit:focus, QComboBox:focus {{
    border: 1px solid {RED};
}}
QLineEdit:disabled {{
    color: {GRAY};
    background-color: #050505;
}}
QComboBox QAbstractItemView {{
    background-color: {GRAY_DARK};
    color: {GRAY};
    selection-background-color: {RED_DIM};
    selection-color: {RED};
}}
QCheckBox, QRadioButton {{
    color: {GRAY};
    spacing: 8px;
}}
QCheckBox:hover, QRadioButton:hover {{
    color: {RED};
}}
QCheckBox::indicator, QRadioButton::indicator {{
    width: 14px; height: 14px;
    border: 1px solid {GRAY_MID};
    background-color: {GRAY_DARK};
}}
QCheckBox::indicator:checked, QRadioButton::indicator:checked {{
    background-color: {RED};
    border: 1px solid {RED};
}}
QGroupBox {{
    border: 1px solid {GRAY_MID};
    margin-top: 10px;
    color: {GRAY};
    padding-top: 10px;
}}
QGroupBox::title {{
    subcontrol-origin: margin;
    left: 10px;
    color: {RED};
}}
QPushButton {{
    background-color: {GRAY_DARK};
    color: {RED};
    border: 1px solid {RED_DIM};
    padding: 8px 18px;
    font-weight: bold;
}}
QPushButton:hover {{
    background-color: {RED_DIM};
    color: {BLACK};
}}
QPushButton:pressed {{
    background-color: {RED};
}}
QPushButton:disabled {{
    color: {GRAY_MID};
    border: 1px solid {GRAY_MID};
}}
QPushButton#cancelBtn {{
    border: 1px solid {GRAY};
    color: {GRAY};
}}
QPushButton#cancelBtn:hover {{
    background-color: {GRAY};
    color: {BLACK};
}}
QSlider::groove:horizontal {{
    height: 4px;
    background: {GRAY_MID};
}}
QSlider::handle:horizontal {{
    background: {RED};
    width: 14px;
    margin: -6px 0;
    border-radius: 7px;
}}
QTableWidget {{
    background-color: {GRAY_DARK};
    color: {GRAY};
    gridline-color: {GRAY_MID};
    border: 1px solid {GRAY_MID};
}}
QHeaderView::section {{
    background-color: {GRAY_MID};
    color: {RED};
    padding: 4px;
    border: none;
}}
QTextEdit {{
    color: {GRAY};
}}
"""

SERVICES = [s.upper() for s in ENGINE_SERVICES]


class SettingsTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setSpacing(16)

        type_box = QGroupBox("Target Type")
        type_layout = QHBoxLayout()
        self.radio_group = QButtonGroup(self)
        self.rb_url = QRadioButton("URL")
        self.rb_network = QRadioButton("Network")
        self.rb_device = QRadioButton("Device")
        self.rb_wifi = QRadioButton("Wifi")
        for i, rb in enumerate([self.rb_url, self.rb_network, self.rb_device, self.rb_wifi]):
            self.radio_group.addButton(rb, i)
            type_layout.addWidget(rb)
        type_box.setLayout(type_layout)
        layout.addWidget(type_box)

        target_row = QHBoxLayout()
        self.target_type_label = QLabel("URL:")
        self.target_type_label.setProperty("accent", "true")
        self.target_value = QLineEdit()
        self.target_value.setPlaceholderText("enter value for selected target type")
        target_row.addWidget(self.target_type_label)
        target_row.addWidget(self.target_value)
        layout.addLayout(target_row)

        self.rb_url.toggled.connect(lambda c: c and self._set_target_label("URL:"))
        self.rb_network.toggled.connect(lambda c: c and self._set_target_label("Network:"))
        self.rb_device.toggled.connect(lambda c: c and self._set_target_label("Device:"))
        self.rb_wifi.toggled.connect(lambda c: c and self._set_target_label("Wifi SSID:"))
        self.rb_url.setChecked(True)

        service_row = QHBoxLayout()
        service_label = QLabel("Service:")
        service_label.setProperty("accent", "true")
        self.service_combo = QComboBox()
        self.service_combo.addItems(SERVICES)
        service_row.addWidget(service_label)
        service_row.addWidget(self.service_combo)
        layout.addLayout(service_row)

        host_row = QHBoxLayout()
        host_label = QLabel("Target:")
        host_label.setProperty("accent", "true")
        self.host_field = QLineEdit()
        self.host_field.setPlaceholderText("ip, hostname, or wifi network name")
        host_row.addWidget(host_label)
        host_row.addWidget(self.host_field)
        layout.addLayout(host_row)

        layout.addStretch()

    def _set_target_label(self, text):
        self.target_type_label.setText(text)

    def get_config(self):
        ttype = self.radio_group.checkedButton().text() if self.radio_group.checkedButton() else None
        return {
            "target_type": ttype,
            "target_type_value": self.target_value.text().strip(),
            "service": self.service_combo.currentText(),
            "target": self.host_field.text().strip(),
        }


class LoadTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)
        layout.setSpacing(14)

        self.workers = self._row(layout, "Workers:", "e.g. 50")
        self.requests = self._row(layout, "Requests:", "e.g. 100")
        self.attempts = self._row(layout, "Attempts:", "e.g. 3")
        self.duration = self._row(layout, "Duration (s):", "e.g. 60")

        esc_row = QHBoxLayout()
        self.escalate_check = QCheckBox("Escalate")
        esc_row.addWidget(self.escalate_check)
        layout.addLayout(esc_row)

        self.escalate_slider_box = QWidget()
        slider_layout = QHBoxLayout(self.escalate_slider_box)
        self.escalate_values = QLineEdit()
        self.escalate_values.setPlaceholderText("e.g. 50,100,50000")
        self.escalate_slider = QSlider(Qt.Horizontal)
        self.escalate_slider.setRange(0, 100)
        slider_layout.addWidget(QLabel("Steps:"))
        slider_layout.addWidget(self.escalate_values)
        slider_layout.addWidget(self.escalate_slider)
        self.escalate_slider_box.setVisible(False)
        layout.addWidget(self.escalate_slider_box)

        self.escalate_check.toggled.connect(self.escalate_slider_box.setVisible)

        self.save_btn = QPushButton("Save")
        layout.addWidget(self.save_btn, alignment=Qt.AlignLeft)

        layout.addStretch()

    def _row(self, parent_layout, label_text, placeholder):
        row = QHBoxLayout()
        label = QLabel(label_text)
        label.setProperty("accent", "true")
        field = QLineEdit()
        field.setPlaceholderText(placeholder)
        row.addWidget(label)
        row.addWidget(field)
        parent_layout.addLayout(row)
        return field

    def get_config(self):
        return {
            "workers": self.workers.text().strip(),
            "requests": self.requests.text().strip(),
            "attempts": self.attempts.text().strip(),
            "duration": self.duration.text().strip(),
            "escalate": self.escalate_check.isChecked(),
            "escalate_values": self.escalate_values.text().strip() if self.escalate_check.isChecked() else "",
        }


class LiveTab(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout(self)

        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Field", "Value", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)

        btn_row = QHBoxLayout()
        self.execute_btn = QPushButton("Execute")
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setObjectName("cancelBtn")
        self.cancel_btn.setVisible(False)
        btn_row.addWidget(self.execute_btn)
        btn_row.addWidget(self.cancel_btn)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        self.log = QTextEdit()
        self.log.setReadOnly(True)
        self.log.setFixedHeight(140)
        layout.addWidget(self.log)

    def populate(self, config: dict):
        self.table.setRowCount(0)
        for key, value in config.items():
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(key)))
            self.table.setItem(row, 1, QTableWidgetItem(str(value) if value != "" else "-"))
            self.table.setItem(row, 2, QTableWidgetItem("set" if value not in ("", None, False) else "missing"))

    def set_result(self, report: dict, diag: dict):
        self.table.setRowCount(0)
        rows = [
            ("sent", report.get("total_sent")),
            ("requested", report.get("total_requested")),
            ("ok", report.get("ok")),
            ("err", report.get("err")),
            ("rps", report.get("rps_actual")),
            ("p50_ms", report.get("p50_ms")),
            ("p95_ms", report.get("p95_ms")),
            ("p99_ms", report.get("p99_ms")),
            ("dos_effect", report.get("dos_effect")),
            ("diagnostic", diag.get("cause")),
            ("explain", diag.get("explain")),
        ]
        for key, value in rows:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(str(key)))
            self.table.setItem(row, 1, QTableWidgetItem(str(value)))
            self.table.setItem(row, 2, QTableWidgetItem(""))


class CinderWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Cinder 716")
        self.resize(760, 560)

        self.tabs = QTabWidget()
        self.settings_tab = SettingsTab()
        self.load_tab = LoadTab()
        self.live_tab = LiveTab()

        self.tabs.addTab(self.settings_tab, "Settings")
        self.tabs.addTab(self.load_tab, "Load")
        self.tabs.addTab(self.live_tab, "Live")
        self.setCentralWidget(self.tabs)

        self.live_tab.execute_btn.clicked.connect(self.on_execute)
        self.live_tab.cancel_btn.clicked.connect(self.on_cancel)

        self.cancel_flag = False
        self.worker_thread = None
        self.last_report = None

        icon = find_icon()
        if icon is not None:
            try:
                from PySide6.QtGui import QIcon
                self.setWindowIcon(QIcon(str(icon)))
            except Exception:
                pass

    def _gather(self):
        cfg = {}
        cfg.update(self.settings_tab.get_config())
        cfg.update(self.load_tab.get_config())
        return cfg

    def _missing_fields(self, cfg):
        required = ["target", "service", "workers", "requests", "attempts", "duration"]
        missing = [k for k in required if not cfg.get(k)]
        if cfg.get("escalate") and not cfg.get("escalate_values"):
            missing.append("escalate_values")
        return missing

    def _parse_int(self, value, name, lo, hi):
        try:
            val = int(str(value).strip())
        except (TypeError, ValueError):
            self.live_tab.log.append(f"[error] {name} must be a number, got {value!r}")
            return None
        if not (lo <= val <= hi):
            self.live_tab.log.append(f"[error] {name} must be {lo}-{hi}, got {val}")
            return None
        return val

    def on_execute(self):
        cfg = self._gather()
        missing = self._missing_fields(cfg)
        self.live_tab.populate(cfg)

        if missing:
            self.live_tab.log.append(f"[error] missing required field(s): {', '.join(missing)}")
            QMessageBox.warning(self, "Cinder 716", "Missing: " + ", ".join(missing))
            return

        service = cfg["service"].strip().lower()
        if service not in ENGINE_SERVICES:
            self.live_tab.log.append(f"[error] unknown service {service!r}")
            return

        target = cfg["target"].strip()
        workers = self._parse_int(cfg["workers"], "Workers", 1, 512)
        if workers is None:
            return
        total = self._parse_int(cfg["requests"], "Requests", 1, MAX_TOTAL_HARD)
        if total is None:
            return
        attempts = self._parse_int(cfg["attempts"], "Attempts", 1, MAX_ATTEMPTS_HARD)
        if attempts is None:
            return
        duration = self._parse_int(cfg["duration"], "Duration", 1, 3600)
        if duration is None:
            return

        port = DEFAULT_PORTS.get(service, 8000)

        if total * attempts > MAX_TOTAL_HARD:
            self.live_tab.log.append(
                f"[error] total across attempts ({total * attempts}) exceeds {MAX_TOTAL_HARD}"
            )
            return

        escalate = cfg.get("escalate", False)
        esc_values = []
        if escalate:
            raw = cfg.get("escalate_values", "")
            try:
                esc_values = [int(x.strip()) for x in raw.split(",") if x.strip()]
            except ValueError:
                self.live_tab.log.append(f"[error] escalate_values must be comma-separated integers, got {raw!r}")
                return
            if not esc_values or any(v < 1 or v > MAX_TOTAL_HARD for v in esc_values):
                self.live_tab.log.append("[error] escalate values must be between 1 and MAX_TOTAL_HARD")
                return

        if service in ("ip", "http"):
            url = f"http://{target}:{port}/"
        else:
            url = f"{service}://{target}:{port}"

        self.cancel_flag = False
        self.live_tab.execute_btn.setEnabled(False)
        self.live_tab.cancel_btn.setVisible(True)
        self.live_tab.log.append(f"[start] service={service} target={target} port={port}")
        self.live_tab.log.append(f"[start] url={url} requests={total} attempts={attempts} duration={duration} workers={workers}")
        if escalate:
            self.live_tab.log.append(f"[start] escalate steps={esc_values}")

        self.worker_thread = threading.Thread(
            target=self._run_worker,
            args=(service, target, port, url, total, attempts, duration, workers, esc_values),
            daemon=True,
        )
        self.worker_thread.start()

    def _run_worker(self, service, target, port, url, total, attempts, duration, workers, esc_values):
        try:
            if esc_values:
                last_report = None
                for idx, step in enumerate(esc_values, 1):
                    if self.cancel_flag:
                        break
                    self.live_tab.log.append(f"[escalate {idx}] step={step}")
                    stats, before, after, dur = asyncio.run(
                        run_attack(service, target, port, url, step, duration,
                                   workers, 2000, DEFAULT_TIMEOUT)
                    )
                    diag = diagnose(service, target, port, before, after, stats)
                    report = build_report(service, target, port, url, step, stats,
                                          before, after, dur, diag)
                    last_report = report
                    self._emit_report(report, diag)
                    if report["dos_effect"]:
                        self._emit_finish(True, last_report)
                        return
                self._emit_finish(False, last_report)
                return

            successes = 0
            last_report = None
            for attempt in range(1, attempts + 1):
                if self.cancel_flag:
                    break
                self.live_tab.log.append(f"[attempt {attempt}/{attempts}] launching {total} requests")
                stats, before, after, dur = asyncio.run(
                    run_attack(service, target, port, url, total, duration,
                               workers, 2000, DEFAULT_TIMEOUT)
                )
                diag = diagnose(service, target, port, before, after, stats)
                report = build_report(service, target, port, url, total, stats,
                                      before, after, dur, diag)
                report["attempt"] = attempt
                report["attempts_total"] = attempts
                last_report = report
                self._emit_report(report, diag)
                if report["dos_effect"]:
                    self.live_tab.log.append(f"[dos_effect] reached at attempt {attempt}")
                    break
                if report["total_sent"] >= total and report["ok"] > 0:
                    successes += 1

            ok_flag = last_report is not None and (
                last_report["dos_effect"] or successes == attempts
            )
            self._emit_finish(ok_flag, last_report)
        except Exception as e:
            self.live_tab.log.append(f"[error] {type(e).__name__}: {e}")
            self._emit_finish(False, None)

    def _emit_report(self, report, diag):
        self.live_tab.set_result(report, diag)
        self.live_tab.log.append(
            f"[result] sent={report['total_sent']} ok={report['ok']} err={report['err']} "
            f"rps={report['rps_actual']} p95={report['p95_ms']}ms"
        )
        self.live_tab.log.append(f"[diagnostic] {diag['cause']}: {diag['explain']}")
        if report.get("errors"):
            for name, count in sorted(report["errors"].items(), key=lambda x: -x[1]):
                self.live_tab.log.append(f"  {name}: {count}")

    def _emit_finish(self, ok_flag, last_report):
        self.last_report = last_report
        self.live_tab.log.append("Finished" if ok_flag else "Failed")
        self.live_tab.execute_btn.setEnabled(True)
        self.live_tab.cancel_btn.setVisible(False)

    def on_cancel(self):
        self.cancel_flag = True
        self.live_tab.log.append("[cancel] cancellation requested")


def main():
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLESHEET)
    win = CinderWindow()
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
