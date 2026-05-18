import heapq
from collections import Counter
from typing import Dict, Optional, Tuple

class Node:
    def __init__(self, char, freq):
        self.char = char
        self.freq = freq
        self.left = None
        self.right = None
        
    def __lt__(self, other):
        return self.freq < other.freq

def huffman_encoding(data: str) -> Tuple[str, Optional[Dict[str, str]]]:
    """Encode data using Huffman coding. Returns (encoded_bits, code_table)."""
    if not data:
        return "", None
        
    frequency = Counter(data)
    heap = [Node(char, freq) for char, freq in frequency.items()]
    heapq.heapify(heap)
    
    if len(heap) == 1:
        node = heapq.heappop(heap)
        root = Node(None, node.freq)
        root.left = node
        heapq.heappush(heap, root)
        
    while len(heap) > 1:
        node1 = heapq.heappop(heap)
        node2 = heapq.heappop(heap)
        merged = Node(None, node1.freq + node2.freq)
        merged.left = node1
        merged.right = node2
        heapq.heappush(heap, merged)
        
    root = heap[0]
    codes = {}
    
    def generate_codes(node, current_code):
        if node is None:
            return
        if node.char is not None:
            codes[node.char] = current_code
        generate_codes(node.left, current_code + "0")
        generate_codes(node.right, current_code + "1")
        
    generate_codes(root, "")
    
    encoded_data = "".join(codes[char] for char in data)
    return encoded_data, codes

def huffman_decoding(encoded_data: str, codes: Dict[str, str]) -> str:
    """Decode a Huffman-encoded bit string back to the original text."""
    if not encoded_data or not codes:
        return ""
    reverse_codes = {v: k for k, v in codes.items()}
    current_code = ""
    decoded_data = ""
    for bit in encoded_data:
        current_code += bit
        if current_code in reverse_codes:
            decoded_data += reverse_codes[current_code]
            current_code = ""
    return decoded_data
