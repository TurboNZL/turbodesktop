"""Flat app icons: each one is the shape of the thing itself, in tones of the accent. No tile behind, no gradients or bevels."""

def P(d, extra=""):                       # the accent
    return f'<path class="ColorScheme-Highlight" fill="currentColor" d="{d}"{extra}/>'
def D(d):                                 # accent, shaded
    return P(d) + f'<path fill="#000000" fill-opacity="0.4" d="{d}"/>'
def L(d):                                 # accent, tinted
    return P(d) + f'<path fill="#ffffff" fill-opacity="0.62" d="{d}"/>'
def W(d):
    return f'<path fill="#f6f2fa" d="{d}"/>'
def line(cls_or_col, d, width):
    paint = 'class="ColorScheme-Highlight" stroke="currentColor"' if cls_or_col == "accent" else f'stroke="{cls_or_col}"'
    return f'<path {paint} fill="none" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" d="{d}"/>'

def circle(x, y, r):
    return f"M{x - r} {y}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0Z"
def rect(x, y, w, h, r):
    return f"M{x + r} {y}H{x + w - r}Q{x + w} {y} {x + w} {y + r}V{y + h - r}Q{x + w} {y + h} {x + w - r} {y + h}H{x + r}Q{x} {y + h} {x} {y + h - r}V{y + r}Q{x} {y} {x + r} {y}Z"

def gear(x, y, r, teeth=8):
    import math
    pts = []
    for i in range(160):
        a = i / 160 * 2 * math.pi
        k = r * (0.86 + 0.14 * max(-1, min(1, 2.2 * math.cos(teeth * a))))
        pts.append(f"{x + k * math.sin(a):.2f} {y - k * math.cos(a):.2f}")
    return "M" + "L".join(pts) + "Z"

PAGE = "M14 4H38L54 20V54Q54 60 48 60H14Q8 60 8 54V10Q8 4 14 4Z"
FOLD = "M38 4L54 20H43Q38 20 38 15Z"

