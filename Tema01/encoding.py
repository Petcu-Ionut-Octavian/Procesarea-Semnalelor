# -*- coding: utf-8 -*-
"""
Created on Tue Dec  1 23:18:37 2026

@author: User
"""

import numpy as np
from PIL import Image
from scipy.fft import dctn

# ============================================================
# JPEG QUANTIZATION TABLE
# ============================================================

Q = np.array([
    [16,11,10,16,24,40,51,61],
    [12,12,14,19,26,58,60,55],
    [14,13,16,24,40,57,69,56],
    [14,17,22,29,51,87,80,62],
    [18,22,37,56,68,109,103,77],
    [24,35,55,64,81,104,113,92],
    [49,64,78,87,103,121,120,101],
    [72,92,95,98,112,100,103,99]
], dtype=np.int32)

# ============================================================
# ZIGZAG ORDER
# ============================================================

ZIGZAG = [
(0,0),
(0,1),(1,0),
(2,0),(1,1),(0,2),
(0,3),(1,2),(2,1),(3,0),
(4,0),(3,1),(2,2),(1,3),(0,4),
(0,5),(1,4),(2,3),(3,2),(4,1),(5,0),
(6,0),(5,1),(4,2),(3,3),(2,4),(1,5),(0,6),
(0,7),(1,6),(2,5),(3,4),(4,3),(5,2),(6,1),(7,0),
(7,1),(6,2),(5,3),(4,4),(3,5),(2,6),(1,7),
(2,7),(3,6),(4,5),(5,4),(6,3),(7,2),
(7,3),(6,4),(5,5),(4,6),(3,7),
(4,7),(5,6),(6,5),(7,4),
(7,5),(6,6),(5,7),
(6,7),(7,6),
(7,7)
]

# ============================================================
# DCT
# ============================================================

def jpeg_dct(block):
    block = block.astype(np.float64)
    block -= 128.0

    return dctn(
        block,
        type=2,
        norm="ortho"
    )

# ============================================================
# QUANTIZATION
# ============================================================

def quantize(block):
    return np.round(block / Q).astype(np.int32)

# ============================================================
# ZIGZAG
# ============================================================

def zigzag_scan(block):
    result = []

    for i, j in ZIGZAG:
        result.append(int(block[i, j]))

    return result

# ============================================================
# LOAD IMAGE
# ============================================================

from scipy.datasets import ascent

X = ascent().astype(np.float64)

height, width = X.shape

all_blocks = []

# ============================================================
# PROCESS 8x8 BLOCKS
# ============================================================

for row in range(0, height, 8):

    for col in range(0, width, 8):

        block = X[row:row+8, col:col+8]

        if block.shape != (8, 8):
            continue

        dct_block = jpeg_dct(block)

        quantized = quantize(dct_block)

        coeffs = zigzag_scan(quantized)

        all_blocks.append(coeffs)

print("Numar blocuri:", len(all_blocks))
print("Primul bloc:")
print(all_blocks[0])
import numpy as np

np.save(
    "original_blocks.npy",
    np.array(all_blocks, dtype=np.int32)
)

print("original_blocks.npy generat")

# ============================================================
# DC DIFFERENTIAL CODING (DPCM)
# ============================================================

def dc_dpcm(dc_values):

    encoded = []

    previous = 0

    for dc in dc_values:

        encoded.append(dc - previous)

        previous = dc

    return encoded


# ============================================================
# AC RUN LENGTH ENCODING (JPEG STYLE)
# ============================================================

def rle_encode(ac_coeffs):

    result = []

    zero_count = 0

    for value in ac_coeffs:

        if value == 0:

            zero_count += 1

            if zero_count == 16:
                result.append((15, 0))  # ZRL
                zero_count = 0

        else:

            result.append((zero_count, int(value)))

            zero_count = 0

    result.append(("EOB", 0))

    return result


# ============================================================
# EXTRAGERE DC / AC
# ============================================================

dc_values = []
ac_values = []

for block in all_blocks:

    dc_values.append(block[0])

    ac_values.append(block[1:])


# ============================================================
# DPCM PE DC
# ============================================================

dc_stream = dc_dpcm(dc_values)


# ============================================================
# RLE PE AC
# ============================================================

