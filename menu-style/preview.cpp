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
    m.setActiveAction(m.actions().at(1));
    m.ensurePolished(); m.resize(m.sizeHint());
    m.grab().save(v[1]);
    qInfo("style=%s", a.style()->metaObject()->className());
}
