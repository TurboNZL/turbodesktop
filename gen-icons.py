#!/usr/bin/env python3
"""Writes the Turbo Expressive icon theme. Glyphs are Google's Material Symbols Rounded (Apache-2.0).
Usage: gen-icons.py <.../@material-symbols/svg-400/package/rounded>
Colours follow the KDE scheme. Anything not drawn here (app brands included) comes from Breeze Dark."""
import math, os, re, shutil, sys

SRC = sys.argv[1]
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icons", "turbo-expressive")
STYLE = ('<style id="current-color-scheme" type="text/css">.ColorScheme-Text{color:#f3eef8}.ColorScheme-Highlight{color:#a855f7}'
         '.ColorScheme-HighlightedText{color:#ffffff}.ColorScheme-Background{color:#1d1723}'
         '.ColorScheme-NegativeText{color:#f2606f}.ColorScheme-NeutralText{color:#f59e4b}</style>')

def glyph(name):
    if not os.path.exists(os.path.join(SRC, name + ".svg")):
        name = name.removesuffix("-fill")  # some symbols have no separate filled drawing
    return "".join(re.findall(r' d="([^"]+)"', open(os.path.join(SRC, name + ".svg")).read()))

def put(cls, d, extra=""):
    return f'<path class="ColorScheme-{cls}" fill="currentColor" d="{d}"{extra}/>'

def placed(cls, name, x, y, size, extra=""):
    s = size / 960
    return put(cls, glyph(name), f' transform="translate({x},{y + size}) scale({s:.5f})"{extra}')

