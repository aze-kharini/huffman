"""
Create a program which computes huffman codes
"""

from __future__ import annotations
from copy import deepcopy
from typing import Optional
from math import log2
from graphviz import Digraph


class Node():
    """
    Represent the node in the huffman code tree
    """

    def __init__(self, p: float,
                 symbol: Optional[str] = "",
                 left: Optional[Node] = None, right: Optional[Node] = None):
        self.p = p
        self.symbol = symbol
        self.left = left
        self.right = right

    def _leaf(self):
        if self.left is None and self.right is None:
            return True
        return False

    def huffman(self):
        """Create a dictionary of encodings based on the current structure"""
        codes = {}
        if self._leaf():
            return codes
        code = ""
        self._huffman(codes, code)
        return codes

    def _huffman(self, codes, code):
        if self._leaf():
            codes[self.symbol] = code

        if self.left is not None:
            self.left._huffman(codes, code + "0")
        if self.right is not None:
            self.right._huffman(codes, code + "1")


class HeapPQ():
    """
    min heap priority queue
    """

    def __init__(self):
        self.queue = []

    def __str__(self):
        return " ".join([str(i) for i in self.queue])

    def len(self):
        """Length of the queue"""
        return len(self.queue)

    def insert(self, value, data):
        """Insert value data pair into heap"""
        self.queue.append((value, data))
        self._up(len(self.queue) - 1)

    def return_popped(self,
                      popped: tuple[int, Node] | tuple[None, None],
                      return_priority: bool) -> tuple[int, Node] | Node | tuple[None, None] | None:
        """Returns either priority and data or just priority"""
        if return_priority:
            return popped
        return popped[1]

    def pop(self, return_priority: bool = False):
        """return the smallest data pair"""
        if len(self.queue) == 0:
            return self.return_popped((None, None), return_priority)
        popped = self.queue[0]
        self.queue[0] = self.queue[-1]
        self.queue.pop()
        if len(self.queue) == 0:
            return self.return_popped(popped, return_priority)
        self._down(0)
        return self.return_popped(popped, return_priority)

    def get_graph(self) -> list[Node]:
        """Get the representation of the graph currently in the pq"""
        return list(map(lambda x: x[1], self.queue))

    def _parent_index(self, index):
        if index == 0:
            return 0
        return (index - 1) // 2

    def _up(self, index):
        _parent_index = self._parent_index(index)
        if self.queue[_parent_index][0] > self.queue[index][0]:
            self._swap(_parent_index, index)
            self._up(_parent_index)

    def _swap(self, i1, i2):
        temp = self.queue[i2]
        self.queue[i2] = self.queue[i1]
        self.queue[i1] = temp

    def _left_index(self, index):
        return 2*index + 1

    def _right_index(self, index):
        return 2*index + 2

    def _down(self, index):
        if self._left_index(index) > len(self.queue) - 1:
            return

        smaller_child_index = self._left_index(index)
        if self._right_index(index) < len(self.queue):
            if self.queue[self._right_index(index)][0] < \
                    self.queue[self._left_index(index)][0]:
                smaller_child_index = self._right_index(index)

        if self.queue[index][0] > self.queue[smaller_child_index][0]:
            self._swap(index, smaller_child_index)
            self._down(smaller_child_index)


def test_pq():
    """Test the priority queue"""
    alphabet = "abcdabcaba"
    char_counts = {}
    for char in alphabet:
        char_counts[char] = char_counts.get(char, 0) + 1
    print(char_counts)
    minq = HeapPQ()
    for char, count in char_counts.items():
        minq.insert(count, char)
    print(minq)
    print(f"Popped the top: {minq.pop()}")
    print(minq)
    print(f"Popped the top: {minq.pop()}")
    print(minq)
    minq.insert(1, "z")
    print("Inserted (1, 'z')")
    print(minq)
    print(f"Popped the top: {minq.pop()}")
    print(minq)
    print(f"Popped the top: {minq.pop()}")
    print(minq)
    print(f"Popped the top: {minq.pop()}")
    print(minq)


