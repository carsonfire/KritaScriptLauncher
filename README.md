# Krita Script Launcher Docker

> [!IMPORTANT]
> The ZIP file for version 1.0.0 was malformed, so... if you got this before, it probably didn't work. Even though there's an update, the old version was fixed. Both ZIP files should install properly now.

Krita 5/6 docker with category tabs to quickly access endless scripts and shortcuts. This is inspired by and similar to the wonderful WORKFLOW BUTTONS docker. The difference is that your functions are listed as plain text, clickable, instead of icon buttons, and divided into categories so you can manage smaller groups of scripts at a time.

If you're new to Krita scripts, they can do almost anything you can imagine to extend Krita's functionality. I will post many of these scripts here on GitHub, or on my [Carson Fire blog](https://carsonfire.wordpress.com/) where you can also get a load of my comics and art. Some scripts are available in the sample scripts folder, above, but you need to manually drop them into a launcher category.

<p align="center">
<img width="526" height="373" alt="image" src="https://github.com/user-attachments/assets/ccb8cb61-00ad-452f-a4e3-0a379af4667d" />
</p>

Some examples of what Krita scripting can do:

- replicate functions but fix default annoyances
- customize cascade/tiling behavior
- maximize/minimize/save all files at once
- manage dockers, such as clicking to toggle particular dockers
- manage layers
- all sorts of shortcuts

## How to use

The default folder for your script collection is `launcher/basic`; Script Launcher will create this automatically if it doesn't already exist. Script Launcher will also pop in a sample script to get you started, `hello_world.py`. This script just says "Hello world!" when you click on it. It will also create `refresh-launcher.py` which can be used to update changes to the launcher while Krita is still running. These are also available in the sample scripts folder, above.

> [!NOTE]
> The use of a script to refresh the launcher instead of a dedicated refresh button is a deliberate choice: all additional UI on a Krita docker makes it increasingly difficult to fit dockers into your work area; the less visible bells and whistles, the better. The refresh script can be moved or deleted based on your workflow; you may not want or need it. The launcher will always refresh on restarting Krita anyway.

Change the default folder in `script_launcher.py` by editing this line:

~~~~~~~~~~~
LAUNCHABLE_SUBDIR = "launcher"
~~~~~~~~~~~

The initial category is `basic`; to change the name of the category, just change the name of the folder. Add more categories by making new folders, and dropping scripts in them. Script Launcher ignores empty folders.

All Krita scripts live in your `pykrita` folder. Here's where to find it:

| OS      | Path                                          |
|:--------|:----------------------------------------------|
| Windows | `%APPDATA%\krita\pykrita`                     |
| Linux   | `~/.local/share/krita/pykrita`                |
| macOS   | `~/Library/Application Support/krita/pykrita` |

Give your scripts descriptive names so later you know what they're supposed to do. If your script creates flowers, call your script `create_flowers.py` and it will be listed in the launcher as "Create Flowers". If your script creates flowers then delivers peace to the entire world, try `create-flowers-and-world-peace.py`. The launcher window scrolls, so the docker fits wherever. Your categories can contain as few or as many scripts as you want; however you want to configure it to make your workflow easy.

For changes to take effect, start/restart Krita.

## How to install

In Krita, go to the menu and select `Import Python Plugin From Web` or `Import Python Plugin From File` from `Tools > Scripts`. Use the following link.

https://github.com/carsonfire/KritaScriptLauncher/releases/latest/download/KritaScriptLauncher.zip

Script Launcher will now appear in `Settings > Dockers` when you start/restart Krita.
