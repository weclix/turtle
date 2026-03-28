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
from turtlevcs.turtle_plugin import TurtlePlugin
gi.require_version("Gtk", "3.0")
# pylint: disable-next=wrong-import-position,wrong-import-order
from gi.repository import Nautilus, GObject


class TurtleMenuProvider(GObject.GObject, Nautilus.MenuProvider, Nautilus.InfoProvider):
    """ menu and info provider class for nautilus """

    def __init__(self):
        self.turtle = TurtlePlugin(
            self.__create_menu_item,
            self.__create_menu,
            Nautilus.info_provider_update_complete_invoke)

    def __create_menu_item(self, name, label, tip=None, icon=None):
        item = Nautilus.MenuItem(
            name=name,
            label=label,
            tip=tip,
            icon=icon)

        return item

    def __create_menu(self):
        return Nautilus.Menu()

    def get_file_items(self, _window, files):
        """ get_file_items from Nautilus.MenuProvider """
        if len(files) > 0:
            items = self.turtle.get_menu_items(files, "file")

            return items

    def get_background_items(self, _window, file):
        """ get_background_items from Nautilus.MenuProvider """
        items = self.turtle.get_menu_items([file], "background")

        return items

    def update_file_info_full(self, provider, handle, closure, file):
        """ update_file_info_full from Nautilus.InfoProvider """
        finished = self.turtle.update_file_info(provider, handle, closure, file)

        return Nautilus.OperationResult.COMPLETE if finished \
            else Nautilus.OperationResult.IN_PROGRESS
