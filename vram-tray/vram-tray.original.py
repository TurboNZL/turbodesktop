#!/usr/bin/env python3
"""VRAM tray icon: a small status icon in the KDE system tray showing how full the GPU memory is.
White ring with the percentage inside and a small dot on the ring at the bottom right: green under 85%, orange from 85%, red from 95%. Hover for the numbers. Replaces the popup monitor (vram-monitor.service)."""
import subprocess, sys
from PyQt6.QtCore import QPointF, QTimer, Qt
from PyQt6.QtGui import QAction, QColor, QFont, QFontMetricsF, QIcon, QPainter, QPen, QPixmap
from PyQt6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

WARN, HIGH = 85, 95

def read():
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used,memory.total", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=5).stdout.split(",")
        return int(out[0]), int(out[1])
    except Exception:
        return None

def icon(pct):
    """A white ring with the percentage inside; a small coloured dot sits on the ring at the bottom right."""
    size = 64
    pm = QPixmap(size, size); pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing)
    colour = QColor("#da4453") if pct >= HIGH else QColor("#f67400") if pct >= WARN else QColor("#27ae60")
    pen = QPen(QColor("white")); pen.setWidth(4); p.setPen(pen); p.setBrush(Qt.BrushStyle.NoBrush)
    p.drawEllipse(4, 4, size - 8, size - 8)
    f = QFont("Sans"); f.setBold(True); f.setPixelSize(27 if pct < 100 else 21); p.setFont(f)
    text = str(pct); br = QFontMetricsF(f).tightBoundingRect(text)   # centre on the digits themselves
    p.setPen(QColor("white")); p.drawText(QPointF(size / 2 - br.width() / 2 - br.x(), size / 2 - br.top() - br.height() / 2), text)
    edge = QPen(QColor(0, 0, 0, 170)); edge.setWidth(2); p.setPen(edge); p.setBrush(colour)
    p.drawEllipse(52 - 9, 52 - 9, 18, 18)   # on the ring at 45 degrees, bottom right
    p.end()
    return QIcon(pm)

app = QApplication(sys.argv); app.setQuitOnLastWindowClosed(False)
tray = QSystemTrayIcon(); menu = QMenu(); info = QAction("VRAM"); info.setEnabled(False); menu.addAction(info)
quit_ = QAction("Quit VRAM monitor"); quit_.triggered.connect(app.quit); menu.addAction(quit_)
tray.setContextMenu(menu)

def update():
    r = read()
    if r is None:
        tray.setToolTip("VRAM: no reading"); return
    used, total = r; pct = round(used * 100 / total)
    text = f"VRAM {pct}%: {used} of {total} MiB used"
    tray.setIcon(icon(pct)); tray.setToolTip(text); info.setText(text); tray.show()

update(); t = QTimer(); t.timeout.connect(update); t.start(3000)
sys.exit(app.exec())
