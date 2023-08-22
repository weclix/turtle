""" turtlevcs module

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
import gi
import pygit2
from gi.repository import Gio
gi.require_version("Adw", "1")
from gi.repository import Adw

status_map = {
    pygit2.GIT_STATUS_CURRENT: "current",
    pygit2.GIT_STATUS_INDEX_NEW: "new",
    pygit2.GIT_STATUS_INDEX_MODIFIED: "modified",
    pygit2.GIT_STATUS_INDEX_DELETED: "deleted",
    pygit2.GIT_STATUS_INDEX_RENAMED: "renamed",
    pygit2.GIT_STATUS_INDEX_TYPECHANGE: "typechange",
    pygit2.GIT_STATUS_WT_NEW: "new",
    pygit2.GIT_STATUS_WT_MODIFIED: "modified",
    pygit2.GIT_STATUS_WT_DELETED: "deleted",
    pygit2.GIT_STATUS_WT_TYPECHANGE: "typechange",
    pygit2.GIT_STATUS_WT_RENAMED: "renamed",
    pygit2.GIT_STATUS_WT_UNREADABLE: "unreadable",
    pygit2.GIT_STATUS_IGNORED: "ignored",
    pygit2.GIT_STATUS_CONFLICTED: "conflicted",
}

delta_status_map = {
    pygit2.GIT_DELTA_ADDED: "added",
    pygit2.GIT_DELTA_CONFLICTED: "conflicted",
    pygit2.GIT_DELTA_COPIED: "copied",
    pygit2.GIT_DELTA_DELETED: "deleted",
    pygit2.GIT_DELTA_IGNORED: "ignored",
    pygit2.GIT_DELTA_MODIFIED: "modified",
    pygit2.GIT_DELTA_RENAMED: "renamed",
    pygit2.GIT_DELTA_TYPECHANGE: "typechange",
    pygit2.GIT_DELTA_UNMODIFIED: "unmodified",
    pygit2.GIT_DELTA_UNREADABLE: "unreadable",
    pygit2.GIT_DELTA_UNTRACKED: "untracked",
}

VERSION = "0.6"
TURTLE_APP_ID = "de.philippun1.turtle"

THEME_COLORS = [
    # TODO use theme specific colors
    # these are colors from the GNOME color palette
    (98, 160, 234),
    (87, 227, 137),
    (248, 228, 92),
    (255, 163, 72),
    (237, 51, 59),
    (192, 97, 203),
    (181, 131, 90),
]

THEME_COLORS_DARK = [
    # TODO use theme specific colors
    # these are colors from the GNOME color palette
    (26, 95, 180),
    (38, 162, 105),
    (229, 165, 10),
    (198, 70, 0),
    (165, 29, 45),
    (97, 53, 131),
    (99, 69, 44),
]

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

def has_index_status(status):
    """ check if a status contains an index status """
    index_status = status & STATUS_INDEX_BITMAP
    return index_status > 0, index_status

def has_worktree_status(status):
    """ check if a status contains an index status """
    wt_status = status & STATUS_WT_BITMAP
    return wt_status > 0, wt_status

def get_theme_colors():
    """ get theme colors depending on dark or light theme"""
    style_manager = Adw.StyleManager()
    colors = THEME_COLORS_DARK if style_manager.get_dark() else THEME_COLORS

    return colors

def get_theme_color_by_index(index):
    """ get color hex string of a theme color defined in THEME_COLORS """
    colors = get_theme_colors()

    if index < len(colors):
        (red, green, blue) = colors[index]
        color = "#%02x%02x%02x" % (red, green, blue)
        return color

    return "blue"

def get_full_version():
    """ get full version string of turtle """
    try:
        repo = pygit2.Repository(os.path.realpath(__file__))
        return f"{VERSION}-{repo.get(repo.head.target.hex).short_id}"
    except Exception:
        pass
    return VERSION

def launch_dialog(module, args):
    """ helper function to launch a turtle dialog """
    basedir, _ = os.path.split(os.path.dirname(os.path.realpath(__file__)))
    path = os.path.join(basedir, "turtlevcs", "dialogs", module + ".py")

    executable = sys.executable
    if os.path.exists(path):
        if "PYTHON" in list(os.environ.keys()):
            executable = os.environ["PYTHON"]
        subprocess.run([executable, path] + args, cwd=basedir, check=False)

    else:
        path = os.path.join(basedir, "turtlevcs", "dialogs", "__init__.py")
        if os.path.exists(path):
            subprocess.run([executable, path, "turtlevcs module '" +
                           module + "' not available"], cwd=basedir, check=False)


def get_author(repo):
    """ get the author signature """
    if isinstance(repo, pygit2.Repository):
        return repo.default_signature


def get_keypair():
    """ get the ssh keypair """
    settings = get_settings()
    if settings:
        if settings.get_boolean("ssh-instead-agent"):
            key = settings.get_string("ssh-key")
            if len(key) > 0 and os.path.exists(key):
                return pygit2.Keypair("git", f"{key}.pub", key, "")
        else:
            agent = settings.get_string("agent")
            if len(agent) > 0:
                return pygit2.KeypairFromAgent(agent)

    raise UserWarning("no credentials available")

def get_settings():
    """ get the gio settings object """
    schemas = Gio.Settings.list_schemas()
    if TURTLE_APP_ID in schemas:
        return Gio.Settings(schema_id=TURTLE_APP_ID)

    return None
