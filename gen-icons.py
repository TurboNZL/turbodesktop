#!/usr/bin/env python3
"""Writes the Turbo Expressive icon theme. Glyphs are Google's Material Symbols Rounded (Apache-2.0).
Usage: gen-icons.py <.../@material-symbols/svg-400/package/rounded>
Colours follow the KDE scheme. Anything not drawn here (app brands included) comes from Breeze Dark."""
import math, os, re, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
from app_icons import APPS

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

# ---- apps: our own flat drawings (app_icons.py); other programs keep their own ----
for names, body in APPS.items():
    save("apps", names, body)

# ---- monochrome actions, status, devices ----
def mono(context, table, cls="Text"):
    taken = {n for k in APPS for n in k.split()}
    for line in table.strip().splitlines():
        g, names = line.split(":")
        every = names.split()
        names = [n for n in every if context == "apps" or n not in taken or n.startswith("preferences-system")]
        split = [n + "-symbolic" for n in every if n not in names]
        if split:
            save(context, " ".join(split), placed(cls, g.strip(), 4, 4, 56))
        if not names:
            continue
        save(context, " ".join(names + [n + "-symbolic" for n in names if not n.endswith("-symbolic")]), placed(cls, g.strip(), 4, 4, 56))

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
mobile-fill: smartphone-symbolic phone-symbolic
print-fill: printer
""")

# ---- the launcher button: four Expressive shapes ----
def flower(x, y, r):
    pts = [(x + r * (0.88 + 0.12 * math.cos(6 * a / 80 * 2 * math.pi)) * math.sin(a / 80 * 2 * math.pi),
            y - r * (0.88 + 0.12 * math.cos(6 * a / 80 * 2 * math.pi)) * math.cos(a / 80 * 2 * math.pi)) for a in range(80)]
    return "M" + "L".join(f"{px:.2f} {py:.2f}" for px, py in pts) + "Z"
MARK = "".join(put("Highlight", d) for d in (
    "M6 17a12 12 0 1 0 24 0a12 12 0 1 0-24 0Z", "M40 5H54Q59 5 59 10V24Q59 29 54 29H40Q35 29 35 24V10Q35 5 40 5Z",
    "M11 35H25Q30 35 30 40V54Q30 59 25 59H11Q6 59 6 54V40Q6 35 11 35Z", flower(47, 47, 13.5)))
save("apps", " ".join(n + s for n in "start-here start-here-kde start-here-kde-plasma start-here-kubuntu".split() for s in ("", "-symbolic")), MARK)

# ---- launcher categories ----
mono("categories", """
apps: applications-all
widgets-fill: applications-other applications-accessories
construction-fill: applications-utilities
code: applications-development applications-development-web applications-development-translation
school-fill: applications-education applications-education-language applications-education-mathematics applications-education-miscellaneous
science-fill: applications-science
sports_esports-fill: applications-games applications-games-arcade applications-games-board applications-games-card applications-games-logic applications-games-strategy
palette-fill: applications-graphics
language: applications-internet applications-network
play_circle-fill: applications-multimedia
work-fill: applications-office
settings-fill: applications-system preferences-system
toys-fill: applications-toys applications-games-children
accessibility_new: preferences-desktop-accessibility
devices-fill: preferences-desktop-peripherals
star-fill: bookmarks favorite
history: document-open-recent
computer-fill: compass
""")


# ---- System Settings pages: flat purple, like the other KDE apps. Their "-symbolic" tray versions stay white ----
KCM = """
mouse: preferences-desktop-mouse
keyboard: preferences-desktop-keyboard
keyboard_command_key: preferences-desktop-keyboard-shortcut preferences-web-browser-shortcuts
touchpad_mouse: preferences-desktop-touchpad
touch_app: preferences-desktop-touchscreen
draw: preferences-desktop-tablet
sports_esports: preferences-desktop-gaming
volume_up: preferences-desktop-sound
desktop_windows: preferences-desktop-display preferences-desktop-display-randr
palette: preferences-desktop-display-color preferences-desktop-color
accessibility_new: preferences-desktop-accessibility
bluetooth: preferences-system-bluetooth
print: preferences-devices-printer
bolt: preferences-desktop-thunderbolt
format_paint: preferences-desktop-theme-global preferences-desktop-plasma-theme
widgets: preferences-desktop-theme-applications
web_asset: preferences-desktop-theme-windowdecorations preferences-system-windows
category: preferences-desktop-icons
arrow_selector_tool: preferences-desktop-cursors
text_fields: preferences-desktop-font
font_download: preferences-desktop-font-installer
wallpaper: preferences-desktop-wallpaper
rocket_launch: preferences-system-splash
login: preferences-system-login
animation: preferences-desktop-animations
flare: preferences-desktop-effects
tab: preferences-system-tabbox
ads_click: preferences-system-windows-actions
grid_view: preferences-desktop-virtual
space_dashboard: preferences-desktop-activities
search: preferences-desktop-baloo plasma-search
language: preferences-desktop-locale
schedule: preferences-system-time
group: preferences-system-users
key: preferences-desktop-user-password
apps: preferences-desktop-default-applications
file_present: preferences-desktop-filetype-association
notifications: preferences-desktop-notification preferences-desktop-notification-bell
battery_charging_full: preferences-system-power-management
lan: preferences-system-network preferences-system-network-connection
vpn_lock: preferences-system-network-proxy
security: preferences-security-firewall
feedback: preferences-desktop-feedback
settings_power: preferences-system-session-services
hard_drive: preferences-smart-status
tune: preferences-desktop
"""
for line in KCM.strip().splitlines():
    g, names = line.split(": ")
    try:
        body = placed("Highlight", g + "-fill", 4, 4, 56)
    except (OSError, KeyError):
        body = placed("Highlight", g, 4, 4, 56)
    save("apps", names, body)

# ---- drawn by hand, to weigh the same as the solid glyphs around them ----
def line(d, w=7):
    return (f'<path class="ColorScheme-Text" fill="none" stroke="currentColor" stroke-width="{w}" '
            f'stroke-linecap="round" stroke-linejoin="round" d="{d}"/>')
def solid(d):
    return f'<path class="ColorScheme-Text" fill="currentColor" d="{d}"/>'
def draw(context, names, body):
    save(context, " ".join(n + x for n in names.split() for x in ("", "-symbolic")), body)
CONE = solid("M9 22h8l11-11c2.500-2.500 6-.800 6 2.700v36.600c0 3.500-3.500 5.200-6 2.700L17 42H9a4 4 0 0 1-4-4V26a4 4 0 0 1 4-4z")
NEAR, FAR = line("M42 24.500a10.500 10.500 0 0 1 0 15", 6), line("M48.500 16.500a21.500 21.500 0 0 1 0 31", 6)
draw("status", "audio-volume-high", CONE + NEAR + FAR)
draw("status", "audio-volume-medium", CONE + NEAR)
draw("status", "audio-volume-low", CONE)
draw("status", "audio-volume-muted", CONE + line("M43 25l14 14M57 25L43 39", 6))
for turn, way in ((0, "up"), (90, "right"), (180, "down"), (270, "left")):
    draw("actions", "arrow-" + way, f'<g transform="rotate({turn} 32 32)">{line("M15 40L32 23L49 40", 8)}</g>')
RESTART = line("M32 13a20 20 0 1 1-18.800 13.200") + solid("M34 3.500v19L20 13z")
def dotted(body):
    """KDE's blue "needs attention" dot, ringed in the panel colour"""
    return (body + '<circle class="ColorScheme-Background" fill="currentColor" cx="49" cy="49" r="15"/>'
            '<circle fill="#3daee9" cx="49" cy="49" r="11.500"/>')
