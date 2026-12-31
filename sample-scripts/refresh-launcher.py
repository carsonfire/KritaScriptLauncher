from krita import Krita

# requires Krita Script Launcher v.1.2.0+

def main():
    for docker in Krita.instance().dockers():
        if docker.objectName() == "script_launcher_docker":
            docker.refresh()
            return
    print("Script Launcher docker not found")
    
