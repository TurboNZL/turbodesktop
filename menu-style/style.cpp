// TurboEngine Expressive right-click menus, on top of Breeze (everything else stays Breeze).
// Numbers come from turboengine/themes/themes/expressive/style.css (.bt-menu).
#include <QtWidgets>
#include <QStylePlugin>
#include <cmath>

namespace {
constexpr int pad = 8, outerR = 24, endR = 16, midR = 6, itemH = 40, gap = 2;
// Motion is paint-only, so clicks and keys work from the first frame.
constexpr double openMs = 140, staggerMs = 7, maxStaggerMs = 49, itemMs = 110, hoverMs = 80;

// oklch -> sRGB, as the CSS does it from the accent's hue
QColor oklch(double L, double C, double hue) {
    const double a = C * std::cos(hue), b = C * std::sin(hue);
    const double l = std::pow(L + 0.3963377774 * a + 0.2158037573 * b, 3), m = std::pow(L - 0.1055613458 * a - 0.0638541728 * b, 3),
                 s = std::pow(L - 0.0894841775 * a - 1.2914855480 * b, 3);
    auto g = [](double x) { x = x <= 0.0031308 ? 12.92 * x : 1.055 * std::pow(x, 1 / 2.4) - 0.055; return std::clamp(x, 0.0, 1.0); };
    return QColor::fromRgbF(g(4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s), g(-1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s),
                            g(-0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s));
}
double hueOf(const QColor &c) {
    auto lin = [](double x) { return x <= 0.04045 ? x / 12.92 : std::pow((x + 0.055) / 1.055, 2.4); };
    const double r = lin(c.redF()), g = lin(c.greenF()), b = lin(c.blueF());
    const double l = std::cbrt(0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b), m = std::cbrt(0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b),
                 s = std::cbrt(0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b);
    return std::atan2(0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s, 1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s);
}
QPainterPath box(const QRectF &r, double top, double bottom) {
    QPainterPath p;
    p.moveTo(r.left(), r.top() + top);
    p.arcTo(r.left(), r.top(), 2 * top, 2 * top, 180, -90);
    p.arcTo(r.right() - 2 * top, r.top(), 2 * top, 2 * top, 90, -90);
    p.arcTo(r.right() - 2 * bottom, r.bottom() - 2 * bottom, 2 * bottom, 2 * bottom, 0, -90);
    p.arcTo(r.left(), r.bottom() - 2 * bottom, 2 * bottom, 2 * bottom, 270, -90);
    p.closeSubpath();
    return p;
}
double easeOut(double t) { return 1 - std::pow(1 - std::clamp(t, 0.0, 1.0), 4); }
// a little past the target and back, like the Expressive fast spatial spring
double spring(double t) { t = std::clamp(t, 0.0, 1.0); const double k = 1.1, u = t - 1; return 1 + u * u * ((k + 1) * u + k); }
QColor blend(const QColor &a, const QColor &b, double t) {
    return QColor::fromRgbF(a.redF() + (b.redF() - a.redF()) * t, a.greenF() + (b.greenF() - a.greenF()) * t, a.blueF() + (b.blueF() - a.blueF()) * t);
}
QFont menuFont(QFont f) {
    static const bool roboto = QFontDatabase::families().contains(QStringLiteral("Roboto"));
    if (roboto) f.setFamily(QStringLiteral("Roboto"));
    f.setWeight(QFont::Medium);
    return f;
}

// Lives as a child of each menu: the clock for its unfold, and how far each row is into its hover shape.
class Motion : public QObject {
public:
    explicit Motion(QMenu *m) : QObject(m), menu(m) {
        setObjectName(QStringLiteral("turbo-motion"));
        timer.setTimerType(Qt::PreciseTimer);
        timer.setInterval(3); // fast enough for a 320 Hz screen
        connect(&timer, &QTimer::timeout, this, [this] {
            menu->update();
            if (!menu->isVisible() || (sinceOpen.elapsed() > openMs + maxStaggerMs + itemMs && sinceHover.elapsed() > hoverMs + 20)) timer.stop();
        });
        m->installEventFilter(this);
        sinceOpen.start();
        sinceHover.start();
    }
    bool eventFilter(QObject *, QEvent *e) override {
        if (e->type() == QEvent::Show) { sinceOpen.restart(); rows.clear(); timer.start(); }
        return false;
    }
    double open() const { return sinceOpen.elapsed() / openMs; }
    double item(int index) const { return (sinceOpen.elapsed() - std::min(index * staggerMs, maxStaggerMs)) / itemMs; }
    double hover(const QAction *a, bool hot) {
        Row &r = rows[a];
        const qint64 now = sinceOpen.elapsed();
        if (r.hot != hot) { r = {hot, r.value(now), now}; sinceHover.restart(); timer.start(); }
        return r.value(now);
    }
private:
    struct Row {
        bool hot = false; double from = 0; qint64 at = 0;
        double value(qint64 now) const { return from + ((hot ? 1.0 : 0.0) - from) * easeOut((now - at) / hoverMs); }
    };
    QMenu *menu;
    QTimer timer;
    QElapsedTimer sinceOpen, sinceHover;
    QHash<const QAction *, Row> rows;
};
Motion *motionOf(const QWidget *w) {
    return w ? static_cast<Motion *>(w->findChild<QObject *>(QStringLiteral("turbo-motion"), Qt::FindDirectChildrenOnly)) : nullptr;
}
// the container grows down from its top edge
void unfold(QPainter *p, const QWidget *w) {
    const Motion *m = motionOf(w);
    if (!m || m->open() >= 1) return;
    const double t = spring(m->open()), sx = 0.92 + 0.08 * t, sy = 0.65 + 0.35 * t;
    p->translate(w->width() / 2.0, 0);
    p->scale(sx, sy);
    p->translate(-w->width() / 2.0, 0);
    p->setOpacity(easeOut(m->open() * 2));
}
}