ac_stream = []

for ac in ac_values:

    encoded_ac = rle_encode(ac)

    ac_stream.append(encoded_ac)


# ============================================================
# DEBUG
# ============================================================

print("Numar blocuri:", len(all_blocks))
print()

print("Primii 20 coeficienti DC:")
print(dc_values[:20])

print()

print("Primii 20 coeficienti DPCM:")
print(dc_stream[:20])

print()

print("Primul bloc AC codificat:")
print(ac_stream[0])



from collections import Counter
import heapq

# ============================================================
# HUFFMAN NODE
# ============================================================

class HuffmanNode:

    def __init__(self, symbol=None, freq=0):

        self.symbol = symbol
        self.freq = freq

        self.left = None
        self.right = None

    def __lt__(self, other):

        return self.freq < other.freq


# ============================================================
# BUILD TREE
# ============================================================

def build_huffman_tree(data):

    freq = Counter(data)

    heap = []

    for symbol, frequency in freq.items():

        heap.append(
            HuffmanNode(symbol, frequency)
        )

    heapq.heapify(heap)

    while len(heap) > 1:

        left = heapq.heappop(heap)
        right = heapq.heappop(heap)

        parent = HuffmanNode(
            freq=left.freq + right.freq
        )

        parent.left = left
        parent.right = right

        heapq.heappush(heap, parent)

    return heap[0]


# ============================================================
# BUILD CODE TABLE
# ============================================================

def generate_codes(node, prefix="", table=None):

    if table is None:
        table = {}

    if node.symbol is not None:

        if prefix == "":
            prefix = "0"

        table[node.symbol] = prefix

        return table

    generate_codes(
        node.left,
        prefix + "0",
        table
    )

    generate_codes(
        node.right,
        prefix + "1",
        table
    )

    return table


# ============================================================
# HUFFMAN ENCODE
# ============================================================

def huffman_encode(data, codes):

    bits = []

    for symbol in data:

        bits.append(codes[symbol])

    return "".join(bits)


# ============================================================
# PREPARE DC STREAM
# ============================================================

dc_tree = build_huffman_tree(dc_stream)

dc_codes = generate_codes(dc_tree)

dc_bitstream = huffman_encode(
    dc_stream,
    dc_codes
)


# ============================================================
# PREPARE AC STREAM
# ============================================================

ac_symbols = []

for block in ac_stream:

    for symbol in block:

        ac_symbols.append(symbol)


ac_tree = build_huffman_tree(ac_symbols)

ac_codes = generate_codes(ac_tree)

ac_bitstream = huffman_encode(
    ac_symbols,
    ac_codes
)


# ============================================================
# FINAL BITSTREAM
# ============================================================

jpeg_like_bitstream = (
    dc_bitstream +
    ac_bitstream
)


# ============================================================
# STATISTICS
# ============================================================

print("DC symbols:", len(dc_stream))
print("AC symbols:", len(ac_symbols))

print()

print("Unique DC codes:", len(dc_codes))
print("Unique AC codes:", len(ac_codes))

print()

print("DC bits:", len(dc_bitstream))
print("AC bits:", len(ac_bitstream))

print()

print("Total bits:", len(jpeg_like_bitstream))


# ============================================================
# SAVE COMPRESSED STREAM
# ============================================================

with open(
    "compressed_huffman.bin",
    "wb"
) as f:

    f.write(
        jpeg_like_bitstream.encode()
    )

print()
print("compressed_huffman.bin generat")



# ============================================================
# BIT WRITER
# ============================================================

class BitWriter:

    def __init__(self):

        self.buffer = 0
        self.nbits = 0

        self.output = bytearray()

    def write_bit(self, bit):

        self.buffer <<= 1
        self.buffer |= bit

        self.nbits += 1

        if self.nbits == 8:

            self.flush_byte()

    def write_bits(self, bits):

        for b in bits:

            if b == "1":
                self.write_bit(1)
            else:
                self.write_bit(0)

    def flush_byte(self):

        value = self.buffer & 0xFF

        self.output.append(value)

        # JPEG byte stuffing
        # FF -> FF 00

        if value == 0xFF:
            self.output.append(0x00)

        self.buffer = 0
        self.nbits = 0

    def finish(self):
    
        if self.nbits > 0:
    
            self.buffer <<= (8 - self.nbits)
    
            self.buffer |= (1 << (8 - self.nbits)) - 1
    
            value = self.buffer & 0xFF
    
            self.output.append(value)
    
            if value == 0xFF:
                self.output.append(0x00)
    
            self.buffer = 0
            self.nbits = 0
    
        return bytes(self.output)



