import unittest

from PySide6.QtWidgets import QApplication, QCheckBox, QComboBox, QLineEdit, QPushButton, QSpinBox

from gdo.qt.demo import demo, dj_form, setup
from gdo.qt.form import GDT_String, QtForm


class FormTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])
        setup()

    def test_preview(self):
        panel = demo()
        self.assertEqual(panel.message.text(), 'OFF AIR · Mira · show · 42%')
        panel.findChild(QSpinBox, 'volume').setValue(0)
        panel.findChild(QComboBox, 'mode').setCurrentIndex(1)
        panel.findChild(QCheckBox, 'live').click()
        panel.findChild(QPushButton).click()
        self.assertEqual(panel.message.text(), 'LIVE · Mira · night · 0%')

    def test_validation_retry(self):
        form = dj_form()
        panel = QtForm(form)
        saved = []
        panel.submitted.connect(saved.append)
        name = panel.findChild(QLineEdit, 'dj')
        name.setText('x')
        panel.submit()
        self.assertTrue(panel.message.text())
        self.assertFalse(saved)
        name.setText('Giz')
        panel.submit()
        self.assertEqual(saved[0]['dj'], 'Giz')
        self.assertEqual(form.get_fields()[0].get_val(), 'Mira')

    def test_visibility(self):
        form = dj_form()
        form.add_fields(GDT_String('token').secret(), GDT_String('internal').hidden(),
                        GDT_String('locked').disabled())
        panel = QtForm(form)
        saved = []
        panel.submitted.connect(saved.append)
        panel.submit()
        self.assertEqual(set(saved[0]), {'dj', 'volume', 'live', 'mode'})
        self.assertIsNone(panel.findChild(QLineEdit, 'token'))
        self.assertIsNone(panel.findChild(QLineEdit, 'internal'))
