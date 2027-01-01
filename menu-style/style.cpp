// TurboEngine Expressive right-click menus, on top of Breeze (everything else stays Breeze).
// Numbers come from turboengine/themes/themes/expressive/style.css (.bt-menu).
#include <QDir>
#include <QFile>
#include <QtWidgets>
#include <QStylePlugin>
#include <cmath>

using namespace Qt::StringLiterals;

namespace {
constexpr int pad = 6, outerR = 18, endR = 12, midR = 5, itemH = 30, gap = 2;
// Motion is paint-only, so clicks and keys work from the first frame.
// These are at the default of System Settings' animation slider, which scales them (all the way = instant).
constexpr double openMs = 190, hoverMs = 110;
double speed() {
    static QElapsedTimer age;
    static double factor = 1;
    if (!age.isValid() || age.elapsed() > 1000) {
        age.restart();
        const QString dir = QStandardPaths::writableLocation(QStandardPaths::GenericConfigLocation);
        QVariant v = QSettings(dir + u"/kdeglobals", QSettings::IniFormat).value(u"KDE/AnimationDurationFactor");
        if (!v.isValid()) v = QSettings(dir + u"/kdedefaults/kdeglobals", QSettings::IniFormat).value(u"KDE/AnimationDurationFactor");
        factor = v.isValid() ? std::max(0.0, v.toDouble()) : 1.0;
    }
    return std::max(factor, 0.001);
}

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
// The real Breeze, loaded by path: our plugin also answers to "Breeze" (see create), so asking by name would loop.
QStyle *realBreeze() {
    static QPluginLoader loader(QLibraryInfo::path(QLibraryInfo::PluginsPath) + u"/styles/breeze6.so"_s);
    auto *factory = qobject_cast<QStylePlugin *>(loader.instance());
    return factory ? factory->create(u"breeze"_s) : QStyleFactory::create(u"fusion"_s);
}
double easeOut(double t) { return 1 - std::pow(1 - std::clamp(t, 0.0, 1.0), 4); }
QColor blend(const QColor &a, const QColor &b, double t) {
    return QColor::fromRgbF(a.redF() + (b.redF() - a.redF()) * t, a.greenF() + (b.greenF() - a.greenF()) * t, a.blueF() + (b.blueF() - a.blueF()) * t);
}
QFont menuFont(QFont f) {
    static const bool roboto = QFontDatabase::families().contains(QStringLiteral("Roboto"));
    if (roboto) f.setFamily(QStringLiteral("Roboto"));
    f.setStyleName(QString()); // KDE's font carries "Regular" here, which silently overrides the weight
    f.setWeight(QFont::Medium);
    return f;
}

// Lives as a child of each menu: its opening animation, and how far each row is into its hover shape.
// Opening draws one picture of the finished menu growing and fading in, so nothing is half-built and text never wobbles.
// It is paint only: clicks and keys work from the first frame.
class Motion : public QObject {
public:
    explicit Motion(QMenu *m) : QObject(m), menu(m) {
        setObjectName(QStringLiteral("turbo-motion"));
        timer.setTimerType(Qt::PreciseTimer);
        timer.setInterval(3); // fast enough for a 320 Hz screen
        connect(&timer, &QTimer::timeout, this, [this] {
            menu->update();
            if (!menu->isVisible() || (sinceOpen.elapsed() > openMs * speed() && sinceHover.elapsed() > (hoverMs + 20) * speed())) {
                picture = QPixmap();
                timer.stop();
            }
        });
        m->installEventFilter(this);
        sinceOpen.start();
        sinceHover.start();
    }
    bool eventFilter(QObject *, QEvent *e) override {
        if (e->type() == QEvent::Show) {
            rows.clear();
            picture = QPixmap();
            capturing = true;
            picture = menu->grab();
            capturing = false;
            sinceOpen.restart();
            timer.start();
        } else if (e->type() == QEvent::Paint && !capturing && !picture.isNull() && sinceOpen.elapsed() < openMs * speed()) {
            const double t = sinceOpen.elapsed() / (openMs * speed()), k = easeOut(t);
            // menus opened upwards (a bottom panel) grow from their bottom edge
            const double from = QCursor::pos().y() > menu->geometry().center().y() ? menu->height() : 0;
            QPainter p(menu);
            p.setRenderHint(QPainter::SmoothPixmapTransform);
            p.setOpacity(easeOut(t * 1.4));
            p.translate(menu->width() / 2.0, from);
            p.scale(0.9 + 0.1 * k, 0.7 + 0.3 * k);
            p.translate(-menu->width() / 2.0, -from);
            p.drawPixmap(0, 0, picture);
            return true;
        }
        return false;
    }
    double hover(const QAction *a, bool hot) {
        Row &r = rows[a];
        const qint64 now = sinceOpen.elapsed();
        if (r.hot != hot) { r = {hot, r.value(now), now}; sinceHover.restart(); timer.start(); }
        return r.value(now);
    }
private:
    struct Row {
        bool hot = false; double from = 0; qint64 at = 0;
        double value(qint64 now) const { return from + ((hot ? 1.0 : 0.0) - from) * easeOut((now - at) / (hoverMs * speed())); }
    };
    QMenu *menu;
    QTimer timer;
    QElapsedTimer sinceOpen, sinceHover;
    QPixmap picture;
    bool capturing = false;
    QHash<const QAction *, Row> rows;
};
Motion *motionOf(const QWidget *w) {
    return w ? static_cast<Motion *>(w->findChild<QObject *>(QStringLiteral("turbo-motion"), Qt::FindDirectChildrenOnly)) : nullptr;
}
// The row touching this one above (-1) or below (+1): none across a separator or a heading.
const QAction *touching(const QMenu *menu, const QAction *a, int step) {
    if (!menu || !a) return nullptr;
    const QList<QAction *> all = menu->actions();
    for (int i = all.indexOf(const_cast<QAction *>(a)) + step; i >= 0 && i < all.size(); i += step) {
        if (!all[i]->isVisible()) continue;
        return all[i]->isSeparator() ? nullptr : all[i];
    }
    return nullptr;
}
}