# ============================================================
# SCRIERE FLUX HUFFMAN
# ============================================================

writer = BitWriter()

writer.write_bits(dc_bitstream)

writer.write_bits(ac_bitstream)

compressed_data = writer.finish()

print("Bytes comprimate:", len(compressed_data))


# ============================================================
# SALVARE
# ============================================================

with open(
    "compressed_jpeg_stream.bin",
    "wb"
) as f:

    f.write(compressed_data)

print("compressed_jpeg_stream.bin generat")


# ============================================================
# STATISTICI
# ============================================================

raw_bits = len(all_blocks) * 64 * 16

compressed_bits = len(compressed_data) * 8

print()
print("Marime initiala:", raw_bits, "biti")
print("Marime comprimata:", compressed_bits, "biti")
print("Raport compresie:", raw_bits / compressed_bits)


# ============================================================
# JPEG MARKER WRITER
# ============================================================

class JPEGWriter:

    def __init__(self):

        self.data = bytearray()

    def marker(self, value):

        self.data.append((value >> 8) & 0xFF)
        self.data.append(value & 0xFF)

    def byte(self, value):

        self.data.append(value & 0xFF)

    def word(self, value):

        self.data.append((value >> 8) & 0xFF)
        self.data.append(value & 0xFF)

    def bytes(self, values):

        self.data.extend(values)

    def save(self, filename):

        with open(filename, "wb") as f:
            f.write(self.data)


# ============================================================
# JPEG FILE
# ============================================================

jpeg = JPEGWriter()


# ============================================================
# SOI
# ============================================================

jpeg.marker(0xFFD8)


# ============================================================
# APP0 JFIF
# ============================================================

jpeg.marker(0xFFE0)

jpeg.word(16)

jpeg.bytes(b'JFIF\x00')

jpeg.byte(1)
jpeg.byte(1)

jpeg.byte(0)

jpeg.word(1)
jpeg.word(1)

jpeg.byte(0)
jpeg.byte(0)


# ============================================================
# DQT
# ============================================================

jpeg.marker(0xFFDB)

jpeg.word(67)

jpeg.byte(0)

for i, j in ZIGZAG:

    jpeg.byte(
        int(Q[i, j])
    )


# ============================================================
# TEST
# ============================================================

print("SOI + APP0 + DQT scrise")


# ============================================================
# EOI TEMPORAR
# ============================================================

jpeg.marker(0xFFD9)

jpeg.save("header_test.jpg")

print("header_test.jpg generat")



# ============================================================
# REMOVE TEMPORARY EOI
# ============================================================

jpeg.data = jpeg.data[:-2]


# ============================================================
# SOF0
# ============================================================

jpeg.marker(0xFFC0)

sof_length = 17

jpeg.word(sof_length)

# precision
jpeg.byte(8)

# image height
jpeg.word(height)

# image width
jpeg.word(width)

# number of components
jpeg.byte(1)

# Component Y

jpeg.byte(1)      # component id
jpeg.byte(0x11)   # sampling factors
jpeg.byte(0)      # quantization table


print("SOF0 scris")


# ============================================================
# SAVE TEST FILE
# ============================================================

jpeg.marker(0xFFD9)

jpeg.save("sof0_test.jpg")

print("sof0_test.jpg generat")


# ============================================================
# STANDARD JPEG LUMINANCE DC HUFFMAN TABLE
# ============================================================

BITS_DC_LUMA = [
    0,
    0,
    1,
    5,
    1,
    1,
    1,
    1,
    1,
    1,
    0,
    0,
    0,
    0,
    0,
    0,
    0
]

VAL_DC_LUMA = [
    0,1,2,3,4,5,6,7,8,9,10,11
]


# ============================================================
# STANDARD JPEG LUMINANCE AC HUFFMAN TABLE
# ============================================================

