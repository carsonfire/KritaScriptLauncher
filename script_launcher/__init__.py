from krita import DockWidgetFactory, DockWidgetFactoryBase
from .script_launcher import ScriptLauncherDocker

Application.addDockWidgetFactory(
    DockWidgetFactory(
        "script_launcher_docker",
        DockWidgetFactoryBase.DockPosition.DockRight,   # ← this is the Krita 6 way
        ScriptLauncherDocker
    )
)
