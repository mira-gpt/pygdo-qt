"""Native input for flat PyGDO forms. No method execution or persistence."""
from copy import copy
from html import unescape

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QCheckBox, QComboBox, QFormLayout, QLabel, QLineEdit, QPushButton,
    QSpinBox, QWidget,
)

from gdo.base.Render import Mode
from gdo.core.GDT_Bool import GDT_Bool
from gdo.core.GDT_Enum import GDT_Enum
from gdo.core.GDT_Field import GDT_Field
from gdo.core.GDT_Int import GDT_Int
from gdo.core.GDT_Select import GDT_Select
from gdo.core.GDT_String import GDT_String
from gdo.form.GDT_Form import GDT_Form


def editor(field):
    value = field.get_val()
    if type(field) is GDT_Bool and set(field.init_choices()) == {'0', '1'}:
        widget = QCheckBox()
        widget.setChecked(value == '1')
        return widget, lambda: '1' if widget.isChecked() else '0'
    if type(field) in (GDT_Select, GDT_Enum, GDT_Bool):
        widget = QComboBox()
        widget.setPlaceholderText('—')
        for key, label in field.init_choices().items():
            widget.addItem(str(label), key)
        widget.setCurrentIndex(widget.findData(value) if value is not None else -1)
        return widget, widget.currentData
    if type(field) is GDT_Int and value is not None:
        low, high = field._min, field._max
        if None not in (low, high) and -2**31 <= low <= int(value) <= high < 2**31:
            widget = QSpinBox()
            widget.setRange(low, high)
            widget.setValue(int(value))
            return widget, lambda: str(widget.value())
    if type(field) in (GDT_Int, GDT_String):
        widget = QLineEdit('' if value is None else str(value))
        return widget, widget.text
    raise TypeError(f'Unsupported field: {type(field).__name__}')


class QtForm(QWidget):
    submitted = Signal(dict)

    def __init__(self, form: GDT_Form, parent=None, *, action='Apply'):
        super().__init__(parent)
        layout = QFormLayout(self)
        self.inputs = {}
        for field in form.get_fields():
            if isinstance(field, GDT_Field) and (field.is_hidden() or field.is_secret()):
                continue
            if not isinstance(field, GDT_Field) or field.is_multiple():
                raise TypeError(f'Unsupported field: {type(field).__name__}')
            key = field.get_name()
            if key in self.inputs:
                raise ValueError(f'Duplicate field: {key}')
            widget, read = editor(field)
            widget.setObjectName(key)
            widget.setEnabled(field.is_writable() and not field.is_disabled())
            label = QLabel()
            label.setTextFormat(Qt.TextFormat.PlainText)
            label.setText(unescape(field.render_label(Mode.render_txt)) or key)
            label.setBuddy(widget)
            layout.addRow(label, widget)
            self.inputs[key] = (field, widget, read)
        self.message = QLabel()
        self.message.setTextFormat(Qt.TextFormat.PlainText)
        self.message.setWordWrap(True)
        layout.addRow(self.message)
        button = QPushButton(action)
        button.clicked.connect(self.submit)
        layout.addRow(button)

    def submit(self):
        self.message.clear()
        values = {}
        for key, (original, widget, read) in self.inputs.items():
            if not widget.isEnabled():
                continue
            field = copy(original).reset_error()
            raw = read()
            field.val(None if raw == '' else raw)
            try:
                valid = field.validate(field.get_val())
            except ValueError:
                valid = False
            if not valid or field.has_error():
                reason = field.render_error() if field.has_error() else 'Invalid value'
                self.message.setText(f'{key}: {reason}')
                widget.setFocus()
                return
            values[key] = field.get_val()
        self.submitted.emit(values)
