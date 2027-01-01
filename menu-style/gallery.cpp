#include <QtWidgets>
int main(int c, char **v) {
    QApplication a(c, v);
    QWidget w; auto *l = new QVBoxLayout(&w);
    auto *row = new QHBoxLayout; l->addLayout(row);
    auto *b1 = new QPushButton("Apply"); b1->setDefault(true); row->addWidget(b1); row->addWidget(new QPushButton("Cancel"));
    auto *cb = new QCheckBox("Show hidden files"); cb->setChecked(true); l->addWidget(cb); l->addWidget(new QCheckBox("Unchecked"));
    auto *r1 = new QRadioButton("Selected"); r1->setChecked(true); l->addWidget(r1); l->addWidget(new QRadioButton("Other"));
    auto *s = new QSlider(Qt::Horizontal); s->setValue(40); s->setMinimumHeight(32); l->addWidget(s);
    auto *p = new QProgressBar; p->setValue(72); p->setTextVisible(false); p->setMinimumHeight(16); l->addWidget(p);
    w.resize(360, 250); w.show();
    QTimer::singleShot(300, [&] { w.grab().save(v[1]); a.quit(); });
    return a.exec();
}
