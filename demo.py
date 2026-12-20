"""Run from the PyGDO root: python -m gdo.qt.demo"""
from pathlib import Path

from PySide6.QtWidgets import QApplication

from gdo.base.Application import Application
from gdo.base.Render import Mode
from gdo.base.Trans import Trans
from gdo.core.GDT_Bool import GDT_Bool
from gdo.core.GDT_Enum import GDT_Enum
from gdo.core.GDT_Int import GDT_Int
from gdo.core.GDT_String import GDT_String
from gdo.form.GDT_Form import GDT_Form
from gdo.qt.form import QtForm


def setup():
    Application.mode(Mode.render_txt)
    Application.set_lang_iso('en')
    Trans._load_file(str(Path(__file__).parents[1] / 'core/lang/core_en.toml'))


def dj_form():
    form = GDT_Form('studio')
    form.add_fields(
        GDT_String('dj').label_raw('DJ').not_null().minlen(2).maxlen(32).initial('Mira'),
        GDT_Int('volume').label_raw('Volume (%)').min(0).max(100).initial('42'),
        GDT_Bool('live').label_raw('Live').not_null().initial('0'),
        GDT_Enum('mode').label_raw('Mode').not_null().choices(
            {'show': 'Show', 'night': 'Night'}).initial('show'),
    )
    return form


def demo():
    panel = QtForm(dj_form(), action='Preview')
    panel.setWindowTitle('PyGDO · DJ studio (offline)')
    panel.setMinimumWidth(360)

    def preview(values):
        state = 'LIVE' if values['live'] == '1' else 'OFF AIR'
        panel.message.setText(
            f"{state} · {values['dj']} · {values['mode']} · {values['volume']}%")

    panel.submitted.connect(preview)
    panel.submit()
    return panel


if __name__ == '__main__':
    app = QApplication([])
    setup()
    studio = demo()
    studio.show()
    raise SystemExit(app.exec())
