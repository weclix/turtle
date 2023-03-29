""" question dialog """
import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk, GLib, Gio, GObject
gi.require_version("Adw", "1")
from gi.repository import Adw

class Question(Adw.MessageDialog):
  """ question dialog, shows a question and has yes, no buttons """
  callback = None

  def __init__(self, message, callback, parent=None):
    Adw.MessageDialog.__init__(self, transient_for=parent)
    self.callback = callback

    self.set_body(message)
    self.add_response("yes", "Yes")
    self.add_response("no", "No")
    self.connect("response", self.on_response)

  def on_response(self, widget, response):
    b = response == "yes"
    if self.callback:
      self.callback(b)
