#!/usr/bin/env node
// Writes a KDE color scheme for every TurboEngine palette, using the engine's own derivation.
//   node --experimental-strip-types gen-colors.mjs <path to turboengine/themes>
import { readdirSync, readFileSync, writeFileSync, existsSync } from 'node:fs';
import { join, resolve } from 'node:path';
const themes = resolve(process.argv[2] ?? '../../turboengine/themes');
const { buildPalette, tokens } = await import(join(themes, 'engine/src/palette.ts'));

const rgb = (triplet) => {
  const [h, s, l] = triplet.match(/[\d.]+/g).map(Number);
  const a = (s / 100) * Math.min(l / 100, 1 - l / 100);
  const f = (n) => { const k = (n + h / 30) % 12; return Math.round(255 * (l / 100 - a * Math.max(-1, Math.min(k - 3, 9 - k, 1)))); };
  return [f(0), f(8), f(4)].join(',');
};
const section = (name, bg, alt, fg, t) => `[${name}]
BackgroundNormal=${rgb(bg)}
BackgroundAlternate=${rgb(alt)}
ForegroundNormal=${rgb(fg)}
ForegroundInactive=${rgb(t.muted)}
ForegroundActive=${rgb(t.top)}
ForegroundLink=${rgb(t.top)}
ForegroundVisited=${rgb(t.top)}
ForegroundNegative=${rgb(t.bad)}
ForegroundNeutral=${rgb(t.warn)}
ForegroundPositive=${rgb(t.good)}
DecorationFocus=${rgb(t.accent)}
DecorationHover=${rgb(t.accent)}
`;

let n = 0;
for (const dir of readdirSync(join(themes, 'themes'))) {
  const file = join(themes, 'themes', dir, 'theme.json');
  if (!existsSync(file)) continue;
  for (const spec of JSON.parse(readFileSync(file, 'utf8')).palettes ?? []) {
    const t = tokens(buildPalette(spec));
    if (!t.bg) continue;
    const name = 'TurboExpressive' + spec.id.replace(/(^|-)(\w)/g, (_, __, c) => c.toUpperCase());
    const lum = rgb(t.accent).split(',').map((c) => (c / 255 <= 0.04045 ? c / 255 / 12.92 : ((c / 255 + 0.055) / 1.055) ** 2.4)).reduce((s, c, i) => s + c * [0.2126, 0.7152, 0.0722][i], 0);
    const onAccent = 1.05 / (lum + 0.05) >= 3 ? '255,255,255' : rgb(t['accent-fg']);
    const sel = section('Colors:Selection', t.accent, t.accent, t['accent-fg'], t)
      .replace(/Foreground(Normal|Inactive|Active|Link|Visited)=.*/g, `Foreground$1=${onAccent}`);
    writeFileSync(`color-schemes/${name}.colors`, [
      `[General]\nColorScheme=${name}\nName=Turbo Expressive ${spec.label}\n`,
      section('Colors:Window', t.surface, t.raised, t.fg, t),
      section('Colors:View', t.bg, t.surface, t.fg, t),
      section('Colors:Button', t.raised, t.hover, t.fg, t),
      section('Colors:Header', t.surface, t.raised, t.fg, t),
      section('Colors:Tooltip', t.raised, t.raised, t.fg, t),
      section('Colors:Complementary', t.surface, t.raised, t.fg, t),
      sel,
      `[WM]\nactiveBackground=${rgb(t.surface)}\nactiveForeground=${rgb(t.fg)}\ninactiveBackground=${rgb(t.bg)}\ninactiveForeground=${rgb(t.muted)}\n`,
    ].join('\n'));
    n++;
  }
}
console.log(`${n} color schemes written`);
