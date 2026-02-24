import xml.etree.ElementTree as ET

tree = ET.parse("spiderkdp.ui")
root = tree.getroot()

for el in root.iter("string"):
    if el.text and el.text.strip():
        print(f"TEXT: {el.text.strip()}")

for widget in root.iter("widget"):
    pixmap = widget.find("./property[@name='pixmap']/pixmap")
    if pixmap is not None:
        print(f"WIDGET {widget.get('name')} HAS PIXMAP: {pixmap.get('resource') or pixmap.text}")
