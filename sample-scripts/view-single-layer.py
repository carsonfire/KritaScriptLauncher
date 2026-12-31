from krita import *
import os, json

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
STATE_FILE = os.path.join(SCRIPT_DIR, "_solo_state.json")

try:
    doc = Krita.instance().activeDocument()
    if doc is None:
        raise Exception("No active document")

    active = doc.activeNode()
    if active is None:
        raise Exception("No active layer")

    root = doc.rootNode()

    def all_nodes(node):
        result = []
        for child in node.childNodes():
            result.append(child)
            result.extend(all_nodes(child))
        return result

    non_active = [n for n in all_nodes(root) if n != active]

    if os.path.exists(STATE_FILE):
        # --- RESTORE ---
        with open(STATE_FILE, "r") as f:
            saved = json.load(f)
        for n in non_active:
            key = n.uniqueId().toString()   
            n.setVisible(saved.get(n.uniqueId().toString(), True))
        os.remove(STATE_FILE)
        print("Restored visibility state.")
    else:
        # --- SOLO ---
        state = {}
        for n in non_active:
            key = n.uniqueId().toString()   
            state[n.uniqueId().toString()] = n.visible()
            n.setVisible(False)
        with open(STATE_FILE, "w") as f:
            json.dump(state, f)
        print(f"Soloed. State saved to {STATE_FILE}")

    doc.refreshProjection()
except Exception as e:
    print(f"ERROR: {e}")   
