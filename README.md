<img style="vertical-align: middle;" src="data/icons/hicolor/scalable/apps/de.philippun1.turtle.svg" width="120" height="120" align="left">

# Turtle

A version control system

Turtle is a gtk4 + libadwaita frontend for pygit2 with nautilus plugin support. The project is currently in a very early development stage.

Currently most of the main functionality is implemented: commit, sync (pull+push), pull, push, checkout, create branch, init, clone, remotes, log, settings and about dialogs.
![dialogs](img/dialogs.png)

The Nautilus plugin provides emblems for git repositories and menu entries for the context menu. The emblems will use the icons from your selected theme.
![emblems](img/emblems.png)

Currently only ssh login is possible for remote operations.

## System Requirements
* gtk4
* libadwaita        >= 1.2
* python3-pygit2

Nautilus plugin
* nautilus-python   >= 4.0

On Ubuntu/Debian you can run
```
# sudo apt install python3-pygit2 python3-nautilus meld
```

On Fedora you can run
```
# sudo dnf install python-pygit2 python-nautilus meld
```

## Setup

### Turtle Installation
You can install all the relevant files onto your system directly with the install.py script
```
# python install.py install [--user]
```
To remove it again you can use
```
# python install.py uninstall [--user]
```

### Turtle Python Package
You can install the python package directly with
```
# pip3 install . [--user]
```

### Development Setup
You can also setup a development environment
```
# python install.py install --dev [--user]
```
This will create all the relevant symlinks to develop Turtle directly in your project folder. To remove the symlinks use the `uninstall` parameter.

If you change the nautilus plugin, you have to restart nautilus with
```
# nautilus -q
# nautilus --no-desktop
```
