import pdfplumber
import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
import re
import sv_ttk
import xml.etree.ElementTree as ET
from IOTree import IOModel

root = tk.Tk()
pdf_path = r"C:\Users\tgretzin\Python\PDF\Docs\IORack.pdf"
# ---------- LOAD PDF ----------
pdf = pdfplumber.open(pdf_path)
page = pdf.pages[0]

im = page.to_image(resolution=300)
pil_image_original = im.original

pdf_w, pdf_h = page.width, page.height

right_frame = ttk.Frame(root)
left_frame = ttk.Frame(root, width=300)
canvas = tk.Canvas(right_frame, bg="black")
tree = ttk.Treeview(left_frame, columns=("index"), show="tree")
# ---------- SELECTION ----------
rect_id = None
start_x = start_y = 0

IO = IOModel()

def resize_image(event=None):

    global tk_img

    canvas_w = canvas.winfo_width()
    canvas_h = canvas.winfo_height()

    if canvas_w < 10 or canvas_h < 10:
        return

    img_w, img_h = pil_image_original.size
    scale = min(canvas_w / img_w, canvas_h / img_h)

    new_w = int(img_w * scale)
    new_h = int(img_h * scale)

    resized = pil_image_original.resize((new_w, new_h), Image.LANCZOS)
    tk_img = ImageTk.PhotoImage(resized)

    canvas.delete("all")

    offset_x = (canvas_w - new_w) // 2
    offset_y = (canvas_h - new_h) // 2

    canvas.create_image(offset_x, offset_y, anchor="nw", image=tk_img)

    canvas.scale_factor = scale
    canvas.img_offset_x = offset_x
    canvas.img_offset_y = offset_y

def on_select(event):
    selected_item = tree.selection()
    print(selected_item)

def on_closing():
    print("Closing PDF safely...")
    pdf.close()
    root.destroy()
# ---------- EXPORT XML ----------
def export_to_xml():
    root_xml = ET.Element("System")

    for network, racks in IO.items():
        net_elem = ET.SubElement(root_xml, "Network", name=network)

        for rack_name, modules in racks.items():
            rack_elem = ET.SubElement(net_elem, "Rack", name=rack_name)

            for module in modules:
                mod_elem = ET.SubElement(rack_elem, "Module")
                mod_elem.text = module

    tree_xml = ET.ElementTree(root_xml)
    tree_xml.write("output.xml", encoding="utf-8", xml_declaration=True)

    print("Exported to output.xml")
def on_mouse_down(event):
    global start_x, start_y, rect_id

    start_x, start_y = event.x, event.y

    if rect_id:
        canvas.delete(rect_id)

    rect_id = canvas.create_rectangle(
        start_x, start_y, start_x, start_y,
        outline="red", width=2
    )

def on_mouse_drag(event):
    canvas.coords(rect_id, start_x, start_y, event.x, event.y)

def on_mouse_up(event):
    x0, x1 = sorted([start_x, event.x])
    y0, y1 = sorted([start_y, event.y])

    # Adjust for offset
    x0 -= canvas.img_offset_x
    x1 -= canvas.img_offset_x
    y0 -= canvas.img_offset_y
    y1 -= canvas.img_offset_y

    scale = canvas.scale_factor

    x0_img = x0 / scale
    x1_img = x1 / scale
    y0_img = y0 / scale
    y1_img = y1 / scale

    img_w, img_h = pil_image_original.size
    scale_x = pdf_w / img_w
    scale_y = pdf_h / img_h

    x0_pdf = x0_img * scale_x
    x1_pdf = x1_img * scale_x
    y0_pdf = y0_img * scale_y
    y1_pdf = y1_img * scale_y

    cropped = page.crop((x0_pdf, y0_pdf, x1_pdf, y1_pdf))
    text = cropped.extract_text() or ""

    IO.data["EtherCAT"]["Main Rack"].clear()

    for word in text.split():
        m = re.search(r"(EL\d{4})", word)
        if m:
            IO.data["EtherCAT"]["Main Rack"].append(m.group(1))

    IO.data["EtherCAT"]["Main Rack"].append("EL9011")

    IO.build_tree(tree)

def main():
    # ---------- TK WINDOW ----------
    root.title("IO Extractor")
    root.state("zoomed")
    root.protocol("WM_DELETE_WINDOW", on_closing)

    # Layout
    left_frame.pack(side="left", fill="y")


    right_frame.pack(side="right", fill="both", expand=True)

    # ---------- TREE ----------
    tree.pack(fill="both", expand=True)

    entry = ttk.Entry(left_frame)
    entry.pack(fill="x", padx=5, pady=5)

    # ---------- BUTTONS ----------
    ttk.Button(left_frame, text="Add IO", command= lambda: IO.add_manual(root, entry, tree)).pack(fill="x")
    ttk.Button(left_frame, text="Move Up", command= lambda: IO.move_up(tree)).pack(fill="x")
    ttk.Button(left_frame, text="Move Down", command= lambda: IO.move_down(tree)).pack(fill="x")
    ttk.Button(left_frame, text="Export XML", command= lambda: export_to_xml).pack(fill="x")

    entry.bind("<Return>", lambda e: IO.add_manual(root, entry, tree))


    # ---------- CANVAS ----------

    canvas.pack(fill="both", expand=True)

    tk_img = None
    canvas.scale_factor = 1
    canvas.img_offset_x = 0
    canvas.img_offset_y = 0
    canvas.bind("<Configure>", resize_image)
    canvas.bind("<ButtonPress-1>", on_mouse_down)
    canvas.bind("<B1-Motion>", on_mouse_drag)
    canvas.bind("<ButtonRelease-1>", on_mouse_up)

    # ---------- START ----------
    IO.build_tree(tree)
    tree.bind("<<TreeviewSelect>>", on_select)
    sv_ttk.set_theme("dark")

    root.mainloop()

if __name__ == "__main__":
    main()