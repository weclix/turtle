""" setup devel environment

This file is part of TurtleGit.

TurtleGit is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

TurtleGit is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with TurtleGit. If not, see <https://www.gnu.org/licenses/>. 
"""
import os
import site
import subprocess
from pathlib import Path
from argparse import ArgumentParser
import package_information as info

DRY_RUN = False

def _link(src, dst):
    print(f"linking {src} -> {dst}")
    if not DRY_RUN:
        try:
            os.symlink(src, dst)
        except Exception:
            print("linking failed")

def _unlink(src):
    print(f"unlinking {src}")
    if not DRY_RUN:
        try:
            os.unlink(src)
        except Exception:
            print("unlinking failed")

FILE_PATH = Path(__file__).parent.resolve()

parser = ArgumentParser(
        prog=info.NAME,
        description=info.DESCRIPTION,
    )
subparsers = parser.add_subparsers(dest="subparser")
parent_parser = ArgumentParser(add_help=False)
parent_parser.add_argument("-d", "--dryrun", action="store_true")
parent_parser.add_argument("--user", action="store_true")
parent_parser.add_argument("--plugin", default="nautilus")
install_subparser = subparsers.add_parser("install", parents=[parent_parser])
uninstall_subparser = subparsers.add_parser("uninstall", parents=[parent_parser])

arguments = parser.parse_args()

if not arguments.subparser:
    parser.print_help()
    exit()

DRY_RUN = arguments.dryrun

# define paths and path elements
usr_icons_hicolor = Path("/usr/share/icons/hicolor")
data_icons_hicolor = Path("data/icons/hicolor")
SCHEMA = "de.philippun1.turtlegit.gschema.xml"
scalable_apps = Path("scalable/apps")
usr_local_bin = Path("/usr/bin")
TURTLEGIT_SVG = "de.philippun1.turtlegit.svg"
TURTLEGIT_NAUTILUS_PY = "turtlegit_nautilus.py"
TURTLEGIT_NAUTILUS_GTK3_PY = "turtlegit_nautilus-gtk3.py"
TURTLEGIT = "turtlegit"
TURTLEGIT_CLI = "turtlegit_cli"
if arguments.user:
    site_packages = Path(site.getusersitepackages())
    nautilus_plugin_path = Path.home() / ".local/share/nautilus-python/extensions"
    schemas_path = Path.home() / ".local/share/glib-2.0/schemas"
else:
    site_packages = Path(site.getsitepackages()[-1])
    nautilus_plugin_path = Path("/usr/share/nautilus-python/extensions")
    schemas_path = Path("/usr/share/glib-2.0/schemas")

# install will create symbolic links
if arguments.subparser == "install":
    _link(FILE_PATH / TURTLEGIT, site_packages / TURTLEGIT)
    _link(FILE_PATH / TURTLEGIT_CLI, usr_local_bin / TURTLEGIT_CLI)
    if arguments.plugin == "nautilus":
        _link(FILE_PATH / "plugins" / TURTLEGIT_NAUTILUS_PY,
            nautilus_plugin_path / TURTLEGIT_NAUTILUS_PY)
    elif arguments.plugin == "nautilus-gtk3":
        _link(FILE_PATH / "plugins" / TURTLEGIT_NAUTILUS_GTK3_PY,
            nautilus_plugin_path / TURTLEGIT_NAUTILUS_GTK3_PY)

    _link(FILE_PATH / data_icons_hicolor / scalable_apps / TURTLEGIT_SVG,
          usr_icons_hicolor / scalable_apps / TURTLEGIT_SVG)
    if not DRY_RUN:
        subprocess.run(["gtk-update-icon-cache", usr_icons_hicolor], check=False)

    _link(FILE_PATH / "data" / SCHEMA, schemas_path / SCHEMA)
    if not DRY_RUN:
        subprocess.run(["glib-compile-schemas", schemas_path], check=False)

# uninstall will unlink them
elif arguments.subparser == "uninstall":
    _unlink(site_packages / TURTLEGIT)
    _unlink(usr_local_bin / TURTLEGIT_CLI)
    _unlink(nautilus_plugin_path / TURTLEGIT_NAUTILUS_PY)
    _unlink(nautilus_plugin_path / TURTLEGIT_NAUTILUS_GTK3_PY)
    _unlink(usr_icons_hicolor / scalable_apps / TURTLEGIT_SVG)
    _unlink(schemas_path / SCHEMA)
    if not DRY_RUN:
        subprocess.run(["glib-compile-schemas", schemas_path], check=False)