BUG = placed("Text", "bug_report-fill", 4, 4, 56)
# The tray adds "-symbolic" to whatever a program asks for, so that version carries the dot and the plain one
# (menus, the logout screen) does not. "turbo-restart" is the launcher's own name for a plain Restart button.
for context in ("actions", "status"):
    save(context, "system-reboot turbo-restart", RESTART)
    save(context, "system-reboot-symbolic system-reboot-update system-reboot-update-symbolic", dotted(RESTART))
draw("status", "update-low update-high update-none", dotted(placed("Text", "system_update_alt", 4, 4, 56)))
save("status", "tools-report-bug", BUG)
save("status", "tools-report-bug-symbolic", dotted(BUG))

# ---- system tray and "Status and Notifications" ----
mono("status", """
content_paste-fill: klipper edit-paste
usb: device-notifier
play_circle-fill: media-playback-playing
pause_circle-fill: media-playback-paused
nightlight-fill: redshift-status-on night-light
light_mode-fill: redshift-status-off night-light-disabled
mobile-fill: kdeconnect kdeconnectindicator kdeconnect-tray
encrypted-fill: plasmavault
print-fill: printer printer-symbolic
videocam-fill: camera-on camera-video camera-web
videocam_off-fill: camera-off camera-disabled
mic-fill: microphone-sensitivity-high audio-input-microphone
keyboard-fill: input-keyboard preferences-desktop-keyboard keyboard-layout
keyboard_capslock: input-caps-on
rocket_launch-fill: battery-profile-performance
speed-fill: speedometer battery-profile-balanced
eco-fill: battery-profile-powersave
battery_full: battery preferences-system-power-management battery-100
battery_5_bar: battery-080 battery-070
battery_3_bar: battery-060 battery-050 battery-040
battery_2_bar: battery-030 battery-020
battery_alert: battery-010 battery-000 battery-low battery-caution
battery_charging_full: battery-charging battery-100-charging
desktop_windows-fill: preferences-desktop-display-randr preferences-desktop-display video-display-symbolic
keep_off-fill: window-unpin unpin
edit_note-fill: kate-symbolic kwrite-symbolic
system_update_alt: system-software-update
accessibility_new: accessibility
screen_share: krfb
cloud_upload-fill: kup
vpn_key-fill: network-vpn
flight: network-flightmode-on
keyboard_arrow_down: arrow-down-tray
thermostat: sensors-temperature
cloud-fill: weather-clouds
sunny-fill: weather-clear
rainy: weather-showers
""")

dirs = ["apps", "places", "actions", "status", "devices", "categories"]
index = ("[Icon Theme]\nName=Turbo Expressive\nComment=Material Symbols in your scheme's colours\nInherits=breeze-dark,breeze,hicolor\n"
         "FollowsColorScheme=true\nExample=folder\nDesktopDefault=48\nToolbarDefault=22\nMainToolbarDefault=22\nSmallDefault=16\nPanelDefault=48\nDialogDefault=32\n"
         f"Directories={','.join(d + '/scalable' for d in dirs)}\n")
for d, ctx in zip(dirs, ["Applications", "Places", "Actions", "Status", "Devices", "Categories"]):
    index += f"\n[{d}/scalable]\nContext={ctx}\nSize=48\nMinSize=8\nMaxSize=512\nType=Scalable\n"
open(os.path.join(OUT, "index.theme"), "w").write(index)
print(sum(len(f) for _, _, f in os.walk(OUT)) - 1, "icons")
