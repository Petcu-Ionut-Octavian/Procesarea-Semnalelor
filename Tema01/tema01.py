# -*- coding: utf-8 -*-
"""
Created on Tue Dec  1 22:17:05 2026

@author: User
"""

import numpy as np
import matplotlib.pyplot as plt
from scipy.datasets import ascent
from scipy.fft import dctn, idctn

# ============================================================
# INCARCAREA IMAGINII
# ============================================================

X = ascent().astype(float)

# ============================================================
# MATRICEA DE CUANTIZARE JPEG
# ============================================================

Q = np.array([
    [16, 11, 10, 16, 24, 40, 51, 61],
    [12, 12, 14, 19, 26, 28, 60, 55],
    [14, 13, 16, 24, 40, 57, 69, 56],
    [14, 17, 22, 29, 51, 87, 80, 62],
    [18, 22, 37, 56, 68, 109, 103, 77],
    [24, 35, 55, 64, 81, 104, 113, 92],
    [49, 64, 78, 87, 103, 121, 120, 101],
    [72, 92, 95, 98, 112, 100, 103, 99]
])

# Toți coeficienții cuantizați din imagine
all_coeffs = []

# ============================================================
# COMPRESIA JPEG PE TOATA IMAGINEA
# ============================================================

height, width = X.shape

X_jpeg = np.zeros_like(X)

total_coeff = 0
remaining_coeff = 0

for i in range(0, height, 8):
    for j in range(0, width, 8):

        block = X[i:i+8, j:j+8]

        if block.shape != (8, 8):
            continue

        # DCT
        dct_block = dctn(block, type=2)

        # Statistici
        total_coeff += np.count_nonzero(dct_block)

        # Cuantizare JPEG
        quantized = Q * np.round(dct_block / Q)
        
        all_coeffs.extend(quantized.astype(int).flatten())

        remaining_coeff += np.count_nonzero(quantized)

        # IDCT
        reconstructed = idctn(quantized, type=2)

        X_jpeg[i:i+8, j:j+8] = reconstructed

# ============================================================
# MSE
# ============================================================

mse = np.mean((X - X_jpeg) ** 2)

# ============================================================
# AFISARE REZULTATE
# ============================================================

plt.figure(figsize=(12,6))

plt.subplot(1,2,1)
plt.imshow(X, cmap="gray")
plt.title("Original")
plt.axis("off")

plt.subplot(1,2,2)
plt.imshow(X_jpeg, cmap="gray")
plt.title("JPEG")
plt.axis("off")

plt.tight_layout()
plt.show()

print("Coeficienti initiali:", total_coeff)
print("Coeficienti dupa cuantizare:", remaining_coeff)
print("MSE =", mse)

compression_ratio = total_coeff / remaining_coeff
print("Raport aproximativ de compresie =", compression_ratio)

# Salvare imagine comprimata
# plt.imsave("imagine_jpeg.jpeg", X_jpeg, cmap="gray")

# print("Imagine salvata ca imagine_jpeg.jpg")

from collections import Counter
import heapq

# ============================================================
# HUFFMAN
# ============================================================

class Node:
    def __init__(self, symbol=None, freq=0):
        self.symbol = symbol
        self.freq = freq
        self.left = None
        self.right = None

    def __lt__(self, other):
        return self.freq < other.freq


def build_huffman_tree(data):
    freq = Counter(data)

    heap = [Node(sym, fr) for sym, fr in freq.items()]
    heapq.heapify(heap)

    while len(heap) > 1:
        left = heapq.heappop(heap)
        right = heapq.heappop(heap)

        parent = Node(freq=left.freq + right.freq)
        parent.left = left
        parent.right = right

        heapq.heappush(heap, parent)

    return heap[0]


def build_codes(node, prefix="", codes=None):
    if codes is None:
        codes = {}

    if node.symbol is not None:
        codes[node.symbol] = prefix if prefix else "0"
        return codes

    build_codes(node.left, prefix + "0", codes)
    build_codes(node.right, prefix + "1", codes)

    return codes


def encode(data, codes):
    return "".join(codes[x] for x in data)






tree = build_huffman_tree(all_coeffs)
codes = build_codes(tree)

bitstream = encode(all_coeffs, codes)

original_bits = len(all_coeffs) * 16
compressed_bits = len(bitstream)

print("Marime initiala:", original_bits, "biti")
print("Marime dupa Huffman:", compressed_bits, "biti")
print("Raport compresie:", original_bits / compressed_bits)






# Salvare flux Huffman

with open("compressed_huffman.txt", "w") as f:
    f.write(bitstream)

print("Fluxul Huffman a fost salvat in compressed_huffman.txt")

























