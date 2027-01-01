#!/usr/bin/env python3
"""VRAM tray icon: a small status icon in the KDE system tray showing how full the GPU memory is.
Wavy ring showing how full it is, percentage inside: green under 85%, orange from 85%, red from 95%. Hover for the numbers. Replaces the popup monitor (vram-monitor.service)."""
import math, subprocess, sys
from PyQt6.QtCore import QPointF, QTimer, Qt
from PyQt6.QtGui import QAction, QColor, QFont, QFontMetricsF, QIcon, QPainter, QPainterPath, QPen, QPixmap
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
    """Material 3 Expressive circular meter: a wavy arc for used VRAM, a flat track for the rest, the percentage inside."""
    size = 64; c = size / 2; radius = 27
    pm = QPixmap(size, size); pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm); p.setRenderHint(QPainter.RenderHint.Antialiasing)
    colour = QColor("#f2606f") if pct >= HIGH else QColor("#f59e4b") if pct >= WARN else QColor("#4ade80")
    at = lambda deg, r: QPointF(c + r * math.sin(math.radians(deg)), c - r * math.cos(math.radians(deg)))
    def line(points, col):
        path = QPainterPath(points[0])
        for q in points[1:]:
            path.lineTo(q)
        p.strokePath(path, QPen(col, 6, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin))
    end = 360 * max(0, min(pct, 100)) / 100
    if end < 300:   # track, with a gap at both ends
        line([at(d, radius) for d in range(int(end) + 20, 341, 2)], QColor(255, 255, 255, 70))
    line([at(d, radius + 2 * math.sin(math.radians(d * 10))) for d in range(0, max(int(end), 2) + 1, 2)], colour)
    f = QFont("Roboto"); f.setBold(True); f.setPixelSize(28 if pct < 100 else 21); p.setFont(f)
    text = str(pct); br = QFontMetricsF(f).tightBoundingRect(text)   # centre on the digits themselves
    p.setPen(QColor("white")); p.drawText(QPointF(c - br.width() / 2 - br.x(), c - br.top() - br.height() / 2), text)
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
