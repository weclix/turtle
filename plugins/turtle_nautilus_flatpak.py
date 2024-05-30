""" turtle plugin for nautilus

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
import os
import time
import pathlib
import pygit2
import dbus
import dbus.service
from dbus.mainloop.glib import DBusGMainLoop

import gi
gi.require_version("Gtk", "4.0")
from gi.repository import Nautilus, GObject, Gio


status_icon_map = {
    pygit2.enums.FileStatus.CURRENT: "emblem-default",
    pygit2.enums.FileStatus.INDEX_NEW: "emblem-new",
    pygit2.enums.FileStatus.INDEX_MODIFIED: "emblem-important",
    pygit2.enums.FileStatus.INDEX_DELETED: "edit-delete",
    pygit2.enums.FileStatus.INDEX_RENAMED: "emblem-symbolic-link",
    pygit2.enums.FileStatus.INDEX_TYPECHANGE: "dialog-question",
    pygit2.enums.FileStatus.WT_NEW: "dialog-question",
    pygit2.enums.FileStatus.WT_MODIFIED: "emblem-important",
    pygit2.enums.FileStatus.WT_DELETED: "edit-delete",
    pygit2.enums.FileStatus.WT_TYPECHANGE: "dialog-question",
    pygit2.enums.FileStatus.WT_RENAMED: "emblem-symbolic-link",
    pygit2.enums.FileStatus.WT_UNREADABLE: "emblem-readonly",
    pygit2.enums.FileStatus.IGNORED: "emblem-dropbox-selsync",
    pygit2.enums.FileStatus.CONFLICTED: "software-update-urgent",
}

VERSION = "0.8"
TURTLE_APP_ID = "de.philippun1.turtle"

STATUS_WT_BITMAP = (pygit2.enums.FileStatus.CONFLICTED +
                    pygit2.enums.FileStatus.WT_DELETED +
                    pygit2.enums.FileStatus.WT_MODIFIED +
                    pygit2.enums.FileStatus.WT_NEW +
                    pygit2.enums.FileStatus.WT_RENAMED +
                    pygit2.enums.FileStatus.WT_TYPECHANGE +
                    pygit2.enums.FileStatus.WT_UNREADABLE)

STATUS_INDEX_BITMAP = (pygit2.enums.FileStatus.INDEX_DELETED +
                       pygit2.enums.FileStatus.INDEX_MODIFIED +
                       pygit2.enums.FileStatus.INDEX_NEW +
                       pygit2.enums.FileStatus.INDEX_RENAMED +
                       pygit2.enums.FileStatus.INDEX_TYPECHANGE)

def _has_index_status(status):
    """ check if a status contains an index status """
    index_status = status & STATUS_INDEX_BITMAP
    return index_status > 0, index_status

def _has_worktree_status(status):
    """ check if a status contains an index status """
    wt_status = status & STATUS_WT_BITMAP
    return wt_status > 0, wt_status


TURTLE_OBJECT_PATH = "/Service"

class TurtleServiceConnector:
    """ turtle dbus service connector """

    session_bus = None

    def get_pid(self):
        """ get pid of current turtle service process """
        self._get_bus()

        turtle = self.session_bus.get_object(TURTLE_APP_ID, TURTLE_OBJECT_PATH)
        return turtle.get_pid(dbus_interface=TURTLE_APP_ID)

    def get_setting_bool(self, setting):
        """ get pid of current turtle service process """
        self._get_bus()

        turtle = self.session_bus.get_object(TURTLE_APP_ID, TURTLE_OBJECT_PATH)
        return turtle.get_setting_bool(setting, dbus_interface=TURTLE_APP_ID)

    def _get_bus(self):
        if self.session_bus is None:
            DBusGMainLoop(set_as_default=True)
            self.session_bus = dbus.SessionBus()
        _turtle = self.session_bus.get_object(TURTLE_APP_ID, TURTLE_OBJECT_PATH)

    def _status_for_path_from_service(self, path, reply_handler, error_handler):
        try:
            turtle = self.session_bus.get_object(TURTLE_APP_ID, TURTLE_OBJECT_PATH)
            turtle.status_for_path(path,
                        dbus_interface=TURTLE_APP_ID,
                        reply_handler=reply_handler,
                        error_handler=error_handler)
        except dbus.DBusException as ex:
            print(f"dbus communication failed: {str(ex)}")


class TurtlePlugin(TurtleServiceConnector):
    """ turtle plugin """

    repo = None
    file = None

    menu_item_creator = None
    menu_creator = None
    info_provider_update_complete_invoke = None

    current_data = None

    def __init__(self, menu_item_creator, menu_creator, info_provider_update_complete_invoke):
        self.menu_item_creator = menu_item_creator
        self.menu_creator = menu_creator
        self.info_provider_update_complete_invoke = info_provider_update_complete_invoke

        try:
            self._get_bus()
        except Exception as ex:
            print(f"cannot connect to dbus service: {str(ex)}")

    def _open_turtle(self, module, path):
        os.system(f"flatpak run {TURTLE_APP_ID} '{module}' '{path}' &")

    def _menu_activate_cb(self, menu, module, path):
        self._open_turtle(module, path)

    def __create_menu_entries(self, path, additional, is_file=False, file_list=[]):
        commit = self.menu_item_creator(
            name=self.__create_menu_item_name("Commit", additional),
            label="Commit")
        if len(file_list) > 0:
            path = ",".join(f.get_location().get_path() for f in file_list)
        commit.connect("activate", self._menu_activate_cb, "commit", path)

        sync = self.menu_item_creator(
            name=self.__create_menu_item_name("Sync", additional),
            label="Sync")
        sync.connect("activate", self._menu_activate_cb, "sync", path)

        entries = [commit, sync]
        if is_file:
            status = self.repo.status()
            file = path.removeprefix(self.repo.workdir)
            if file in status:
                if status[file] & pygit2.enums.FileStatus.WT_MODIFIED > 0:
                    diff_file = self.menu_item_creator(
                        name=self.__create_menu_item_name("Diff", additional),
                        label="Diff")
                    diff_file.connect("activate", self._menu_activate_cb, "diff_file", path)

                    entries.append(diff_file)

        return entries

    def __create_submenu(self, path, additional, is_file=False, non_repo=False):
        turtle_menu = self.menu_item_creator(
            name=self.__create_menu_item_name("Turtle", additional),
            label="Turtle")
        submenu = self.menu_creator()
        try:
            turtle_menu.set_submenu(submenu)
        except Exception as _ex:
            # fallback to set_menu mode for thunar
            turtle_menu.set_menu(submenu)

        if non_repo:
            init = self.menu_item_creator(
                name=self.__create_menu_item_name("Init", additional),
                label="Init")
            init.connect("activate", self._menu_activate_cb, "init", path)
            submenu.append_item(init)

            clone = self.menu_item_creator(
                name=self.__create_menu_item_name("Clone", additional),
                label="Clone")
            clone.connect("activate", self._menu_activate_cb, "clone", path)
            submenu.append_item(clone)
        else:
            diff = self.menu_item_creator(
                name=self.__create_menu_item_name("Diff", additional),
                label="Diff")
            diff.connect("activate", self._menu_activate_cb, "diff", path)
            submenu.append_item(diff)

            log = self.menu_item_creator(
                name=self.__create_menu_item_name("Log", additional),
                label="Log")
            log.connect("activate", self._menu_activate_cb, "log", path)
            submenu.append_item(log)

            add = self.menu_item_creator(
                name=self.__create_menu_item_name("Add", additional),
                label="Add")
            add.connect("activate", self._menu_activate_cb, "add", path)
            submenu.append_item(add)

            if is_file:
                # for files we check if we can actually revert or (un)stage
                status = self.repo.status()
                file = path.removeprefix(self.repo.workdir)
                if file in status:
                    has_wt_status, _ = _has_worktree_status(status[file])
                    has_index_status, _ = _has_index_status(status[file])

                    if has_wt_status:
                        revert = self.menu_item_creator(
                            name=self.__create_menu_item_name("Revert", additional),
                            label="Revert")
                        revert.connect("activate", self._menu_activate_cb, "revert", path)
                        submenu.append_item(revert)

                        stage = self.menu_item_creator(
                            name=self.__create_menu_item_name("Stage", additional),
                            label="Stage")
                        stage.connect("activate", self._menu_activate_cb, "stage", path)
                        submenu.append_item(stage)

                    if has_index_status:
                        unstage = self.menu_item_creator(
                            name=self.__create_menu_item_name("Unstage", additional),
                            label="Unstage")
                        unstage.connect("activate", self._menu_activate_cb, "unstage", path)
                        submenu.append_item(unstage)
            else:
                # always show revert for non files
                revert = self.menu_item_creator(
                    name=self.__create_menu_item_name("Revert", additional),
                    label="Revert")
                revert.connect("activate", self._menu_activate_cb, "revert", path)
                submenu.append_item(revert)

            push = self.menu_item_creator(
                name=self.__create_menu_item_name("Push", additional),
                label="Push")
            push.connect("activate", self._menu_activate_cb, "push", path)
            submenu.append_item(push)

            pull = self.menu_item_creator(
                name=self.__create_menu_item_name("Pull", additional),
                label="Pull")
            pull.connect("activate", self._menu_activate_cb, "pull", path)
            submenu.append_item(pull)

            merge = self.menu_item_creator(
                name=self.__create_menu_item_name("Merge", additional),
                label="Merge")
            merge.connect("activate", self._menu_activate_cb, "merge", path)
            submenu.append_item(merge)

            checkout = self.menu_item_creator(
                name=self.__create_menu_item_name("Checkout", additional),
                label="Checkout")
            checkout.connect("activate", self._menu_activate_cb, "checkout", path)
            submenu.append_item(checkout)

            create_branch = self.menu_item_creator(
                name=self.__create_menu_item_name("CreateBranch", additional),
                label="Create Branch")
            create_branch.connect("activate", self._menu_activate_cb, "create_branch", path)
            submenu.append_item(create_branch)

            create_tag = self.menu_item_creator(
                name=self.__create_menu_item_name("CreateTag", additional),
                label="Create Tag")
            create_tag.connect("activate", self._menu_activate_cb, "create_tag", path)
            submenu.append_item(create_tag)

            resolve = self.menu_item_creator(
                name=self.__create_menu_item_name("Resolve", additional),
                label="Resolve")
            resolve.connect("activate", self._menu_activate_cb, "resolve", path)
            submenu.append_item(resolve)

            references = self.menu_item_creator(
                name=self.__create_menu_item_name("References", additional),
                label="References")
            references.connect("activate", self._menu_activate_cb, "references", path)
            submenu.append_item(references)

            remotes = self.menu_item_creator(
                name=self.__create_menu_item_name("Remotes", additional),
                label="Remotes")
            remotes.connect("activate", self._menu_activate_cb, "remotes", path)
            submenu.append_item(remotes)

            submodules = self.menu_item_creator(
                name=self.__create_menu_item_name("Submodules", additional),
                label="Submodules")
            submodules.connect("activate", self._menu_activate_cb, "submodules", path)
            submenu.append_item(submodules)

        settings = self.menu_item_creator(
            name=self.__create_menu_item_name("Settings", additional),
            label="Settings")
        settings.connect("activate", self._menu_activate_cb, "settings", path)
        submenu.append_item(settings)

        about = self.menu_item_creator(
            name=self.__create_menu_item_name("About", additional),
            label="About")
        about.connect("activate", self._menu_activate_cb, "about", path)
        submenu.append_item(about)

        return turtle_menu

    def create_menus(self, files, additional):
        """ create menu entries """
        menu_items = []
        file = files[0]
        try:
            path = file.get_location().get_path()
            uri = file.get_uri()
            # only use local files for now
            if uri.startswith("file://"):
                try:
                    is_file = file.get_file_type() == Gio.FileType.REGULAR
                except Exception as _ex:
                    # TODO fallback for thunar
                    is_file = not file.is_directory()
                self.repo = pygit2.Repository(path)
                menu_entries = self.__create_menu_entries(path, additional, is_file, files)
                submenu = self.__create_submenu(path, additional, is_file)
                menu_items = menu_entries + [submenu]
        except Exception as _ex:
            if self.get_setting_bool("enable-everywhere"):
                submenu = self.__create_submenu(path, additional, non_repo=True)
                menu_items = [submenu]

        return menu_items

    def update_file_info_full(self, provider, handle, closure, file):
        """ update_file_info_full from Nautilus.InfoProvider """
        if not self.get_setting_bool("show-emblems"):
            return True

        try:
            uri = file.get_uri()
            # only use local files for now
            if uri.startswith("file://"):
                path = file.get_location().get_path()
                self.repo = pygit2.Repository(path)

                try:
                    dot_git_path = pathlib.Path(self.repo.workdir) / ".git"
                    if path.startswith(str(dot_git_path)):
                        if dot_git_path.samefile(path):
                            self._set_emblem_for_status(file, pygit2.enums.FileStatus.IGNORED)
                        return True
                    elif os.path.isfile(path):
                        file_path = path.removeprefix(self.repo.workdir)
                        status = self.repo.status_file(file_path)
                        self._set_emblem_for_status(file, status)
                        return True
                    else:
                        # calculate folder emblem recursively in a separate process
                        self.file = file
                        # print(f"starting process:\t{time.time()}")
                        self._check_folder_async(path, provider, handle, closure)
                        return False
                except Exception as _ex:
                    pass
        except Exception as _ex:
            pass

        return True

    def cancel_update(self, provider, handle):
        """ cancel_update from Nautilus.InfoProvider """
        # print(f"cancel {handle}")
        self.current_data = None

    def _check_folder_async(self, path, provider, handle, closure):
        self.current_data = handle, provider, closure

        self._status_for_path_from_service(
            path,
            self._check_folder_async_finished,
            self._check_folder_async_error)

    def _check_folder_async_finished(self, status):
        try:
            # print(f"process finished:\t{time.time()}")

            status = int(status)

            self._set_emblem_for_status(self.file, status)

            handle, provider, closure = self.current_data
            self.info_provider_update_complete_invoke(
                closure,
                provider,
                handle,
                True
            )
        except Exception as _ex:
            pass

    def _check_folder_async_error(self, error):
        print(f"check folder async error: {error}")

    def _set_emblem_for_status(self, file, status):
        try:
            emblem = status_icon_map[status]
        except Exception as _ex:
            # special case if file has WT and INDEX status
            emblem = "emblem-important"

        file.add_emblem(emblem)

    def __create_menu_item_name(self, name, additional=""):
        item_name = "TurtleMenuProvider::"
        if len(additional) > 0:
            item_name += additional + "::"

        item_name += name

        return item_name


class TurtleMenuProvider(GObject.GObject, Nautilus.MenuProvider, Nautilus.InfoProvider):
    """ menu provider class for nautilus """

    def __init__(self):
        self.turtle = TurtlePlugin(
            self.__create_menu_item,
            self.__create_menu,
            Nautilus.info_provider_update_complete_invoke)

    def __create_menu_item(self, name, label, tip="", icon=""):
        item = Nautilus.MenuItem(
            name=name,
            label=label,
            tip=tip,
            icon=icon)

        return item

    def __create_menu(self):
        return Nautilus.Menu()

    def get_file_items(self, files):
        """ get_file_items from Nautilus.MenuProvider """
        if len(files) > 0:
            items = self.turtle.create_menus(files, "file")

            return items

    def get_background_items(self, file):
        """ get_background_items from Nautilus.MenuProvider """
        items = self.turtle.create_menus([file], "background")

        return items

    def update_file_info_full(self, provider, handle, closure, file):
        """ update_file_info_full from Nautilus.InfoProvider """
        complete = self.turtle.update_file_info_full(provider, handle, closure, file)

        if complete:
            return Nautilus.OperationResult.COMPLETE

        return Nautilus.OperationResult.IN_PROGRESS

    def cancel_update(self, provider, handle):
        """ cancel_update from Nautilus.InfoProvider """
        self.turtle.cancel_update(provider, handle)
