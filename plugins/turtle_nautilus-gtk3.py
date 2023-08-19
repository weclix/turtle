""" turtle plugin for nautilus-gtk3

This file is part of Turtle.

Turtle is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

Turtle is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with Turtle. If not, see <https://www.gnu.org/licenses/>. 
"""
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Nautilus, GObject
from turtlevcs.turtle_plugin import TurtlePlugin


class TurtleMenuProvider(GObject.GObject, Nautilus.MenuProvider, Nautilus.InfoProvider):
    """ menu provider class for nautilus """

    def __init__(self):
        self.turtle = TurtlePlugin(self.__create_menu_item, self.__create_menu, Nautilus.info_provider_update_complete_invoke)

    def __create_menu_item(self, name, label, tip="", icon=""):
        item = Nautilus.MenuItem(name=name,
                                   label=label,
                                   tip=tip,
                                   icon=icon)

        return item
    
    def __create_menu(self):
        return Nautilus.Menu()

    def get_file_items(self, window, files):
        if len(files) == 1:
            items = self.turtle.create_menus(files[0], "file")

            return items

    def get_background_items(self, window, file):
        items = self.turtle.create_menus(file, "background")

        return items

    def update_file_info_full(self, provider, handle, closure, file):
        complete = self.turtle.update_file_info_full(provider, handle, closure, file)

        return Nautilus.OperationResult.COMPLETE if complete else Nautilus.OperationResult.IN_PROGRESS
