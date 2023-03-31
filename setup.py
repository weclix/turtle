""" turtlegit setup script """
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
    data_files=[]
)