def save(context, names, body):
    for n in names.split():
        f = os.path.join(OUT, context, "scalable", n + ".svg")
        os.makedirs(os.path.dirname(f), exist_ok=True)
        open(f, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">{STYLE}{body}</svg>\n')

# ---- shapes ----
def cookie(lobes, depth=0.075, r=30):
    pts = []
    for i in range(240):
        a = i / 240 * 2 * math.pi
        k = r * (1 - depth + depth * math.cos(lobes * a))
        pts.append(f"{32 + k * math.sin(a):.2f} {32 - k * math.cos(a):.2f}")
    return "M" + "L".join(pts) + "Z"
SHAPES = {
    "circle": "M32 3A29 29 0 1 1 31.99 3Z",
    "squircle": "M32 3C55 3 61 9 61 32S55 61 32 61 3 55 3 32 9 3 32 3Z",
    "cookie9": cookie(9), "cookie4": cookie(4, 0.11), "cookie12": cookie(12, 0.06),
    "arch": "M32 3C48 3 59 14 59 30V50Q59 61 48 61H16Q5 61 5 50V30C5 14 16 3 32 3Z",
}

# ---- folders ----
BACK = "M6 16Q6 9 13 9H23Q26 9 28.5 11.5L32 15H51Q58 15 58 22V40H6Z"
BODY = "M4 28Q4 20 12 20H52Q60 20 60 28V46Q60 56 50 56H14Q4 56 4 46Z"
def folder(emblem=None):
    b = put("Highlight", BACK, ' fill-opacity="0.55"') + put("Highlight", BODY)
    if emblem:
        b += placed("HighlightedText", emblem, 21, 27, 22)
    return b
save("places", "folder inode-directory folder-new", folder())
save("places", "folder-open folder-drag-accept document-open-folder", put("Highlight", BACK, ' fill-opacity="0.55"') + put("Highlight", "M10 30Q11 25 17 25H57Q63 25 62 31L58 49Q56 56 49 56H13Q5 56 6 49Z"))
for names, emblem in [
    ("user-home folder-home", "home-fill"), ("user-desktop folder-desktop", "desktop_windows-fill"),
    ("folder-download folder-downloads", "download-fill"), ("folder-documents", "description-fill"),
    ("folder-pictures folder-image folder-images", "image-fill"), ("folder-music folder-sound", "music_note-fill"),
    ("folder-videos folder-video", "movie-fill"), ("folder-games", "sports_esports-fill"), ("folder-code folder-development folder-git", "code"),
    ("folder-network folder-remote network-workgroup", "lan-fill"), ("folder-cloud", "cloud-fill"), ("folder-public folder-publicshare", "group-fill"),
    ("folder-templates", "dashboard-fill"), ("folder-favorites folder-bookmark folder-important", "star-fill"), ("folder-locked folder-encrypted", "lock-fill")]:
    save("places", names, folder(emblem))
save("places", "user-trash", placed("Highlight", "delete-fill", 4, 4, 56))
save("places", "user-trash-full", placed("Highlight", "delete_sweep-fill", 4, 4, 56))

# ---- app tiles ----
for names, shape, g in [
    ("org.kde.dolphin system-file-manager", "squircle", "folder-fill"),
    ("utilities-terminal org.kde.konsole konsole", "squircle", "terminal-fill"),
    ("preferences-system systemsettings org.kde.systemsettings", "cookie9", "settings-fill"),
    ("kate org.kde.kate kwrite org.kde.kwrite accessories-text-editor", "arch", "edit_note-fill"),
    ("plasmadiscover muondiscover", "cookie4", "shopping_bag-fill"),
    ("spectacle org.kde.spectacle", "circle", "screenshot_region"),
    ("gwenview org.kde.gwenview", "cookie12", "image-fill"),
    ("okular org.kde.okular", "arch", "menu_book-fill"),
    ("ark org.kde.ark", "squircle", "folder_zip-fill"),
    ("accessories-calculator org.kde.kcalc kcalc", "cookie4", "calculate-fill"),
    ("utilities-system-monitor org.kde.plasma-systemmonitor", "squircle", "monitoring"),
    ("hwinfo org.kde.kinfocenter", "circle", "info-fill"),
    ("preferences-system-users", "circle", "group-fill"),
    ("system-software-update update-none update-low update-high", "cookie12", "deployed_code_update-fill"),
    ("vram-monitor vram-tray", "cookie9", "memory-fill")]:
    save("apps", names, put("Highlight", SHAPES[shape]) + placed("HighlightedText", g, 15, 15, 34))

# ---- monochrome actions, status, devices ----
def mono(context, table, cls="Text"):
    for line in table.strip().splitlines():
        g, names = line.split(":")
        names = names.split()
        save(context, " ".join(names + [n + "-symbolic" for n in names]), placed(cls, g.strip(), 4, 4, 56))

mono("actions", """
content_copy-fill: edit-copy
content_paste-fill: edit-paste klipper
content_cut-fill: edit-cut
delete-fill: edit-delete trash-empty
undo: edit-undo
redo: edit-redo
edit-fill: edit-rename document-edit edit-entry
search: edit-find system-search search
select_all: edit-select-all
open_in_new: document-open window-new
folder_open-fill: document-open-folder
note_add-fill: document-new
save-fill: document-save
save_as-fill: document-save-as
print-fill: document-print
info-fill: document-properties help-about dialog-information
refresh: view-refresh
close: window-close dialog-close tab-close dialog-cancel edit-clear
check: dialog-ok dialog-ok-apply
add: list-add tab-new
remove: list-remove
arrow_back: go-previous
arrow_forward: go-next
arrow_upward: go-up
arrow_downward: go-down
home-fill: go-home
settings-fill: configure settings-configure
grid_view-fill: view-list-icons
view_list-fill: view-list-details
account_tree-fill: view-list-tree
visibility-fill: view-visible
visibility_off-fill: view-hidden view-restore-hidden
sort: view-sort view-sort-ascending
filter_alt-fill: view-filter
fullscreen: view-fullscreen
zoom_in: zoom-in
zoom_out: zoom-out
link: edit-link insert-link
share-fill: document-share
download-fill: download edit-download
help-fill: help-contents
logout: system-log-out
restart_alt: system-reboot
power_settings_new: system-shutdown
lock-fill: system-lock-screen
bedtime-fill: system-suspend
switch_account-fill: system-switch-user
keep-fill: window-pin pin
more_vert: overflow-menu
menu: application-menu
play_arrow-fill: media-playback-start
pause-fill: media-playback-pause
stop-fill: media-playback-stop
skip_next-fill: media-skip-forward
skip_previous-fill: media-skip-backward
""")
mono("status", """
volume_up-fill: audio-volume-high
volume_down-fill: audio-volume-medium
volume_mute-fill: audio-volume-low
volume_off-fill: audio-volume-muted
mic-fill: audio-input-microphone-high mic-on
mic_off-fill: audio-input-microphone-muted mic-off
bluetooth: preferences-system-bluetooth bluetooth network-bluetooth
bluetooth_disabled: preferences-system-bluetooth-inactive bluetooth-disabled
lan-fill: network-wired network-wired-activated
wifi: network-wireless network-wireless-100 network-wireless-80 network-wireless-connected-100
wifi_2_bar: network-wireless-60 network-wireless-40 network-wireless-connected-50
wifi_1_bar: network-wireless-20 network-wireless-0
notifications-fill: notifications preferences-desktop-notification-bell notification-inactive
notifications_unread-fill: notification-active
notifications_off-fill: notifications-disabled
brightness_6-fill: brightness-high video-display-brightness
keyboard_arrow_up: arrow-up-tray
""")
mono("devices", """
computer-fill: computer
monitor: video-display
hard_drive-fill: drive-harddisk drive-harddisk-solidstate
usb: drive-removable-media drive-removable-media-usb
album-fill: drive-optical media-optical
keyboard-fill: input-keyboard
mouse-fill: input-mouse
sports_esports-fill: input-gaming
headphones-fill: audio-headphones audio-headset
mobile-fill: smartphone phone
print-fill: printer
""")

dirs = ["apps", "places", "actions", "status", "devices"]
index = ("[Icon Theme]\nName=Turbo Expressive\nComment=Material Symbols in your scheme's colours\nInherits=breeze-dark,breeze,hicolor\n"
         "FollowsColorScheme=true\nExample=folder\nDesktopDefault=48\nToolbarDefault=22\nMainToolbarDefault=22\nSmallDefault=16\nPanelDefault=48\nDialogDefault=32\n"
         f"Directories={','.join(d + '/scalable' for d in dirs)}\n")
for d, ctx in zip(dirs, ["Applications", "Places", "Actions", "Status", "Devices"]):
    index += f"\n[{d}/scalable]\nContext={ctx}\nSize=48\nMinSize=8\nMaxSize=512\nType=Scalable\n"
open(os.path.join(OUT, "index.theme"), "w").write(index)
print(sum(len(f) for _, _, f in os.walk(OUT)) - 1, "icons")