class HuffmanModel():
    """Provide a model for the huffman algorithm"""

    DEFAULT_TEXT = "ABABC"

    def __init__(self,
                 input_text: str = DEFAULT_TEXT):
        self.text = input_text
        self.compressed: str = ""
        self.char_counts: dict[str, int] = {}
        self.minpq: HeapPQ = HeapPQ()
        self.encoding_tree: Node | None = None
        self.encoding: dict[str, str] = {}

    def wipe(self):
        """Wipe the state"""
        self.text = self.DEFAULT_TEXT
        self.compressed = ""
        self.char_counts = {}
        self.minpq = HeapPQ()
        self.encoding_tree = None
        self.encoding = {}

    def __str__(self):
        """Prints stats and info about compression"""
        lines = [
            "Huffman Compression Stats",
            "---------------------------",
            f"Shannon Entropy:        {round(self.entropy(), 3)} bits/char",
            f"Average Bits per Char:  {round(self.avg_compression(), 3)} bits",
            f"Compression Ratio:      {round(self.compression_ration() * 100, 2)}%",
            "",
            "Original Text:",
            self.text,
            "",
            "Compressed Bitstring:",
            self.compressed,
            "",
            "Decompressed Text:",
            self.decode()
        ]
        return "\n".join(lines)

    def graph(self) -> list[Node]:
        """Return a graph view of the minpq"""
        return self.minpq.get_graph()

    def compression_ration(self):
        """compute the compression ration"""
        original_bits = 8 * len(self.text)
        compressed_bits = len(self.compressed)
        return compressed_bits / original_bits

    def avg_compression(self) -> float:
        """Calculate the average compression"""
        return len(self.compressed)/len(self.text)

    def compute_char_counts(self):
        """Computes char counts"""
        for char in self.text:
            self.char_counts[char] = self.char_counts.get(char, 0) + 1

    def compute_total_count(self) -> int:
        """Computes the total count of characters"""
        return len(self.text)

    def entropy(self) -> float:
        """compute shannon entropy"""
        s: float = 0
        total_count = self.compute_total_count()
        for count in self.char_counts.values():
            p = count/total_count
            s += p * log2(p)
        return -s

    def create_minpq(self):
        """Inits the min heap pq"""
        total_count = self.compute_total_count()
        for char, count in self.char_counts.items():
            p = count/total_count
            node = Node(p=p, symbol=char)
            self.minpq.insert(p, node)

    def huffman_step(self):
        """Perform one step in the huffman algo"""
        left = self.minpq.pop()
        right = self.minpq.pop()
        p_sum = left.p + right.p
        parent = Node(p=p_sum, left=left, right=right)
        self.minpq.insert(p_sum, parent)

    def is_finished(self) -> bool:
        """Checks if the tree was completed"""
        return self.minpq.len() <= 1

    def compress(self):
        """Compresses the current text"""
        self.compressed = "".join([self.encoding[char] for char in self.text])

    def compute_decoding(self) -> dict[str, str]:
        """Compute decoding from encoding"""
        return dict((v, k) for k, v in self.encoding.items())

    def decode(self) -> str:
        """decode the compressed"""
        decoding = self.compute_decoding()
        decoded = ""
        current_char = ""
        for char in self.compressed:
            current_char += char
            if current_char in decoding:
                decoded += decoding[current_char]
                current_char = ""
        return decoded

    def init(self, input_text: Optional[str] = None):
        """Prepare for the algorithm"""
        self.wipe()
        if input_text:
            self.text = input_text

        self.compute_char_counts()
        self.create_minpq()

    def step(self):
        """Step once through algo"""
        if self.is_finished():
            return

        self.huffman_step()

    def encode(self):
        """Once the algorithm finishes, do the encoding"""
        self.encoding_tree = self.minpq.pop()
        self.encoding = self.encoding_tree.huffman()
        self.compress()

    def _huffman(self, input_text: Optional[str] = None):
        """Compute the huffman code"""
        self.init(input_text)

        while not self.is_finished():
            self.huffman_step()

        self.encode()


if __name__ == "__main__":
    text = input("Enter the string for compression: ")
    hm = HuffmanModel()
    hm._huffman(text)
    print(hm)