APPS = {
    "org.kde.dolphin system-file-manager":
        D("M4 14Q4 7 11 7H22Q25 7 28 10L32 14H53Q60 14 60 21V40H4Z") + W(rect(10, 18, 44, 24, 3)) +
        P("M3 30Q3 23 11 23H53Q61 23 61 30L59 49Q58 57 50 57H14Q6 57 5 49Z") + L(rect(22, 38, 20, 7, 3.5)),
    "utilities-terminal org.kde.konsole konsole":
        D(rect(4, 8, 56, 48, 10)) + P("M4 18Q4 8 14 8H50Q60 8 60 18V20H4Z") +
        line("#f6f2fa", "M15 29L24 37L15 45", 6) + line("#f6f2fa", "M31 46H46", 6),
    "preferences-system systemsettings org.kde.systemsettings":
        P(gear(32, 32, 30)) + L(circle(32, 32, 13)) + D(circle(32, 32, 6)),
    "kate org.kde.kate":
        P(PAGE) + D(FOLD) + line("#f6f2fa", "M17 27H31M17 37H26", 5) +
        W("M28 55L31 44L51 24Q54 21 57 24L60 27Q63 30 60 33L40 53Z") + D("M31 44L34 41L43 50L40 53L28 55Z"),
    "kwrite org.kde.kwrite accessories-text-editor":
        P(PAGE) + D(FOLD) + line("#f6f2fa", "M18 28H42M18 38H44M18 48H34", 5),
    "plasmadiscover muondiscover kubuntu-manage-software":
        line("accent", "M22 24V18Q22 7 32 7T42 18V24", 6) + P("M9 20H55L58 51Q59 60 50 60H14Q5 60 6 51Z") +
        W("M32 28L35.6 36.4L44 40L35.6 43.6L32 52L28.4 43.6L20 40L28.4 36.4Z"),
    "spectacle org.kde.spectacle":
        line("accent", "M6 18V13Q6 6 13 6H18M46 6H51Q58 6 58 13V18M58 46V51Q58 58 51 58H46M18 58H13Q6 58 6 51V46", 7) +
        P(rect(15, 21, 34, 25, 7)) + D(circle(32, 33.5, 8)) + L(circle(32, 33.5, 4)),
    "gwenview org.kde.gwenview":
        D(rect(4, 9, 56, 46, 9)) + L(circle(21, 24, 6)) + P("M4 46L21 33L31 41L43 28L60 44V46Q60 55 51 55H13Q4 55 4 46Z"),
    "okular org.kde.okular":
        P(PAGE) + D(FOLD) + line("#f6f2fa", "M18 26H32M18 35H28", 5) +
        line("#1d1723", "M42 48L54 60", 8) + P(circle(36, 42, 13)) + L(circle(36, 42, 7)),
    "ark org.kde.ark":
        P("M7 16H57V52Q57 60 49 60H15Q7 60 7 52Z") + D(rect(4, 6, 56, 14, 5)) +
        W(rect(28, 20, 8, 5, 1)) + W(rect(28, 30, 8, 5, 1)) + W(rect(28, 40, 8, 11, 3)),
    "accessories-calculator org.kde.kcalc kcalc":
        P(rect(10, 4, 44, 56, 10)) + L(rect(17, 11, 30, 13, 4)) +
        "".join(W(circle(x, y, 4)) for x in (21, 32, 43) for y in (34, 47) if (x, y) != (43, 47)) + D(circle(43, 47, 4.5)),
    "utilities-system-monitor org.kde.plasma-systemmonitor":
        D(rect(3, 7, 58, 42, 8)) + line("#f6f2fa", "M11 31H20L26 18L35 40L41 27H53", 5) +
        P("M26 49H38L41 56H23Z") + P(rect(18, 54, 28, 6, 3)),
    "hwinfo org.kde.kinfocenter":
        P(circle(32, 32, 29)) + W(circle(32, 19, 4.5)) + W(rect(28, 27, 8, 23, 4)),
    "help-browser org.kde.khelpcenter":
        P(circle(32, 32, 29)) + line("#f6f2fa", "M23 24Q24 15 33 15Q42 16 41 25Q40 30 35 33Q32 35 32 40", 6) + W(circle(32, 50, 4)),
    "haruna":
        P("M12 8Q12 3 17 6L56 28Q61 32 56 36L17 58Q12 61 12 56Z") + L("M24 24Q24 21 27 23L41 31Q43 32 41 33L27 41Q24 43 24 40Z"),
    "kdeconnect":
        D(rect(3, 10, 40, 32, 5)) + P(rect(15, 44, 16, 5, 2)) + L(rect(32, 20, 27, 40, 7)) + P(rect(36, 26, 19, 26, 3)),
    "partitionmanager org.kde.partitionmanager":
        D(rect(4, 14, 56, 36, 9)) + P(circle(27, 32, 13)) + L("M27 32V19A13 13 0 0 1 40 32Z") + W(circle(49, 40, 3.5)),
    "kwalletmanager org.kde.kwalletmanager5":
        D(rect(5, 9, 50, 22, 7)) + P(rect(4, 17, 56, 40, 9)) + L(rect(38, 29, 24, 17, 6)) + D(circle(47, 37.5, 3.5)),
    "utilities-log-viewer org.kde.ksystemlog":
        P(PAGE) + D(FOLD) + "".join(W(circle(18, y, 3)) + line("#f6f2fa", f"M26 {y}H{x}", 4.5) for y, x in ((27, 35), (38, 45), (49, 40))),
    "accessories-character-map org.kde.kcharselect":
        P(rect(5, 5, 54, 54, 12)) + line("#f6f2fa", "M19 47L32 17L45 47M24 37H40", 6),
    "preferences-desktop-emoticons":
        P(circle(32, 32, 29)) + line("#f6f2fa", "M17 28Q22 20 27 28M37 28Q42 20 47 28", 5) +
        line("#f6f2fa", "M21 40Q32 51 43 40", 5),
    "phone smartphone":
        P(rect(15, 3, 34, 58, 9)) + D(rect(20, 11, 24, 39, 3)) + W(rect(26, 54, 12, 3, 1.5)),
    "klipper":
        P(rect(9, 8, 46, 52, 10)) + D(rect(21, 3, 22, 13, 5)) + line("#f6f2fa", "M20 30H44M20 40H44M20 50H34", 5),
    "krfb":
        D(rect(4, 9, 56, 40, 9)) + P(rect(18, 53, 28, 6, 3)) + line("#f6f2fa", "M22 36L40 22M28 21H41V34", 5),
    "applications-other":
        P(rect(6, 6, 23, 23, 7)) + D(rect(35, 6, 23, 23, 7)) + D(rect(6, 35, 23, 23, 7)) + P(circle(46.5, 46.5, 12)),
    "kmenuedit org.kde.kmenuedit":
        P(rect(5, 8, 54, 12, 6)) + L(rect(5, 26, 40, 12, 6)) + D(rect(5, 44, 30, 12, 6)) +
        P("M40 60L42 51L54 39Q57 37 59 39L61 41Q63 43 61 46L49 58Z"),
    "vram-monitor vram-tray":
        "".join(D(rect(x, 3, 5, 58, 2)) for x in (18, 30, 41)) + "".join(D(rect(3, y, 58, 5, 2)) for y in (18, 30, 41)) +
        P(rect(11, 11, 42, 42, 9)) + line("#f6f2fa", "M21 39V32M32 39V22M43 39V28", 6),
}
