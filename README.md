# TurtleGit

TurtleGit is a gtk4 + libadwaita frontend for pygit2 with nautilus plugin support. The project is currently in a very early development stage.

Currently most of the main functionality is implemented: commit, sync (pull+push), pull, push, checkout, create branch, log, settings and about dialogs.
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

## Setup
### TurtleGit Installation
You can install all the relevant files onto your system directly with the install.py script
```
# sudo python setup.py install [--user]
```
To remove it again you can use
```
# sudo python install.py uninstall [--user]
```

### TurtleGit Executable
Copy the turtlegit_cli to a known binary folder
```
# sudo cp turtlegit_cli /usr/bin/turtlegit_cli
```

### Nautilus Plugin
Copy the nautilus plugin file to the extension folder
```
# sudo cp plugins/turtlegit_nautilus.py /usr/share/nautilus-python/extensions/turtlegit_nautilus.py
```
Or in user context
```
# cp plugins/turtlegit_nautilus.py ~/.local/share/nautilus-python/extensions/turtlegit_nautilus.py
```

### TurtleGit Python Package
You can install the python package directly with
```
# sudo python setup.py install
```

### Development Setup
You can also setup a development environment
```
# sudo python install.py install --dev
```
This will create all the relevant symlinks to develop TurtleGit directly in your project folder. To remove the symlinks use the `uninstall` parameter.

If you change the nautilus plugin, you have to restart nautilus with
```
# nautilus -q
# nautilus --no-desktop
```

## Packaging
There is a separate repo for packaging https://gitlab.gnome.org/philippun1/turtlegit-packaging