class TurboStyle : public QProxyStyle {
    Q_OBJECT
    Q_CLASSINFO("X-KDE-CustomElements", "true") // keeps Breeze's own extras (e.g. Dolphin's free-space bar)
public:
    TurboStyle() : QProxyStyle(QStringLiteral("breeze")) {}
    using QProxyStyle::polish;
    void polish(QWidget *w) override {
        QProxyStyle::polish(w);
        if (auto *m = qobject_cast<QMenu *>(w)) {
            m->setAttribute(Qt::WA_TranslucentBackground);
            if (!motionOf(m)) new Motion(m);
        }
    }
    int pixelMetric(PixelMetric m, const QStyleOption *o, const QWidget *w) const override {
        if (m == PM_MenuHMargin || m == PM_MenuVMargin) return pad;
        if (m == PM_MenuPanelWidth) return 0;
        return QProxyStyle::pixelMetric(m, o, w);
    }
    QSize sizeFromContents(ContentsType t, const QStyleOption *o, const QSize &s, const QWidget *w) const override {
        const auto *i = qstyleoption_cast<const QStyleOptionMenuItem *>(o);
        if (t != CT_MenuItem || !i) return QProxyStyle::sizeFromContents(t, o, s, w);
        if (i->menuItemType == QStyleOptionMenuItem::Separator && i->text.isEmpty()) return QSize(40, 10);
        const QFontMetrics fm(menuFont(i->font));
        const int text = fm.horizontalAdvance(i->text.section(u'\t', 0, 0));
        const int height = i->menuItemType == QStyleOptionMenuItem::Separator ? 30 : itemH; // a titled separator is a heading
        return QSize(qMax(220, text + i->reservedShortcutWidth + 88), height + gap);
    }
    void drawPrimitive(PrimitiveElement e, const QStyleOption *o, QPainter *p, const QWidget *w) const override {
        if (e == PE_FrameMenu) return;
        if (e == PE_PanelMenu) {
            p->save(); p->setRenderHint(QPainter::Antialiasing);
            unfold(p, w);
            p->fillPath(box(o->rect, outerR, outerR), surface(o->palette, 3));
            p->restore(); return;
        }
        QProxyStyle::drawPrimitive(e, o, p, w);
    }
    void drawControl(ControlElement e, const QStyleOption *o, QPainter *p, const QWidget *w) const override {
        const auto *i = qstyleoption_cast<const QStyleOptionMenuItem *>(o);
        if (e == CE_MenuEmptyArea) return;
        if (e != CE_MenuItem || !i) { QProxyStyle::drawControl(e, o, p, w); return; }
        p->save(); p->setRenderHint(QPainter::Antialiasing);
        unfold(p, w);
        const auto *menu = qobject_cast<const QMenu *>(w);
        const QAction *action = menu ? menu->actionAt(i->rect.center()) : nullptr;
        Motion *motion = motionOf(w);
        const QRectF r = QRectF(i->rect).adjusted(0, gap / 2.0, 0, -gap / 2.0);
        const QColor fg = i->palette.color(QPalette::Active, QPalette::WindowText);
        if (i->menuItemType == QStyleOptionMenuItem::Separator && i->text.isEmpty()) {
            QColor c = fg; c.setAlphaF(0.14f);
            p->setPen(Qt::NoPen); p->setBrush(c);
            p->drawRoundedRect(QRectF(r.left() + 14, r.center().y() - 1, r.width() - 28, 2), 1, 1);
            p->restore(); return;
        }
        if (i->menuItemType == QStyleOptionMenuItem::Separator) { // section heading
            QColor c = fg; c.setAlphaF(0.65f); p->setPen(c);
            QFont f = menuFont(i->font); f.setPointSizeF(f.pointSizeF() * 0.9); p->setFont(f);
            p->drawText(r.adjusted(14, 0, -14, 0), Qt::AlignVCenter | Qt::AlignLeft, i->text);
            p->restore(); return;
        }
        // rows slide into place one after another
        if (motion && action) {
            const double t = motion->item(menu->actions().indexOf(const_cast<QAction *>(action)));
            if (t < 1) { p->translate(0, -8 * (1 - spring(t))); p->setOpacity(p->opacity() * easeOut(t)); }
        }
        const bool on = i->state & State_Enabled, hot = on && (i->state & State_Selected), down = hot && (i->state & State_Sunken);
        const bool checked = i->checkType != QStyleOptionMenuItem::NotCheckable && i->checked;
        const bool dark = isDark(i->palette);
        const double h = hueOf(i->palette.color(QPalette::Highlight));
        QColor bg = surface(i->palette, 2), ink = fg;
        if (checked) {
            bg = oklch(dark ? 0.40 : 0.90, dark ? 0.10 : 0.06, h);
            ink = oklch(dark ? 0.93 : 0.26, dark ? 0.05 : 0.10, h);
        }
        if (!on) ink.setAlphaF(0.4f);
        const double t = motion && action ? motion->hover(action, hot) : (hot ? 1.0 : 0.0);
        bg = blend(bg, blend(surface(i->palette, 2), i->palette.color(QPalette::Highlight), checked ? 0.4 : 0.2), t);
        // first and last items take the container's curve; hovering morphs into a pill
        const bool first = i->rect.top() <= pad, last = w && i->rect.bottom() >= w->height() - pad - 1;
        const double pill = down ? 10 : r.height() / 2;
        auto morph = [&](double rest) { return rest + (pill - rest) * t; };
        p->fillPath(box(r, morph(first ? endR : midR), morph(last ? endR : midR)), bg);

        const bool rtl = i->direction == Qt::RightToLeft;
        auto at = [&](double x, double wd) { return QStyle::visualRect(i->direction, i->rect, QRect(int(r.left() + x), int(r.top()), int(wd), int(r.height()))); };
        const int flags = Qt::AlignVCenter | Qt::TextSingleLine | Qt::TextShowMnemonic | (rtl ? Qt::AlignRight : Qt::AlignLeft);
        if (checked) {
            const QRectF c = at(12, 18);
            p->setPen(QPen(ink, 2, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
            p->drawPolyline(QPolygonF{c.center() + QPointF(-6, 0), c.center() + QPointF(-2, 4), c.center() + QPointF(6, -4)});
        } else if (!i->icon.isNull()) {
            const QRect c = at(12, 18);
            i->icon.paint(p, c, Qt::AlignCenter, on ? QIcon::Normal : QIcon::Disabled);
        }
        const QStringList parts = i->text.split(u'\t');
        p->setFont(menuFont(i->font)); p->setPen(ink);
        p->drawText(at(40, r.width() - 64), flags, parts.value(0));
        if (parts.size() > 1) {
            QColor q = ink; q.setAlphaF(ink.alphaF() * 0.65f); p->setPen(q);
            p->drawText(at(0, r.width() - 14), Qt::AlignVCenter | (rtl ? Qt::AlignLeft : Qt::AlignRight), parts.at(1));
        }
        if (i->menuItemType == QStyleOptionMenuItem::SubMenu) {
            const QPointF c = QRectF(at(r.width() - 26, 14)).center();
            const double d = rtl ? -1 : 1;
            p->setPen(QPen(ink, 2, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
            p->drawPolyline(QPolygonF{c + QPointF(-2 * d, -4), c + QPointF(2 * d, 0), c + QPointF(-2 * d, 4)});
        }
        p->restore();
    }
private:
    static bool isDark(const QPalette &p) { return p.color(QPalette::Window).lightnessF() < 0.5; }
    static QColor surface(const QPalette &p, int step) {
        const double h = hueOf(p.color(QPalette::Highlight));
        if (isDark(p)) return step == 3 ? oklch(0.32, 0.018, h) : oklch(0.27, 0.014, h);
        return step == 3 ? oklch(0.90, 0.015, h) : oklch(0.925, 0.011, h);
    }
};

class TurboPlugin : public QStylePlugin {
    Q_OBJECT
    Q_PLUGIN_METADATA(IID QStyleFactoryInterface_iid FILE "style.json")
public:
    QStyle *create(const QString &key) override { return key.compare(u"TurboExpressive", Qt::CaseInsensitive) == 0 ? new TurboStyle : nullptr; }
};
#include "style.moc"
