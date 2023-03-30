""" question dialog """
import gi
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
        self.connect("response", self._on_response)

    def _on_response(self, widget, response):
        confirm = response == "yes"
        if self.callback:
            self.callback(confirm)
