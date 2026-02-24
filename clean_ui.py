"""
Cleans spiderkdp.ui based on user feedback to remove all branding/Arabic text/Locked features.
"""

import xml.etree.ElementTree as ET

def clean_ui(src, dst):
    tree = ET.parse(src)
    root = tree.getroot()

    # 1. Names of widgets/frames to remove entirely
    # - Locked*, dashboard_5: features that don't work
    # - status: the red banner that says "www.spiderkdp.com"
    remove_names = {"Locked", "Locked2", "Locked3", "dashboard_5", "status"}

    def remove_by_name(parent):
        for child in list(parent):
            if child.tag == "item":
                should_remove = False
                for sub in child:
                    if sub.tag == "widget" and sub.get("name") in remove_names:
                        should_remove = True
                        break
                    if sub.tag == "layout":
                        remove_by_name(sub)
                if should_remove:
                    parent.remove(child)
            elif child.tag == "widget" and child.get("name") in remove_names:
                parent.remove(child)
            else:
                remove_by_name(child)

    remove_by_name(root)

    # 2. Specific widget adjustments
    for widget in root.iter("widget"):
        name = widget.get("name")
        
        # - Remove text from facebook_button
        if name == "facebook_button":
            for prop in widget.iter("property"):
                if prop.get("name") == "text":
                    for s in prop.iter("string"):
                        s.text = ""

        # - Remove the pixmap and text from 'label' (The red pill with Arabic text)
        if name == "label":
            # Remove pixmap property
            pix_prop = None
            for prop in widget.iter("property"):
                if prop.get("name") == "pixmap":
                    pix_prop = prop
                    break
            if pix_prop is not None:
                widget.remove(pix_prop)
            
            # Clear text string
            for prop in widget.iter("property"):
                if prop.get("name") == "text":
                    for s in prop.iter("string"):
                        s.text = ""

    # 3. Update Window Title
    main_window = root.find("./widget[@class='QMainWindow']")
    if main_window is not None:
        for prop in main_window:
            if prop.get("name") == "windowTitle":
                for s in prop.iter("string"):
                    s.text = "KDP Automator 2026"

    ET.register_namespace("", "")
    tree.write(dst, encoding="UTF-8", xml_declaration=True)
    print(f"✅ Full UI cleanup completed: {dst}")


if __name__ == "__main__":
    clean_ui("spiderkdp.ui", "spiderkdp.ui")