BITS_AC_LUMA = [
    0,
    0,
    2,
    1,
    3,
    3,
    2,
    4,
    3,
    5,
    5,
    4,
    4,
    0,
    0,
    1,
    0x7d
]

VAL_AC_LUMA = [
0x01,0x02,0x03,0x00,0x04,0x11,0x05,0x12,0x21,0x31,
0x41,0x06,0x13,0x51,0x61,0x07,0x22,0x71,0x14,0x32,
0x81,0x91,0xA1,0x08,0x23,0x42,0xB1,0xC1,0x15,0x52,
0xD1,0xF0,0x24,0x33,0x62,0x72,0x82,0x09,0x0A,0x16,
0x17,0x18,0x19,0x1A,0x25,0x26,0x27,0x28,0x29,0x2A,
0x34,0x35,0x36,0x37,0x38,0x39,0x3A,0x43,0x44,0x45,
0x46,0x47,0x48,0x49,0x4A,0x53,0x54,0x55,0x56,0x57,
0x58,0x59,0x5A,0x63,0x64,0x65,0x66,0x67,0x68,0x69,
0x6A,0x73,0x74,0x75,0x76,0x77,0x78,0x79,0x7A,0x83,
0x84,0x85,0x86,0x87,0x88,0x89,0x8A,0x92,0x93,0x94,
0x95,0x96,0x97,0x98,0x99,0x9A,0xA2,0xA3,0xA4,0xA5,
0xA6,0xA7,0xA8,0xA9,0xAA,0xB2,0xB3,0xB4,0xB5,0xB6,
0xB7,0xB8,0xB9,0xBA,0xC2,0xC3,0xC4,0xC5,0xC6,0xC7,
0xC8,0xC9,0xCA,0xD2,0xD3,0xD4,0xD5,0xD6,0xD7,0xD8,
0xD9,0xDA,0xE1,0xE2,0xE3,0xE4,0xE5,0xE6,0xE7,0xE8,
0xE9,0xEA,0xF1,0xF2,0xF3,0xF4,0xF5,0xF6,0xF7,0xF8,
0xF9,0xFA
]


# ============================================================
# DHT WRITER
# ============================================================

def write_dht(jpeg, ht_info, bits, values):

    length = 2 + 1 + 16 + len(values)

    jpeg.marker(0xFFC4)

    jpeg.word(length)

    jpeg.byte(ht_info)

    for i in range(1, 17):
        jpeg.byte(bits[i])

    for v in values:
        jpeg.byte(v)


# ============================================================
# REMOVE TEMPORARY EOI
# ============================================================

jpeg.data = jpeg.data[:-2]


# ============================================================
# DC TABLE
# ============================================================

write_dht(
    jpeg,
    0x00,
    BITS_DC_LUMA,
    VAL_DC_LUMA
)


# ============================================================
# AC TABLE
# ============================================================

write_dht(
    jpeg,
    0x10,
    BITS_AC_LUMA,
    VAL_AC_LUMA
)


print("DHT scris")
print("Dimensiune fisier partial:", len(jpeg.data))


# ============================================================
# TEST SAVE
# ============================================================

jpeg.marker(0xFFD9)

jpeg.save("dht_test.jpg")

print("dht_test.jpg generat")

# ============================================================
# REMOVE TEMPORARY EOI
# ============================================================

jpeg.data = jpeg.data[:-2]


# ============================================================
# SOS
# ============================================================

jpeg.marker(0xFFDA)

jpeg.word(8)

# number of components
jpeg.byte(1)

# component id
jpeg.byte(1)

# DC table 0
# AC table 0
jpeg.byte(0x00)

# spectral selection start
jpeg.byte(0)

# spectral selection end
jpeg.byte(63)

# successive approximation
jpeg.byte(0)


print("SOS scris")


# ============================================================
# JPEG CATEGORY
# ============================================================

def jpeg_category(value):

    if value == 0:
        return 0

    return int(np.floor(np.log2(abs(value)))) + 1


# ============================================================
# JPEG AMPLITUDE
# ============================================================

def jpeg_amplitude(value):

    if value == 0:
        return ""

    category = jpeg_category(value)

    if value > 0:

        return format(value, f"0{category}b")

    max_val = (1 << category) - 1

    return format(max_val + value, f"0{category}b")


