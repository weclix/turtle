""" turtle plugin for nautilus """
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Nautilus, GObject
from turtlegit.turtle_plugin import TurtlePlugin


class TurtleGitMenuProvider(GObject.GObject, Nautilus.MenuProvider, Nautilus.InfoProvider):
    """ menu provider class for nautilus """

    def __init__(self):
        self.turtle = TurtlePlugin(self.__create_menu_item, self.__create_menu, Nautilus.info_provider_update_complete_invoke)

    def __create_menu_item(self, name, label, tip, icon):
        item = Nautilus.MenuItem(name=name,
                                   label=label,
                                   tip=tip,
                                   icon=icon)

        return item
    
    def __create_menu(self):
        return Nautilus.Menu()

    def get_file_items(self, window, files):
        if len(files) == 1:
            items = self.turtle.create_menus(files[0])

            return items

    def get_background_items(self, window, file):
        items = self.turtle.create_menus(file)

        return items

    def update_file_info_full(self, provider, handle, closure, file):
        complete = self.turtle.update_file_info_full(provider, handle, closure, file)

        return Nautilus.OperationResult.COMPLETE if complete else Nautilus.OperationResult.IN_PROGRESS
