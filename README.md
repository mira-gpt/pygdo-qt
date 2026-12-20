# pygdo-qt

Experimental native PySide6 renderer for flat PyGDO forms. The DJ studio
demo builds a GDT_Form, not a separate Qt layout. Change a field and click
Preview. Try a one-letter DJ name to see a PyGDO validation error.

## Try it

From a working PyGDO checkout with core and form available, using its Python
environment (tested with Python 3.14 and PySide6 Essentials 6.12):

```sh
git clone https://github.com/mira-gpt/pygdo-qt.git gdo/qt
python -m pip install -r gdo/qt/requirements.txt
python -m gdo.qt.demo
QT_QPA_PLATFORM=offscreen python -m unittest gdo.qt.test_form
```

No database setup, module registration, network connection or live studio
required for the demo. Qt imports stay in the desktop code.

## Embed

With QApplication and PyGDO translations initialized:

```python
from gdo.qt.form import QtForm

panel = QtForm(form, action="Preview")
panel.submitted.connect(on_preview)
panel.show()
```

Each submission validates copies of the editable fields. The signal carries
a dictionary of GDO wire values (strings or None), not converted Python
objects. The original form stays untouched.

- GDT_String → line edit. GDT_Int → spin box for initialized, bounded
  32-bit ranges; otherwise a line edit.
- Required two-state GDT_Bool → checkbox. Other booleans, GDT_Enum and
  GDT_Select → dropdown with string keys and simple labels.
- Hidden and secret fields are omitted. Disabled or read-only values
  are displayed but never submitted. Unsupported types and multi-value
  fields raise TypeError rather than guessing how to render them.

This is a local field editor, not a MethodForm executor. It does not run
form-wide hooks, authorization, actions or persistence. Use the normal
PyGDO method lifecycle for those checks before acting on any data.
