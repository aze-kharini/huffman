"""
Controller for the huffman alog
"""

from huffman import HuffmanModel
from gui_huffman import HuffmanGUI


class HuffmanController():

    def __init__(self, root):
        self.model: HuffmanModel = HuffmanModel()
        self.view: HuffmanGUI = HuffmanGUI(root)

        self.view.set_encode_command(self.start_encoding)
        self.view.set_next_step_command(self.next_step)

    def start_encoding(self):
        """Start the encoding process"""
        text = self.view.get_input_text()
        if not text:
            return

        self.model.init(text)
        self.view.render_graph(self.model.graph())
        self.view.enable_next_step()

    def next_step(self):
        """Perform one step in the huffman algo"""
        if self.model.is_finished():
            self.view.disable_next_step()
            self.model.encode()
            self.view.show_statistics(str(self.model))
            return

        self.model.step()
        self.view.render_graph(self.model.graph())

        if self.model.is_finished():
            self.view.disable_next_step()
            self.model.encode()
            self.view.show_statistics(str(self.model))


if __name__ == "__main__":
    import tkinter as tk
    root = tk.Tk()
    app = HuffmanController(root)
    root.mainloop()
