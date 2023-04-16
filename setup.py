""" turtlegit setup script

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
from setuptools import setup, find_packages
import package_information as info

dist = setup(
    name=info.NAME,
    version=info.VERSION,
    description=info.DESCRIPTION,
    author=info.AUTHOR,
    author_email=info.AUTHOR_EMAIL,
    license=info.LICENSE,
    url=info.URL,
    packages=find_packages(),
    package_data=
    {
        "turtlegit":
        [
            "dialogs/ui/*.ui"
        ]
    },
    data_files=
    [
        ("share/icons/hicolor/scalable/apps", ["data/icons/hicolor/scalable/apps/turtlegit.svg"]),
        ("share/glib-2.0/schemas", ["data/org.gnome.gitlab.philippun1.turtlegit.gschema.xml"]),
        ("bin", ["turtlegit_cli"]),
        ("share/nautilus-python/extensions", ["plugins/turtlegit_nautilus.py"])
    ]
)
