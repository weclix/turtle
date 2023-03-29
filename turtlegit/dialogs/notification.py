""" notification dialog"""
import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gdk, GLib, Gio, GObject
gi.require_version("Adw", "1")
from gi.repository import Adw


class Notification(Adw.MessageDialog):
  """ notification dialog, shows a message and has an ok button """
  def __init__(self, message, parent=None):
    Adw.MessageDialog.__init__(self, transient_for=parent)

    self.set_body(message)
    self.add_response("ok", "Ok")

def on_activate(app):
  import sys
  args = sys.argv

  if len(args) > 1:
    notification = Notification(args[1])
    app.add_window(notification)
    notification.set_visible(True)

if __name__ == "__main__":
  app = Adw.Application()
  app.connect('activate', on_activate)
  app.run()