# ============================================================
# BUILD CANONICAL HUFFMAN CODES
# ============================================================

def build_canonical(bits, values):

    codes = {}

    code = 0
    k = 0

    for length in range(1, 17):

        for _ in range(bits[length]):

            symbol = values[k]

            codes[symbol] = (
                format(code, f"0{length}b"),
                length
            )

            code += 1
            k += 1

        code <<= 1

    return codes


print("sum bits dc =", sum(BITS_DC_LUMA[1:]))
print("num values dc =", len(VAL_DC_LUMA))

print("sum bits ac =", sum(BITS_AC_LUMA[1:]))
print("num values ac =", len(VAL_AC_LUMA))


dc_huffman = build_canonical(
    BITS_DC_LUMA,
    VAL_DC_LUMA
)

ac_huffman = build_canonical(
    BITS_AC_LUMA,
    VAL_AC_LUMA
)

print("Tabele Huffman generate")




# ============================================================
# CATEGORY
# ============================================================

def category(value):

    if value == 0:
        return 0

    return int(np.floor(np.log2(abs(value)))) + 1


# ============================================================
# AMPLITUDE BITS
# ============================================================

def amplitude_bits(value):

    if value == 0:
        return ""

    size = category(value)

    if value > 0:
        return format(value, f"0{size}b")

    maxval = (1 << size) - 1

    return format(maxval + value, f"0{size}b")


# ============================================================
# CANONICAL CODES
# ============================================================

dc_code_table = {
    symbol: code
    for symbol, (code, _) in dc_huffman.items()
}

ac_code_table = {
    symbol: code
    for symbol, (code, _) in ac_huffman.items()
}

print("DC table:")
print(dc_code_table)

print()
print("AC EOB:", ac_code_table[0x00])
print("AC ZRL:", ac_code_table[0xF0])


# ============================================================
# BUILD JPEG SCAN DATA
# ============================================================

writer = BitWriter()

previous_dc = 0

for block in all_blocks:

    # -------------------------
    # DC
    # -------------------------

    dc = int(block[0])

    diff = dc - previous_dc

    previous_dc = dc

    dc_size = jpeg_category(diff)

    if dc_size not in dc_code_table:
        dc_size = 0

    writer.write_bits(
        dc_code_table[dc_size]
    )

    writer.write_bits(
        jpeg_amplitude(diff)
    )

    # -------------------------
    # AC
    # -------------------------

    run = 0

    for coeff in block[1:]:

        coeff = int(coeff)

        if coeff == 0:

            run += 1

            while run >= 16:

                writer.write_bits(
                    ac_code_table[0xF0]
                )

                run -= 16

            continue

        size = jpeg_category(coeff)

        symbol = (run << 4) | size

        if symbol not in ac_code_table:

            print("Lipseste simbol:", hex(symbol))
            raise Exception("Invalid AC symbol")

        writer.write_bits(
            ac_code_table[symbol]
        )

        writer.write_bits(
            jpeg_amplitude(coeff)
        )

        run = 0

    # EOB

    writer.write_bits(
        ac_code_table[0x00]
    )


scan_data = writer.finish()

print("Scan data bytes:", len(scan_data))

# ============================================================
# SCAN DATA
# ============================================================

scan_data = writer.finish()

print("Scan data bytes:", len(scan_data))


# ============================================================
# APPEND TO JPEG
# ============================================================

jpeg.bytes(scan_data)

print("Scan data adaugata")

# ============================================================
# EOI
# ============================================================

jpeg.marker(0xFFD9)

print("EOI scris")


# ============================================================
# SAVE FINAL JPEG
# ============================================================

jpeg.save("output.jpg")

print()
print("output.jpg generat")
print("Dimensiune fisier:", len(jpeg.data), "bytes")


# ============================================================
# VERIFY
# ============================================================

try:

    from PIL import Image

    test = Image.open("output.jpg")

    print()
    print("JPEG acceptat de PIL")
    print("Size:", test.size)

except Exception as e:

    print()
    print("PIL nu poate decoda fisierul:")
    print(e)
    
    
    
    
    
from PIL import Image

img = Image.open("output.jpg")
img.load()

print(img.mode)
print(img.size)