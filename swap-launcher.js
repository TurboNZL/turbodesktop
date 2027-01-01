function swap(from, to) {
  panels().forEach(p => p.widgets(from).forEach(old => {
    var g = old.geometry, key = old.globalShortcut;
    old.globalShortcut = "";
    old.remove();
    var w = p.addWidget(to, g.x, g.y, g.width, g.height);
    w.globalShortcut = key || "Alt+F1";
    if (to == "org.kde.plasma.kickoff") { w.currentConfigGroup = ["General"]; w.writeConfig("icon","start-here-kubuntu"); w.writeConfig("highlightNewlyInstalledApps",false); w.writeConfig("showAppsByName",true); }
    p.currentConfigGroup = ["General"];
    print(w.id + " " + w.type + " order=" + p.readConfig("AppletOrder"));
  }));
}
