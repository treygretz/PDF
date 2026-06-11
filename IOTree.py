import tkinter as tk
from tkinter import ttk
import re

class IOModel:
    def __init__(self):
        self.data = {
            "EtherCAT": 
                        {
                        "Main Rack": [],
                        "Console Rack": [],
                        "SPC Rack": [],
                        "Extruder 1 Rack": [],
                        "Extruder 2 Rack": [],
                        "Extruder 3 Rack": [],
                        "Extruder 4 Rack": [],
                        "Extruder 5 Rack": [],
                        "Extruder 6 Rack": []
                        }
                    }
    # ---------- BUILD TREE ----------
    def build_tree(self, tree:ttk.Treeview):
        tree.delete(*tree.get_children())

        parent = tree.insert(parent="", index="end", text="EtherCAT", open=True)
        print(self.data["EtherCAT"].items())
        for rack, items in self.data["EtherCAT"].items():
            rack_node = tree.insert(parent, "end", text=rack, open=True)

            for i, item in enumerate(items):
                tree.insert(
                    rack_node,
                    "end",
                    text=item,
                    values=(i)
                )
    # ---------- GET SELECTION ----------
    def get_selected_info(self, tree: ttk.Treeview):
        selected = tree.selection()
        if not selected:
            return None, None, None

        item_id = selected[0]
        values = tree.item(item_id, "values")

        if not values:
            return None, None, None  # clicked rack/root

        index = int(values[0])

        # Get rack from parent node
        parent_id = tree.parent(item_id)
        rack = tree.item(parent_id, "text")

        value = self.data["EtherCAT"][rack][index]

        return rack, index, value

    # ---------- ADD ----------
    def add_manual(self, root:tk, entry:ttk.Entry, tree:ttk.Treeview):
        value = entry.get().strip()

        if not re.match(r"EL\d{4}", value):
            print("Invalid format")
            return

        rack, index, _ = self.get_selected_info(tree)
        if rack is None:
            return

        self.data["EtherCAT"][rack].insert(index + 1, value)

        self.build_tree(tree)
        entry.delete(0, tk.END)

    # ---------- MOVE ----------
    def move_up(self, tree:ttk.Treeview):
        rack, index, _ = self.get_selected_info(tree)
        currentrack = tree.item(tree.parent(tree.selection()[0]))
        currentindex = int(tree.item(tree.selection(), "values")[0])
        if rack is None:
            return

        data = self.data["EtherCAT"][rack]
        if index == 0:
            data[index], data[len(data) - 1] = data[len(data) - 1], data[index] 
        else:
            data[index], data[index - 1] = data[index - 1], data[index]

        self.build_tree(tree)


    def move_down(self, tree:ttk.Treeview):
        rack, index, _ = self.get_selected_info(tree)
        if rack is None:
            return

        data = self.data["EtherCAT"][rack]
        if index >= len(data) - 1:
            data[index], data[0] = data[0], data[index]
        
        else:
            data[index], data[index + 1] = data[index + 1], data[index]

        self.build_tree(tree)