// off unless hand-cursor.sh on has left this file behind
static bool handOnButtons() {
    static const bool on = QFile::exists(QDir::homePath() + u"/.config/turbodesktop-hand"_s);
    return on;
}

class TurboStyle : public QProxyStyle {
    Q_OBJECT
    Q_CLASSINFO("X-KDE-CustomElements", "true") // keeps Breeze's own extras (e.g. Dolphin's free-space bar)
public:
    TurboStyle() : QProxyStyle(realBreeze()) {}
    using QProxyStyle::polish;
    void polish(QWidget *w) override {
        QProxyStyle::polish(w);
        if (auto *m = qobject_cast<QMenu *>(w)) {
            m->setAttribute(Qt::WA_TranslucentBackground);
            if (!motionOf(m)) new Motion(m);
        }
        if (qobject_cast<QToolButton *>(w) || qobject_cast<QAbstractButton *>(w) || qobject_cast<QSlider *>(w) || qobject_cast<QScrollBar *>(w) || qobject_cast<QTabBar *>(w)) w->setAttribute(Qt::WA_Hover);
        // cursors: two arrows over a slider, a pointing hand over anything clicked (unless the app chose its own)
        if (auto *s = qobject_cast<QSlider *>(w)) {
            if (!s->testAttribute(Qt::WA_SetCursor)) s->setCursor(s->orientation() == Qt::Horizontal ? Qt::SizeHorCursor : Qt::SizeVerCursor);
        } else if (handOnButtons() && (qobject_cast<QAbstractButton *>(w) || qobject_cast<QComboBox *>(w) || qobject_cast<QTabBar *>(w)) && !w->testAttribute(Qt::WA_SetCursor)) {
            w->setCursor(Qt::PointingHandCursor);
        }
        if (auto *bar = qobject_cast<QProgressBar *>(w); bar && !bar->findChild<QTimer *>(u"turbo-wave"_s, Qt::FindDirectChildrenOnly)) {
            auto *t = new QTimer(bar);
            t->setObjectName(u"turbo-wave"_s);
            connect(t, &QTimer::timeout, bar, [bar] { if (bar->isVisible() && bar->value() > bar->minimum() && bar->value() < bar->maximum()) bar->update(); });
            t->start(8);
        }
    }
    int pixelMetric(PixelMetric m, const QStyleOption *o, const QWidget *w) const override {
        if (m == PM_MenuHMargin || m == PM_MenuVMargin) return pad;
        if (m == PM_MenuPanelWidth) return 0;
        return QProxyStyle::pixelMetric(m, o, w);
    }
    QSize sizeFromContents(ContentsType t, const QStyleOption *o, const QSize &s, const QWidget *w) const override {
        const auto *i = qstyleoption_cast<const QStyleOptionMenuItem *>(o);
        if (t == CT_ComboBox && !w) return QProxyStyle::sizeFromContents(t, o, s, w) + QSize(32, 0); // QML: room for its list's padding
        if (t != CT_MenuItem || !i) return QProxyStyle::sizeFromContents(t, o, s, w);
        if (i->menuItemType == QStyleOptionMenuItem::Separator && i->text.isEmpty()) return QSize(40, 8);
        const QFontMetrics fm(menuFont(i->font));
        const int text = fm.horizontalAdvance(i->text.section(u'\t', 0, 0));
        const int height = i->menuItemType == QStyleOptionMenuItem::Separator ? 22 : itemH; // a titled separator is a heading
        return QSize(qMax(220, text + i->reservedShortcutWidth + 88), height + gap);
    }
    void drawPrimitive(PrimitiveElement e, const QStyleOption *o, QPainter *p, const QWidget *w) const override {
        if (e == PE_FrameMenu) return;
        // ---- file managers and other lists (Dolphin) ----
        if (e == PE_PanelItemViewItem) {
            const auto *v = qstyleoption_cast<const QStyleOptionViewItem *>(o);
            const bool sel = o->state & State_Selected, over = (o->state & State_MouseOver) && (o->state & State_Enabled);
            if (v && (sel || over)) {
                p->save(); p->setRenderHint(QPainter::Antialiasing);
                QColor c = o->palette.color(QPalette::Highlight); c.setAlphaF(sel ? (over ? 0.46f : 0.36f) : 0.18f);
                // cells of one row join: only the row's outer ends are rounded, so touching corners meet
                const bool left = v->viewItemPosition == QStyleOptionViewItem::Middle || v->viewItemPosition == QStyleOptionViewItem::End;
                const bool right = v->viewItemPosition == QStyleOptionViewItem::Middle || v->viewItemPosition == QStyleOptionViewItem::Beginning;
                QRectF r = QRectF(o->rect).adjusted(0, 1, 0, -1);
                const double rad = std::min(14.0, r.height() / 2);
                p->setClipRect(r);
                p->fillPath(box(r.adjusted(left ? -rad : 0, 0, right ? rad : 0, 0), rad, rad), c);
                p->restore(); return;
            }
        }
        if (e == PE_FrameFocusRect && w && w->inherits("QAbstractItemView")) return;
        // Dolphin's location bar and floating status bar
        if ((e == PE_FrameLineEdit || e == PE_PanelLineEdit || e == PE_Frame) && w && (w->inherits("KUrlNavigator") || w->inherits("DolphinStatusBar"))) {
            p->save(); p->setRenderHint(QPainter::Antialiasing);
            const QRectF r = QRectF(o->rect).adjusted(1, 1, -1, -1);
            const double rad = r.height() / 2;
            p->fillPath(box(r, rad, rad), surface(o->palette, 2));
            if (o->state & State_HasFocus) p->strokePath(box(r, rad, rad), QPen(o->palette.color(QPalette::Highlight), 2));
            p->restore(); return;
        }
        const bool on = o->state & State_Enabled, hot = on && (o->state & State_MouseOver), down = o->state & State_Sunken, checked = o->state & State_On;
        const QColor accent = o->palette.color(QPalette::Highlight);
        if (e == PE_PanelButtonCommand) {
            const auto *b = qstyleoption_cast<const QStyleOptionButton *>(o);
            const bool flat = b && (b->features & QStyleOptionButton::Flat);
            const bool primary = checked || (b && (b->features & QStyleOptionButton::DefaultButton));
            if (flat && !hot && !down && !checked) return;
            p->save(); p->setRenderHint(QPainter::Antialiasing);
            QColor bg = surface(o->palette, 3);
            if (primary) bg = blend(bg, accent, 0.45);
            if (hot) bg = blend(bg, accent, 0.2);
            const QRectF r = QRectF(o->rect).adjusted(1, 1, -1, -1);
            const double radius = down || checked ? std::min(12.0, r.height() / 2) : r.height() / 2; // round, squares off when pressed
            p->setOpacity(on ? 1 : 0.4);
            p->fillPath(box(r, radius, radius), bg);
            if (o->state & State_HasFocus && o->state & State_KeyboardFocusChange) p->strokePath(box(r, radius, radius), QPen(accent, 2));
            p->restore(); return;
        }
        if (e == PE_PanelButtonTool) {
            if (!hot && !down && !checked) { if (o->state & State_AutoRaise) return; }
            p->save(); p->setRenderHint(QPainter::Antialiasing);
            QColor c = accent; c.setAlphaF(down ? 0.42f : checked ? 0.32f : hot ? 0.2f : 0.0f);
            if (!(o->state & State_AutoRaise) && !down && !checked && !hot) c = surface(o->palette, 3);
            const QRectF r = QRectF(o->rect).adjusted(1, 1, -1, -1);
            const double rad = down || checked ? std::min(10.0, r.height() / 2) : r.height() / 2;
            p->fillPath(box(r, rad, rad), c);
            p->restore(); return;
        }
        if (e == PE_PanelLineEdit) {
            const auto *f = qstyleoption_cast<const QStyleOptionFrame *>(o);
            if (f && f->lineWidth > 0) {
                p->save(); p->setRenderHint(QPainter::Antialiasing);
                const QRectF r = QRectF(o->rect).adjusted(1, 1, -1, -1);
                const double rad = w ? r.height() / 2 : std::min(10.0, r.height() / 2); // QML fields pad too little for a full pill
                p->fillPath(box(r, rad, rad), surface(o->palette, 2));
                if (o->state & State_HasFocus) p->strokePath(box(r, rad, rad), QPen(accent, 2));
                p->restore(); return;
            }
        }
        if (e == PE_IndicatorCheckBox || e == PE_IndicatorRadioButton) {
            const bool radio = e == PE_IndicatorRadioButton, partial = o->state & State_NoChange;
            p->save(); p->setRenderHint(QPainter::Antialiasing);
            p->setOpacity(on ? 1 : 0.4);
            const double side = std::min(o->rect.width(), o->rect.height()) - 2;
            QRectF r(0, 0, side, side); r.moveCenter(QRectF(o->rect).center());
            const QColor edge = hot || checked || partial ? accent : blend(o->palette.color(QPalette::Window), o->palette.color(QPalette::WindowText), 0.55);
            const double radius = radio ? side / 2 : 5;
            if (!radio && (checked || partial)) p->fillPath(box(r, radius, radius), accent);
            else p->strokePath(box(r.adjusted(1, 1, -1, -1), radius - 1, radius - 1), QPen(edge, 2));
            if (radio && checked) { p->setPen(Qt::NoPen); p->setBrush(accent); p->drawEllipse(r.center(), side * 0.27, side * 0.27); }
            if (!radio && (checked || partial)) {
                p->setPen(QPen(o->palette.color(QPalette::HighlightedText), 2, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
                const QPointF c = r.center(); const double k = side / 18;
                if (partial) p->drawLine(c + QPointF(-4 * k, 0), c + QPointF(4 * k, 0));
                else p->drawPolyline(QPolygonF{c + QPointF(-4.5 * k, 0), c + QPointF(-1.5 * k, 3 * k), c + QPointF(4.5 * k, -3.5 * k)});
            }
            p->restore(); return;
        }
        if (e == PE_PanelMenu) {
            p->save(); p->setRenderHint(QPainter::Antialiasing);
            p->fillPath(box(o->rect, outerR, outerR), surface(o->palette, 3));
            p->restore(); return;
        }
        QProxyStyle::drawPrimitive(e, o, p, w);
    }
    void drawControl(ControlElement e, const QStyleOption *o, QPainter *p, const QWidget *w) const override {
        if (const auto *b = qstyleoption_cast<const QStyleOptionButton *>(o); e == CE_PushButtonBevel && b) {
            proxy()->drawPrimitive(PE_PanelButtonCommand, b, p, w);
            if (b->features & QStyleOptionButton::HasMenu) {
                QStyleOptionButton arrow = *b;
                arrow.rect = QRect(b->rect.right() - 16, b->rect.center().y() - 5, 10, 10);
                proxy()->drawPrimitive(PE_IndicatorArrowDown, &arrow, p, w);
            }
            return;
        }
        const auto *i = qstyleoption_cast<const QStyleOptionMenuItem *>(o);
        if (e == CE_MenuEmptyArea) return;
        if (e == CE_TabBarTabShape) {
            const auto *t = qstyleoption_cast<const QStyleOptionTab *>(o);
            if (t && (t->shape == QTabBar::RoundedNorth || t->shape == QTabBar::RoundedSouth)) {
                p->save(); p->setRenderHint(QPainter::Antialiasing);
                const bool sel = o->state & State_Selected, over = o->state & State_MouseOver;
                QColor c = sel || over ? o->palette.color(QPalette::Highlight) : o->palette.color(QPalette::WindowText);
                c.setAlphaF(sel ? 0.34f : over ? 0.18f : 0.06f);
                const QRectF r = QRectF(o->rect).adjusted(2, 3, -2, -3);
                p->fillPath(box(r, r.height() / 2, r.height() / 2), c);
                p->restore(); return;
            }
        }
        if (const auto *bar = qstyleoption_cast<const QStyleOptionProgressBar *>(o);
            bar && (e == CE_ProgressBar || e == CE_ProgressBarGroove || e == CE_ProgressBarContents) && !bar->textVisible && (o->state & State_Horizontal) && bar->maximum > bar->minimum) {
            if (e == CE_ProgressBarGroove) return; // drawn with the contents, so the two never overlap
            // Breeze draws CE_ProgressBar without calling back into us, so take that one too
            p->save(); p->setRenderHint(QPainter::Antialiasing);
            const QRectF r = QRectF(o->rect);
            const double t = double(bar->progress - bar->minimum) / (bar->maximum - bar->minimum);
            const bool rtl = (o->direction == Qt::RightToLeft) != bar->invertedAppearance;
            if (rtl) { p->translate(2 * r.center().x(), 0); p->scale(-1, 1); }
            const double y = r.center().y(), left = r.left() + 2, right = r.right() - 2, end = left + (right - left) * std::clamp(t, 0.0, 1.0);
            const double amp = t >= 1 ? 0 : std::min(3.0, r.height() / 2 - 2);
            static QElapsedTimer clock; if (!clock.isValid()) clock.start();
            const double phase = std::fmod(clock.elapsed() / 1000.0 * 2 * M_PI * 1.2, 2 * M_PI);
            QPainterPath wave;
            wave.moveTo(left, y + amp * std::sin(-phase));
            for (double x = left + 1; x <= end; x += 1) wave.lineTo(x, y + amp * std::sin((x - left) / 24.0 * 2 * M_PI - phase));
            if (end + 8 < right) p->strokePath([&] { QPainterPath q; q.moveTo(end + 8, y); q.lineTo(right, y); return q; }(), QPen(surface(o->palette, 3), 4, Qt::SolidLine, Qt::RoundCap));
            if (end > left) p->strokePath(wave, QPen(o->palette.color(QPalette::Highlight), 4, Qt::SolidLine, Qt::RoundCap, Qt::RoundJoin));
            p->restore(); return;
        }
        if (e != CE_MenuItem || !i) { QProxyStyle::drawControl(e, o, p, w); return; }
        p->save(); p->setRenderHint(QPainter::Antialiasing);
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
            QFont f = menuFont(i->font); f.setWeight(QFont::DemiBold); f.setPointSizeF(f.pointSizeF() * 0.9); p->setFont(f);
            p->drawText(r.adjusted(14, 0, -14, 0), Qt::AlignVCenter | Qt::AlignLeft, i->text);
            p->restore(); return;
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
        // Corners meet their neighbours: the two corners at a join share one radius, read by both rows, in the same frame.
        // Hovering rounds a row into a pill and takes the facing corners of the rows touching it along.
        const bool first = i->rect.top() <= pad, last = w && i->rect.bottom() >= w->height() - pad - 1;
        const double pill = down ? 10 : r.height() / 2;
        auto join = [&](int step, double rest) {
            const QAction *other = touching(menu, action, step);
            const bool otherHot = other && other == menu->activeAction() && other->isEnabled();
            const double u = motion && other ? motion->hover(other, otherHot) : (otherHot ? 1.0 : 0.0);
            const double target = (otherHot && (QGuiApplication::mouseButtons() & Qt::LeftButton)) ? 10 : pill;
            return rest + ((u > t ? target : pill) - rest) * std::max(t, u);
        };
        p->fillPath(box(r, join(-1, first ? endR : midR), join(+1, last ? endR : midR)), bg);

        const bool rtl = i->direction == Qt::RightToLeft;
        auto at = [&](double x, double wd) { return QStyle::visualRect(i->direction, i->rect, QRect(int(r.left() + x), int(r.top()), int(wd), int(r.height()))); };
        const int flags = Qt::AlignVCenter | Qt::TextSingleLine | Qt::TextHideMnemonic | (rtl ? Qt::AlignRight : Qt::AlignLeft);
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
    void drawComplexControl(ComplexControl c, const QStyleOptionComplex *o, QPainter *p, const QWidget *w) const override {
        const auto *s = qstyleoption_cast<const QStyleOptionSlider *>(o);
        // toolbar buttons: Breeze paints these in one piece, so draw the pill and label ourselves (split menu buttons stay Breeze's)
        if (const auto *tb = qstyleoption_cast<const QStyleOptionToolButton *>(o);
            c == CC_ToolButton && tb && !(tb->features & QStyleOptionToolButton::MenuButtonPopup)) {
            const QRect button = subControlRect(c, tb, SC_ToolButton, w);
            QStyleOptionToolButton part = *tb;
            part.rect = button;
            drawPrimitive(PE_PanelButtonTool, &part, p, w);
            part.state &= ~State_MouseOver; // the label keeps its normal colour on the tinted pill
            part.rect = button.adjusted(3, 2, -3, -2);
            proxy()->drawControl(CE_ToolButtonLabel, &part, p, w);
            if (tb->features & QStyleOptionToolButton::HasMenu) {
                QStyleOption arrow = *tb;
                arrow.rect = QRect(button.right() - 9, button.bottom() - 9, 7, 7);
                proxy()->drawPrimitive(PE_IndicatorArrowDown, &arrow, p, w);
            }
            return;
        }
        if (const auto *cb = qstyleoption_cast<const QStyleOptionComboBox *>(o); c == CC_ComboBox && cb && !cb->editable) {
            p->save(); p->setRenderHint(QPainter::Antialiasing);
            const bool on = cb->state & State_Enabled, hot = on && (cb->state & State_MouseOver);
            QColor bg = surface(cb->palette, 3);
            if (hot) bg = blend(bg, cb->palette.color(QPalette::Highlight), 0.2);
            const QRectF r = QRectF(cb->rect).adjusted(1, 1, -1, -1);
            p->setOpacity(on ? 1 : 0.4);
            p->fillPath(box(r, r.height() / 2, r.height() / 2), bg);
            if (cb->state & State_HasFocus && cb->state & State_KeyboardFocusChange) p->strokePath(box(r, r.height() / 2, r.height() / 2), QPen(cb->palette.color(QPalette::Highlight), 2));
            QStyleOption arrow = *cb;
            arrow.rect = subControlRect(c, cb, SC_ComboBoxArrow, w).adjusted(-4, 0, -4, 0);
            proxy()->drawPrimitive(PE_IndicatorArrowDown, &arrow, p, w);
            p->restore(); return;
        }
        if (c == CC_ScrollBar && s) { // a slim pill that fattens under the pointer
            const QRect handle = subControlRect(c, s, SC_ScrollBarSlider, w);
            const bool over = (s->state & State_MouseOver) || (s->state & State_Sunken);
            p->save(); p->setRenderHint(QPainter::Antialiasing);
            const double thick = over ? 8 : 5;
            QRectF r = s->orientation == Qt::Vertical ? QRectF(handle.center().x() + 0.5 - thick / 2, handle.top() + 2, thick, handle.height() - 4)
                                                      : QRectF(handle.left() + 2, handle.center().y() + 0.5 - thick / 2, handle.width() - 4, thick);
            QColor colour = over ? s->palette.color(QPalette::Highlight) : s->palette.color(QPalette::WindowText);
            colour.setAlphaF(over ? 0.9f : 0.3f);
            if (s->maximum > s->minimum) p->fillPath(box(r, thick / 2, thick / 2), colour);
            p->restore(); return;
        }
        if (c != CC_Slider || !s) { QProxyStyle::drawComplexControl(c, o, p, w); return; }
        const QRectF groove = subControlRect(c, s, SC_SliderGroove, w), knob = subControlRect(c, s, SC_SliderHandle, w);
        const bool horizontal = s->orientation == Qt::Horizontal, on = s->state & State_Enabled, held = (s->state & State_Sunken) && (s->activeSubControls & SC_SliderHandle);
        p->save(); p->setRenderHint(QPainter::Antialiasing); p->setOpacity(on ? 1 : 0.4);
        // work along one axis, then turn it for vertical sliders
        const double from = horizontal ? groove.left() : groove.top(), to = horizontal ? groove.right() : groove.bottom();
        const double mid = horizontal ? knob.center().x() : knob.center().y(), across = horizontal ? groove.center().y() : groove.center().x();
        const double thick = std::min(16.0, (horizontal ? s->rect.height() : s->rect.width()) - 6.0);
        // full corners on the outside end, 2 px on the end facing the handle (your m3eSlider)
        auto part = [&](double a, double b, const QColor &colour, bool first) {
            if (b - a < 2) return;
            const double radius = thick / 2, longer = std::max(b - a, thick) + thick;
            const double c = first ? a : b - longer, d = first ? a + longer : b;
            auto rect = [&](double from_, double to_) { return horizontal ? QRectF(from_, across - thick / 2, to_ - from_, thick) : QRectF(across - thick / 2, from_, thick, to_ - from_); };
            QPainterPath inner, outer;
            inner.addRoundedRect(rect(a, b), 2, 2);
            outer.addRoundedRect(rect(c, d), radius, radius);
            p->fillPath(inner.intersected(outer), colour);
        };
        const double gapAt = 7;
        const QColor accent = s->palette.color(QPalette::Highlight), rest = surface(s->palette, 3);
        part(from, mid - gapAt, s->upsideDown ? rest : accent, true);
        part(mid + gapAt, to, s->upsideDown ? accent : rest, false);
        const double dot = s->upsideDown ? from + 6 : to - 6; // stop dot at the empty end
        if (std::abs(mid - dot) > 12)
            p->setPen(Qt::NoPen), p->setBrush(accent), p->drawEllipse(horizontal ? QPointF(dot, across) : QPointF(across, dot), 2, 2);
        if (s->tickPosition != QSlider::NoTicks && s->maximum > s->minimum) { // stepped slider: a dot per step
            const int step = s->tickInterval > 0 ? s->tickInterval : std::max(1, s->singleStep);
            const int count = (s->maximum - s->minimum) / step;
            if (count <= 40) for (int i = 0; i <= count; ++i) {
                const double f = double(i * step) / (s->maximum - s->minimum);
                const double x = from + 6 + (s->upsideDown ? 1 - f : f) * (to - from - 12);
                if (std::abs(mid - x) <= gapAt + 2) continue;
                p->setPen(Qt::NoPen);
                p->setBrush((x < mid) != s->upsideDown ? s->palette.color(QPalette::HighlightedText) : accent);
                p->drawEllipse(horizontal ? QPointF(x, across) : QPointF(across, x), 2, 2);
            }
        }
        const double width = held ? 2 : 4, height = std::min(28.0, double(horizontal ? s->rect.height() : s->rect.width()));
        const QRectF bar = horizontal ? QRectF(mid - width / 2, across - height / 2, width, height) : QRectF(across - height / 2, mid - width / 2, height, width);
        p->fillPath(box(bar, width / 2, width / 2), accent);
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
    QStyle *create(const QString &key) override {
        // turbo.tasks is KDE's task manager with our hover animation; its C++ half lives in KDE's plugin, loaded here
        if (QCoreApplication::applicationName() == u"plasmashell"_s) {
            static QPluginLoader tasks(QLibraryInfo::path(QLibraryInfo::PluginsPath) + u"/plasma/applets/org.kde.plasma.taskmanager.so"_s);
            tasks.instance(); // instance(), not just load(): that is what Plasma itself does
        }
        if (key.compare(u"TurboExpressive", Qt::CaseInsensitive) == 0) return new TurboStyle;
        // plasmashell asks for Breeze by name whatever the settings say; give it ours there, real Breeze everywhere else
        if (key.compare(u"Breeze", Qt::CaseInsensitive) != 0) return nullptr;
        if (QCoreApplication::applicationName() != u"plasmashell"_s) return realBreeze();
        return new TurboStyle;
    }
};
#include "style.moc"
