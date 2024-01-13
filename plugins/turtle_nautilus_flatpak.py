""" turtle plugin for nautilus which uses the flatpak version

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
import sys
import subprocess
import time
from pathlib import Path
import pygit2
from gi.repository import GLib, Gio
import gi
gi.require_version("Nautilus", "4.0")
from gi.repository import Nautilus, GObject

STATUS_WT_BITMAP = (pygit2.GIT_STATUS_WT_DELETED +
                    pygit2.GIT_STATUS_WT_MODIFIED +
                    pygit2.GIT_STATUS_WT_NEW +
                    pygit2.GIT_STATUS_WT_RENAMED +
                    pygit2.GIT_STATUS_WT_TYPECHANGE +
                    pygit2.GIT_STATUS_WT_UNREADABLE)

STATUS_INDEX_BITMAP = (pygit2.GIT_STATUS_INDEX_DELETED +
                       pygit2.GIT_STATUS_INDEX_MODIFIED +
                       pygit2.GIT_STATUS_INDEX_NEW +
                       pygit2.GIT_STATUS_INDEX_RENAMED +
                       pygit2.GIT_STATUS_INDEX_TYPECHANGE)

class TurtlePlugin:
    """ turtle plugin """

    repo = None
    file = None

    #settings = None
    menu_item_creator = None
    menu_creator = None
    info_provider_update_complete_invoke = None

    timers = {}

    def __init__(self, menu_item_creator, menu_creator, info_provider_update_complete_invoke):
        # self.settings = turtlevcs.get_settings()
        self.menu_item_creator = menu_item_creator
        self.menu_creator = menu_creator
        self.info_provider_update_complete_invoke = info_provider_update_complete_invoke

    def has_index_status(self, status):
        """ check if a status contains an index status """
        index_status = status & STATUS_INDEX_BITMAP
        return index_status > 0, index_status

    def has_worktree_status(self, status):
        """ check if a status contains an index status """
        wt_status = status & STATUS_WT_BITMAP
        return wt_status > 0, wt_status

    def _open_turtle(self, module, path):
        os.system("flatpak run de.philippun1.turtle '" + module + "' '" + path + "' &")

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
                if status[file] & pygit2.GIT_STATUS_WT_MODIFIED > 0:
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
                # for files we check if we can actually revert of (un)stage
                status = self.repo.status()
                file = path.removeprefix(self.repo.workdir)
                if file in status:
                    has_wt_status, _ = self.has_worktree_status(status[file])
                    has_index_status, _ = self.has_index_status(status[file])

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
            uri = file.get_uri()
            # only use local files for now
            if uri.startswith("file://"):
                path = file.get_location().get_path()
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
            if True: # self.settings.get_boolean("enable-everywhere"):
                submenu = self.__create_submenu(path, additional, non_repo=True)
                menu_items = [submenu]

        return menu_items

    def update_file_info_full(self, provider, handle, closure, file):
        """ update_file_info_full from Nautilus.InfoProvider """
        # if self.settings and not self.settings.get_boolean("show-emblems"):
        #     return True

        try:
            uri = file.get_uri()
            # only use local files for now
            if uri.startswith("file://"):
                path = file.get_location().get_path()
                self.repo = pygit2.Repository(path)

                try:
                    if os.path.isfile(path):
                        file_path = path.removeprefix(self.repo.workdir)
                        status = self.repo.status_file(file_path)
                        self._set_emblem_for_status(file, status)
                        return True
                    else:
                        # calculate folder emblem recursively in a thread
                        self.file = file
                        # print(f"starting process:\t{time.time()}")
                        process = subprocess.Popen(["python", __file__, path], stdout=subprocess.PIPE)

                        timer = GLib.timeout_add(
                            20,
                            self._check_folder_async,
                            provider,
                            handle,
                            closure,
                            process)

                        # print(f"adding {timer}")
                        self.timers[handle] = timer, process
                        return False
                except Exception:
                    pass
        except Exception:
            pass

        return True

    def cancel_update(self, provider, handle):
        """ cancel_update from Nautilus.InfoProvider """
        try:
            if handle in self.timers:
                timer, process = self.timers[handle]
                # print(f"cancel {timer}")
                GLib.source_remove(timer)
                process.terminate()
                del self.timers[handle]
        except Exception:
            pass

    def _check_folder_async(self, provider, handle, closure, process):
        result = True

        try:
            if process.poll() is None:
                return True

            # print(f"process finished:\t{time.time()}")
            out, _ = process.communicate()

            status = int(out.strip())

            self._set_emblem_for_status(self.file, status)
        except Exception:
            pass

        self.info_provider_update_complete_invoke(
            closure,
            provider,
            handle,
            result
        )

        try:
            if handle in self.timers:
                timer, _ = self.timers[handle]
                # print(f"removing {timer}")
                GLib.source_remove(timer)
                del self.timers[handle]
        except Exception:
            pass

        return False

    def _set_emblem_for_status(self, file, status):
        match status:
            case pygit2.GIT_STATUS_CURRENT:
                file.add_emblem("emblem-default")
            case pygit2.GIT_STATUS_INDEX_NEW:
                file.add_emblem("emblem-new")
            case pygit2.GIT_STATUS_INDEX_MODIFIED:
                file.add_emblem("emblem-new")
            case pygit2.GIT_STATUS_INDEX_DELETED:
                file.add_emblem("emblem-new")
            case pygit2.GIT_STATUS_INDEX_RENAMED:
                file.add_emblem("emblem-new")
            case pygit2.GIT_STATUS_INDEX_TYPECHANGE:
                file.add_emblem("emblem-new")
            case pygit2.GIT_STATUS_WT_NEW:
                file.add_emblem("dialog-question")
            case pygit2.GIT_STATUS_WT_MODIFIED:
                file.add_emblem("emblem-important")
            case pygit2.GIT_STATUS_WT_DELETED:
                file.add_emblem("dialog-question")
            case pygit2.GIT_STATUS_WT_TYPECHANGE:
                file.add_emblem("dialog-question")
            case pygit2.GIT_STATUS_WT_RENAMED:
                file.add_emblem("emblem-symbolic-link")
            case pygit2.GIT_STATUS_WT_UNREADABLE:
                file.add_emblem("emblem-readonly")
            case pygit2.GIT_STATUS_IGNORED:
                file.add_emblem("emblem-dropbox-selsync")
            case pygit2.GIT_STATUS_CONFLICTED:
                file.add_emblem("software-update-urgent")
            case _:
                # special case if file has WT and INDEX status
                if status != pygit2.GIT_STATUS_CURRENT:
                    file.add_emblem("emblem-important")

    def __create_menu_item_name(self, name, additional=""):
        item_name = "TurtleMenuProvider::"
        if len(additional) > 0:
            item_name += additional + "::"

        item_name += name

        return item_name


class TurtleStatusChecker:
    """ turtle status checker """

    path = None
    repo = None

    def __init__(self, path):
        self.path = path
        self.repo = pygit2.Repository(path)

    def check_folder(self):
        """ check status of folder """
        status = pygit2.GIT_STATUS_CURRENT
        try:
            current_folder = self.repo.workdir
            new_repo_status = {}
            ignored_folders = []

            if Path(self.path) == Path(self.repo.workdir):
                new_repo_status = self.repo.status(ignored=True)
            else:
                current_folder = str(Path(self.path).relative_to(self.repo.workdir)) + "/"
                repo_status = self.repo.status(ignored=True)

                for key, value in repo_status.items():
                    if value == pygit2.GIT_STATUS_IGNORED:
                        if current_folder.startswith(key):
                            # folder is ignored so we can return value already
                            return pygit2.GIT_STATUS_IGNORED
                        else:
                            ignored_folders.append(key)
                    elif key.startswith(current_folder):
                        # item is in current folder
                        new_repo_status[key] = value

            status = self.__check_specific_folder(new_repo_status, current_folder, ignored_folders)
        except Exception as _ex:
            pass

        return status

    def __check_specific_folder(self, repo_status, current_folder, ignored_folders):
        status = pygit2.GIT_STATUS_CURRENT

        if len(repo_status) > 0:
            if current_folder in repo_status:
                if repo_status[current_folder] == pygit2.GIT_STATUS_IGNORED:
                    # folder is ignored, we can return at once
                    return pygit2.GIT_STATUS_IGNORED

            status_modified = [
                pygit2.GIT_STATUS_CONFLICTED,
                pygit2.GIT_STATUS_WT_TYPECHANGE,
                pygit2.GIT_STATUS_WT_MODIFIED,
                # we treat index changed status as regular wt changed status inside a folder
                pygit2.GIT_STATUS_INDEX_TYPECHANGE,
                pygit2.GIT_STATUS_INDEX_MODIFIED,
            ]

            try:
                values = repo_status.values()
                if any(status in status_modified for status in values):
                    status = pygit2.GIT_STATUS_WT_MODIFIED
                else:
                    wt_new_files = 0
                    index_new_files = 0
                    has_ignored_files = False
                    if pygit2.GIT_STATUS_WT_NEW in values:
                        wt_new_files = sum(i == pygit2.GIT_STATUS_WT_NEW for i in values)
                    if pygit2.GIT_STATUS_INDEX_NEW in values:
                        index_new_files = sum(i == pygit2.GIT_STATUS_INDEX_NEW for i in values)

                    if wt_new_files > 0 or index_new_files > 0 or len(ignored_folders) > 0:
                        files_in_folder = []
                        for current_path, subdirs, files in os.walk(self.path):
                            # do not consider ignored folders
                            current_path_relative = str(Path(current_path)
                                                        .relative_to(self.repo.workdir)) + "/"
                            if current_path_relative not in ignored_folders and not any(
                                current_path_relative
                                .endswith(ignored_folder) for ignored_folder in ignored_folders):
                                for file in files:
                                    files_in_folder.append(current_path_relative + file)
                            else:
                                # ignore all subdirectories if current_path is ignored
                                subdirs.clear()
                                has_ignored_files = True

                        # only set new / ignored status if there are no other files in the folder
                        if wt_new_files + index_new_files == len(files_in_folder):
                            if index_new_files > 0:
                                status = pygit2.GIT_STATUS_INDEX_NEW
                            elif wt_new_files > 0:
                                status = pygit2.GIT_STATUS_WT_NEW
                            elif has_ignored_files:
                                status = pygit2.GIT_STATUS_IGNORED
            except Exception as _ex:
                pass
        else:
            content = os.listdir(current_folder)
            if len(content) == 0:
                status = pygit2.GIT_STATUS_INDEX_NEW

        return status

if __name__ == "__main__":
    # print(f"process started:\t{time.time()}")
    if len(sys.argv) > 1:
        checker = TurtleStatusChecker(sys.argv[1])
        final_status = checker.check_folder()

        print(final_status)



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
