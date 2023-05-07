# TurtleGit

TurtleGit is a gtk4 + libadwaita frontend for pygit2 with nautilus plugin support. The project is currently in a very early development stage.

Currently most of the main functionality is implemented: commit, sync (pull+push), pull, push, checkout, create branch, log, settings and about dialogs.

The Nautilus plugin provides emblems for git repositories and menu entries for the context menu. Emblems are currently disabled by default, because theay are still calculated in the nautilus main thread and might freeze up Nautilus with big repositories. You can enable it in the settings though.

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
### TurtleGit Python Package
You can install the python package directly with
```
# sudo python setup.py install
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

### Development Setup
You can also setup a development environment
```
# sudo python setup_development.py install
```
This will create all the relevant symlinks to develop TurtleGit directly in your project folder. To remove the symlinks
```
# sudo python setup_development.py uninstall
```

If you change the nautilus plugin, you have to restart nautilus with
```
# nautilus -q
# nautilus --no-desktop
```

## Packaging
There is a separate repo for packaging https://gitlab.gnome.org/philippun1/turtlegit-packaging
