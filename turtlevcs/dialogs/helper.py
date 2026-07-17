""" helper functions """
import gi
gi.require_version("Gtk", "4.0")
gi.require_version("Adw", "1")
# pylint: disable-next=wrong-import-position,wrong-import-order
from gi.repository import Gtk

def make_column_checkable(child, callback):
    """ insert a checkbox into a Gtk.ColumnView header """
    # TODO find a better way to do this
    checkbox = Gtk.CheckButton()
    try:
        while child is not None:
            name = child.__class__.__name__
            if name in ["GtkColumnViewRowWidget", "GtkListItemWidget"]:
                row_title = child.get_first_child()
                box = row_title.get_first_child()
                label = box.get_first_child()
                if label is not None:
                    title = label.get_text()
                    if title == "":
                        box.remove(label)
                        box.append(checkbox)
                        gesture = Gtk.GestureClick()
                        gesture.connect("pressed", callback)
                        row_title.add_controller(gesture)
                        break
            child = child.get_next_sibling()
    except Exception as _ex:
        pass

    return checkbox
