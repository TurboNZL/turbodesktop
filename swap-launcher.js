// Replaces one launcher widget with another in place, keeping its settings, shortcut and (going to turbo) its favorites.
function swap(from, to) {
  panels().forEach(p => p.widgets(from).forEach(old => {
    var g = old.geometry, key = old.globalShortcut, id = old.id, saved = {};
    ["General", "Appearance"].forEach(group => {
      old.currentConfigGroup = [group];
      saved[group] = {};
      old.configKeys.forEach(k => saved[group][k] = old.readConfig(k));
    });
    old.globalShortcut = "";
    old.remove();
    var w = p.addWidget(to, g.x, g.y, g.width, g.height);
    if (key || to.indexOf("kickoff") >= 0) w.globalShortcut = key || "Alt+F1";
    for (var group in saved) {
      w.currentConfigGroup = [group];
      for (var k in saved[group]) if (k != "favoritesInstance") w.writeConfig(k, saved[group][k]);
    }
    w.currentConfigGroup = ["General"];
    if (to == "turbo.kickoff") w.writeConfig("favoritesInstance", id);
    p.currentConfigGroup = ["General"];
    print(id + " -> " + w.id + " " + w.type + " order=" + p.readConfig("AppletOrder"));
  }));
}
