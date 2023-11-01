""" install script to install directly on current system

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
import site
import shutil
import subprocess
from pathlib import Path
from argparse import ArgumentParser
import package_information as info

DRY_RUN = False
DEVELOPMENT = False

def _copy_or_link(src, dst):
    action_string = "linking" if DEVELOPMENT else "copying"
    if DRY_RUN:
        action_string += "*"
    print(f"{action_string} {src} -> {dst}")
    if not DRY_RUN:
        try:
            os.makedirs(dst.parent, exist_ok=True)
            if DEVELOPMENT:
                os.symlink(src, dst)
            else:
                if os.path.isfile(src):
                    shutil.copy(src, dst)
                else:
                    shutil.copytree(src, dst, dirs_exist_ok=True)
        except Exception as ex:
            print(f"{action_string} failed: {str(ex)}")

def _remove(src):
    print(f"removing {src}")
    if not DRY_RUN:
        try:
            if os.path.islink(src):
                os.unlink(src)
            elif os.path.isfile(src):
                os.remove(src)
            else:
                shutil.rmtree(src)
        except Exception as ex:
            print(f"removing failed: {str(ex)}")

FILE_PATH = Path(__file__).parent.resolve()

parser = ArgumentParser(
        prog=info.NAME,
        description=info.DESCRIPTION,
    )
subparsers = parser.add_subparsers(dest="subparser")
parent_parser = ArgumentParser(add_help=False)
parent_parser.add_argument(
    "--dryrun",
    action="store_true",
    help="only simulate the steps in a dryrun")
parent_parser.add_argument(
    "--dev",
    action="store_true",
    help="create symlinks instead of copies, which makes development easier")
parent_parser.add_argument(
    "--flatpak",
    action="store_true",
    help="only copy the flatpak nautilus plugin")
parent_parser.add_argument(
    "--user",
    action="store_true",
    help="use the user context ($HOME/.local/share) wherever possible")
parent_parser.add_argument(
    "--plugin",
    default="nautilus",
    help="select plugin to be installed (default: %(default)s)",
    choices=["caja", "nautilus", "nautilus-gtk3", "nemo", "thunar"])
install_subparser = subparsers.add_parser(
    "install",
    parents=[parent_parser],
    help="install the relevant files via copy or symlink")
uninstall_subparser = subparsers.add_parser(
    "uninstall",
    parents=[parent_parser],
    help="remove all the installed files")

arguments = parser.parse_args()

if not arguments.subparser:
    parser.print_help()
    exit()

DRY_RUN = arguments.dryrun
DEVELOPMENT = arguments.dev

# define paths and path elements
data_icons_hicolor = Path("data/icons/hicolor")
SCHEMA = "de.philippun1.turtle.gschema.xml"
DESKTOP = "de.philippun1.turtle.desktop"
scalable_apps = Path("scalable/apps")
symbolic_apps = Path("symbolic/apps")
TURTLE_SVG = "de.philippun1.turtle.svg"
TURTLE_SYMBOLIC_SVG = "de.philippun1.turtle-symbolic.svg"
TURTLE_NAUTILUS_PY = "turtle_nautilus.py"
TURTLE_NAUTILUS_FLATPAK_PY = "turtle_nautilus_flatpak.py"
TURTLE_NAUTILUS_GTK3_PY = "turtle_nautilus-gtk3.py"
TURTLE_NAUTILUS_COMPARE_PY = "turtle_nautilus_compare.py"
TURTLE_CAJA_PY = "turtle_caja.py"
TURTLE_NEMO_PY = "turtle_nemo.py"
TURTLE_THUNAR_PY = "turtle_thunar.py"
TURTLEVCS = "turtlevcs"
TURTLE_CLI = "turtle_cli"

if not arguments.user:
    # check for immutable filesystems, i.e. OSTree
    is_root = os.getuid() == 0
    can_write_to_usr_bin = os.access("/usr/bin", os.W_OK)
    if is_root and not can_write_to_usr_bin:
        print("Readonly filesystem detected.")
        print("Please run with parameter --user.")
        exit()

# FIXME: These should respect the xdg-spec
if arguments.user:
    usr_bin = Path.home() / ".local/bin"
    usr_icons_hicolor = Path.home() / ".local/share/icons/hicolor"
    usr_share_applications = Path.home() / ".local/share/applications"
    site_packages = Path(site.getusersitepackages())
    nautilus_plugin_path = Path.home() / ".local/share/nautilus-python/extensions"
    schemas_path = Path.home() / ".local/share/glib-2.0/schemas"
else:
    usr_bin = Path("/usr/bin")
    usr_icons_hicolor = Path("/usr/share/icons/hicolor")
    usr_share_applications = Path("/usr/share/applications")
    site_packages = Path(site.getsitepackages()[-1])
    nautilus_plugin_path = Path("/usr/share/nautilus-python/extensions")
    schemas_path = Path("/usr/share/glib-2.0/schemas")

# install will create symbolic links
if arguments.subparser == "install":
    if arguments.flatpak:
        if arguments.plugin == "nautilus":
            _copy_or_link(FILE_PATH / "plugins" / TURTLE_NAUTILUS_FLATPAK_PY,
                    nautilus_plugin_path / TURTLE_NAUTILUS_FLATPAK_PY)
        else:
            print("Currently only nautilus plugin is supported with flatpak")
    else:
        _copy_or_link(FILE_PATH / TURTLEVCS, site_packages / TURTLEVCS)
        _copy_or_link(FILE_PATH / TURTLE_CLI, usr_bin / TURTLE_CLI)
        _copy_or_link(FILE_PATH / "data" / DESKTOP, usr_share_applications / DESKTOP)
        if arguments.plugin == "nautilus":
            _copy_or_link(FILE_PATH / "plugins" / TURTLE_NAUTILUS_PY,
                nautilus_plugin_path / TURTLE_NAUTILUS_PY)
            _copy_or_link(FILE_PATH / "plugins" / TURTLE_NAUTILUS_COMPARE_PY,
                nautilus_plugin_path / TURTLE_NAUTILUS_COMPARE_PY)
        elif arguments.plugin == "nautilus-gtk3":
            _copy_or_link(FILE_PATH / "plugins" / TURTLE_NAUTILUS_GTK3_PY,
                nautilus_plugin_path / TURTLE_NAUTILUS_GTK3_PY)
        elif arguments.plugin == "caja":
            _copy_or_link(FILE_PATH / "plugins" / TURTLE_CAJA_PY,
                nautilus_plugin_path / TURTLE_CAJA_PY)
        elif arguments.plugin == "nemo":
            _copy_or_link(FILE_PATH / "plugins" / TURTLE_NEMO_PY,
                nautilus_plugin_path / TURTLE_NEMO_PY)
        elif arguments.plugin == "thunar":
            _copy_or_link(FILE_PATH / "plugins" / TURTLE_THUNAR_PY,
                nautilus_plugin_path / TURTLE_THUNAR_PY)

        _copy_or_link(FILE_PATH / data_icons_hicolor / scalable_apps / TURTLE_SVG,
            usr_icons_hicolor / scalable_apps / TURTLE_SVG)
        _copy_or_link(FILE_PATH / data_icons_hicolor / symbolic_apps / TURTLE_SYMBOLIC_SVG,
            usr_icons_hicolor / symbolic_apps / TURTLE_SYMBOLIC_SVG)
        if not DRY_RUN:
            subprocess.run(["gtk-update-icon-cache", usr_icons_hicolor], check=False)

        _copy_or_link(FILE_PATH / "data" / SCHEMA, schemas_path / SCHEMA)
        if not DRY_RUN:
            subprocess.run(["glib-compile-schemas", schemas_path], check=False)

# uninstall will unlink them
elif arguments.subparser == "uninstall":
    _remove(site_packages / TURTLEVCS)
    _remove(usr_bin / TURTLE_CLI)
    _remove(usr_share_applications / DESKTOP)
    _remove(nautilus_plugin_path / TURTLE_NAUTILUS_PY)
    _remove(nautilus_plugin_path / TURTLE_NAUTILUS_FLATPAK_PY)
    _remove(nautilus_plugin_path / TURTLE_NAUTILUS_GTK3_PY)
    _remove(nautilus_plugin_path / TURTLE_NAUTILUS_COMPARE_PY)
    _remove(nautilus_plugin_path / TURTLE_CAJA_PY)
    _remove(nautilus_plugin_path / TURTLE_NEMO_PY)
    _remove(nautilus_plugin_path / TURTLE_THUNAR_PY)
    _remove(usr_icons_hicolor / scalable_apps / TURTLE_SVG)
    _remove(usr_icons_hicolor / symbolic_apps / TURTLE_SYMBOLIC_SVG)
    _remove(schemas_path / SCHEMA)
    if not DRY_RUN:
        subprocess.run(["glib-compile-schemas", schemas_path], check=False)
