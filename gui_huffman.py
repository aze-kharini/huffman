"""
Provide an interface to interact with the huffman algorithm
"""

import tkinter as tk
from tkinter import ttk
from PIL import Image, ImageTk
from graphviz import Digraph


class HuffmanGUI():
    """GUI for huffman model"""

    FONT_SIZE = 20
    FONT_NAME = "Helvetica"
    FONT = (FONT_NAME, FONT_SIZE)

    def __init__(self, master):
        self.image_path = "render.png"
        self.master = master

        self.master.geometry("1200x1200")
        self.master.title("Huffman Encoder")
        self.master.configure(bg="white")

        style = ttk.Style()
        style.theme_use('clam')
        style.configure("TButton", font=self.FONT, padding=10, background="white")
        style.configure("TEntry", font=self.FONT)
        style.configure("TLabel", font=self.FONT, background="white")

        self.input_text = ttk.Entry(self.master, width=50, font=self.FONT)
        self.input_text.pack(pady=10)

        self.encode_button = ttk.Button(
                self.master, text="Encode")
        self.encode_button.pack()

        self.next_step_button = ttk.Button(
                self.master, text="Next Step",
                state=tk.DISABLED)
        self.next_step_button.pack(pady=10)

        self.image_label = ttk.Label(self.master)
        self.image_label.pack()

        self.stats_text = tk.Text(self.master, height=15, width=80, font=self.FONT, bg="white", bd=0, relief=tk.FLAT)
        self.stats_text.pack(pady=20)
        self.stats_text.config(state=tk.DISABLED)


    def set_encode_command(self, callback):
        self.encode_button.config(command=callback)

    def set_next_step_command(self, callback):
        self.next_step_button.config(command=callback)

    def get_input_text(self):
        return self.input_text.get()

    def add_tree(self, node, graph, code=""):
        """Add tree to the graph"""
        label = f"{node.symbol}\n{round(node.p, 2)}" \
                if node.symbol else str(round(node.p, 2))
        node_id = str(id(node))
        graph.node(node_id,
                   label=label,
                   width="0.5",
                   height="0.5",
                   fixedSize="true",
                   shape="circle",
                   style="filled",
                   fillcolor="white",
                   fontname=self.FONT_NAME,
                   fontsize=f"{self.FONT_SIZE}",
                   margin="0.05"
                   )

        if node.left:
            left_id = str(id(node.left))
            self.add_tree(node.left, graph, code + "0")
            graph.edge(node_id, left_id, label=code + "0", fontname=self.FONT_NAME, fontsize=f"{self.FONT_SIZE}")

        if node.right:
            right_id = str(id(node.right))
            self.add_tree(node.right, graph, code + "1")
            graph.edge(node_id, right_id, label=code + "1", fontname=self.FONT_NAME, fontsize=f"{self.FONT_SIZE}")

    def render_graph(self, graph):
        """Create a drawing of the current state of the pq"""
        digraph = Digraph(format="png")
        for node in graph:
            self.add_tree(node, digraph)
        digraph.render("render", format="png")
        self.update_image()

    def enable_next_step(self):
        """Start the encoding process"""
        self.next_step_button.config(state=tk.NORMAL)

    def disable_next_step(self):
        """Tells the view that the model finished"""
        self.next_step_button.config(state=tk.DISABLED)

    def update_image(self):
        """Update the image in the gui"""
        try:
            img = Image.open(self.image_path)
            target_width = 1000
            w_percent = target_width / float(img.size[0])
            target_height = min(1000, int((float(img.size[1]) * float(w_percent))))
            img = img.resize((target_width, target_height), Image.LANCZOS)
            photo = ImageTk.PhotoImage(img)
            self.image_label.config(image=photo)
            self.image_label.image = photo
        except FileNotFoundError:
            print("No tree image found yet.")

    def show_statistics(self, stats_string):
        """Display the final statistics in the GUI"""
        self.stats_text.config(state=tk.NORMAL)
        self.stats_text.delete("1.0", tk.END)
        self.stats_text.insert(tk.END, stats_string)
        self.stats_text.config(state=tk.DISABLED)
