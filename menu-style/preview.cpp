#include <QtWidgets>
int main(int c, char **v) {
    QApplication a(c, v);
    QMenu m;
    auto ic = [](const char *n) { return QIcon::fromTheme(n); };
    m.addAction(ic("document-open"), "Open");
    m.addAction(ic("edit-copy"), "Copy")->setShortcut(QKeySequence::Copy);
    m.addAction(ic("edit-paste"), "Paste")->setShortcut(QKeySequence::Paste);
    m.addSeparator();
    auto *x = m.addAction("Show hidden files"); x->setCheckable(true); x->setChecked(true);
    m.addMenu("Sort by")->addAction("Name");
    m.addAction(ic("user-trash"), "Move to Trash");
    m.addSection("Open with");
    m.addAction(ic("kate"), "Kate");
    // open it like a real menu: a frame mid-unfold, then the settled one
    const QString out = v[1];
    m.popup(QPoint(0, 0));
    m.setActiveAction(m.actions().at(1));
    QTimer::singleShot(45, [&] { m.grab().save(out + "-opening.png"); });
    QTimer::singleShot(500, [&] {
        m.grab().save(out + ".png");
        m.setActiveAction(m.actions().at(6)); // hover Move to Trash, to check the joins
        m.grab();
        { QElapsedTimer h; h.start(); while (h.elapsed() < 300) a.processEvents(); }
        m.grab().save(out + "-hover.png");
        // stress: reopen, sweep the hover, and destroy menus mid-animation
        for (int n = 0; n < 200; ++n) {
            auto *x = new QMenu;
            x->addAction("one"); x->addAction("two");
            x->popup(QPoint(0, 0));
            x->setActiveAction(x->actions().at(n % 2));
            a.processEvents();
            if (n % 2) x->hide();
            delete x;
        }
        qInfo("style=%s survived", a.style()->metaObject()->className());
        a.quit();
    });
    return a.exec();
}
