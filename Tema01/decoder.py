# -*- coding: utf-8 -*-
"""
Created on Wed Dec  2 00:00:35 2026

@author: User
"""

# ============================================================
# JPEG PARSER - ETAPA 1
# ============================================================

with open("output.jpg", "rb") as f:
    data = f.read()

print("Dimensiune fisier:", len(data))
print()

i = 0

while i < len(data) - 1:

    if data[i] == 0xFF:

        marker = (data[i] << 8) | data[i + 1]

        print(hex(marker))

    i += 1
    
    
    
# ============================================================
# JPEG PARSER - ETAPA 2
# ============================================================

with open("output.jpg", "rb") as f:
    data = f.read()

i = 0

while i < len(data) - 1:

    if data[i] == 0xFF:

        marker = (data[i] << 8) | data[i + 1]

        if marker in [
            0xFFD8,  # SOI
            0xFFE0,  # APP0
            0xFFDB,  # DQT
            0xFFC0,  # SOF0
            0xFFC4,  # DHT
            0xFFDA,  # SOS
            0xFFD9   # EOI
        ]:

            print(
                f"{hex(marker)} la offset {i}"
            )

    i += 1
    
    
# ============================================================
# JPEG PARSER - ETAPA 3
# ============================================================

with open("output.jpg", "rb") as f:
    data = f.read()

pos = data.find(b'\xFF\xDB')

print("DQT la:", pos)

length = (data[pos+2] << 8) | data[pos+3]

print("Lungime DQT:", length)

table_info = data[pos+4]

print("Table info:", table_info)

qtable = []

for i in range(64):

    qtable.append(
        data[pos + 5 + i]
    )

print()
print("Primii 20 coeficienti din DQT:")
print(qtable[:20])

import numpy as np

Q_rec = np.zeros((8,8), dtype=np.uint8)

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

for k, (r,c) in enumerate(ZIGZAG):

    Q_rec[r,c] = qtable[k]

print()
print("Matricea Q reconstruita:")
print(Q_rec)



# ============================================================
# JPEG PARSER - ETAPA 4
# ============================================================

with open("output.jpg", "rb") as f:
    data = f.read()

pos = data.find(b'\xFF\xC0')

print("SOF0 la:", pos)

length = (data[pos+2] << 8) | data[pos+3]

print("Lungime SOF0:", length)

precision = data[pos+4]

height = (data[pos+5] << 8) | data[pos+6]
width  = (data[pos+7] << 8) | data[pos+8]

components = data[pos+9]

print()
print("Precision:", precision)
print("Width:", width)
print("Height:", height)
print("Components:", components)

offset = pos + 10

for i in range(components):

    cid = data[offset]
    sampling = data[offset + 1]
    qtable = data[offset + 2]

    print()
    print("Component", i)
    print("ID:", cid)
    print("Sampling:", hex(sampling))
    print("QTable:", qtable)

    offset += 3
    
    
    
    
    
    
    
    
# ============================================================
# JPEG PARSER - ETAPA 5
# ============================================================

with open("output.jpg", "rb") as f:
    data = f.read()

sos_pos = data.find(b'\xFF\xDA')

print("SOS la:", sos_pos)

sos_length = (data[sos_pos+2] << 8) | data[sos_pos+3]

print("Lungime SOS:", sos_length)

scan_start = sos_pos + 2 + sos_length

print("Scan data incepe la:", scan_start)

eoi_pos = data.rfind(b'\xFF\xD9')

print("EOI la:", eoi_pos)



#######

raw_scan = data[scan_start:eoi_pos]

scan_data = bytearray()

i = 0

while i < len(raw_scan):

    if (
        i + 1 < len(raw_scan)
        and raw_scan[i] == 0xFF
        and raw_scan[i + 1] == 0x00
    ):
        scan_data.append(0xFF)
        i += 2
        continue

    scan_data.append(raw_scan[i])

    i += 1

scan_data = bytes(scan_data)

print("Bytes dupa unstuffing:", len(scan_data))


print("Lungime scan data:", len(scan_data))

print()
print("Primii 64 bytes:")
print(list(scan_data[:64]))



# ============================================================
# JPEG PARSER - ETAPA 6
# ============================================================

class BitReader:

    def __init__(self, data):

        self.data = data

        self.byte_pos = 0
        self.bit_pos = 0

    def read_bit(self):

        if self.byte_pos >= len(self.data):
            raise EOFError("End of stream")

        value = self.data[self.byte_pos]

        bit = (value >> (7 - self.bit_pos)) & 1

        self.bit_pos += 1

        if self.bit_pos == 8:

            self.bit_pos = 0
            self.byte_pos += 1

        return bit

    def read_bits(self, n):

        result = 0

        for _ in range(n):

            result <<= 1
            result |= self.read_bit()

        return result


# ============================================================
# TEST
# ============================================================

reader = BitReader(scan_data)

print("Primii 64 biti:")

for i in range(64):

    print(reader.read_bit(), end="")

print()


# ============================================================
# JPEG PARSER - ETAPA 7
# ============================================================

def build_decode_table(bits, values):

    table = {}

    code = 0
    k = 0

    for length in range(1, 17):

        for _ in range(bits[length]):

            symbol = values[k]

            binary = format(
                code,
                f"0{length}b"
            )

            table[binary] = symbol

            code += 1
            k += 1

        code <<= 1

    return table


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

dc_decode_table = build_decode_table(
    BITS_DC_LUMA,
    VAL_DC_LUMA
)

ac_decode_table = build_decode_table(
    BITS_AC_LUMA,
    VAL_AC_LUMA
)

print("DC entries:", len(dc_decode_table))
print("AC entries:", len(ac_decode_table))

def read_huffman_symbol(reader, table):

    code = ""

    while True:

        bit = reader.read_bit()

        code += str(bit)

        if code in table:

            return table[code]
        
        
        
reader = BitReader(scan_data)

print(
    read_huffman_symbol(
        reader,
        dc_decode_table
    )
)






# ============================================================
# JPEG PARSER - ETAPA 8
# ============================================================

def read_amplitude(reader, size):

    if size == 0:
        return 0

    value = reader.read_bits(size)

    threshold = 1 << (size - 1)

    if value < threshold:
        value = value - ((1 << size) - 1)

    return value


reader = BitReader(scan_data)

# ============================================================
# DC
# ============================================================

dc_size = read_huffman_symbol(
    reader,
    dc_decode_table
)

dc_diff = read_amplitude(
    reader,
    dc_size
)



dc_value = dc_diff

print("DC size =", dc_size)
print("DC diff =", dc_diff)
print("DC value =", dc_value)

# ============================================================
# AC
# ============================================================

coeffs = [dc_value]

while len(coeffs) < 64:

    symbol = read_huffman_symbol(
        reader,
        ac_decode_table
    )

    if symbol == 0xF0:
    
        for _ in range(16):
    
            if len(coeffs) >= 64:
                break
    
            coeffs.append(0)
    
        continue
    
    run = symbol >> 4
    size = symbol & 0x0F
    
    for _ in range(run):
    
        if len(coeffs) >= 64:
            break
    
        coeffs.append(0)
    
    value = read_amplitude(
        reader,
        size
    )
    
    if len(coeffs) < 64:
        coeffs.append(value)

print()
print("Numar coeficienti:", len(coeffs))
print()
print("Primii 20 coeficienti:")
print(coeffs[:20])



from scipy.fft import idctn
import matplotlib.pyplot as plt

# ============================================================
# INVERSE ZIGZAG
# ============================================================

def inverse_zigzag(coeffs):

    block = np.zeros((8, 8))

    for k, (i, j) in enumerate(ZIGZAG):

        block[i, j] = coeffs[k]

    return block


# ============================================================
# COEFICIENTI -> BLOC DCT
# ============================================================

block_dct = inverse_zigzag(coeffs)

print("Bloc DCT:")
print(block_dct)


# ============================================================
# DEQUANTIZARE
# ============================================================

block_dct = block_dct * Q_rec

print()
print("Bloc dupa dequantizare:")
print(block_dct)


# ============================================================
# IDCT
# ============================================================

block_img = idctn(
    block_dct,
    type=2,
    norm="ortho"
)

block_img += 128

block_img = np.clip(
    block_img,
    0,
    255
)

print()
print("Bloc reconstruit:")
print(block_img.astype(np.uint8))


# ============================================================
# AFISARE
# ============================================================

plt.imshow(
    block_img,
    cmap="gray"
)

plt.title("Primul bloc reconstruit")
plt.colorbar()
plt.show()


# ============================================================
# DECODE ONE BLOCK
# ============================================================

def decode_block(reader, previous_dc):

    dc_size = read_huffman_symbol(
        reader,
        dc_decode_table
    )

    dc_diff = read_amplitude(
        reader,
        dc_size
    )
    
    global block_counter

    if block_counter in [110,111,112,113]:
    
        print()
        print("BLOCK", block_counter)
        print("previous_dc =", previous_dc)
        print("dc_size =", dc_size)
        print("dc_diff =", dc_diff)

    dc = previous_dc + dc_diff
    
    if block_counter in [110,111,112,113]:

        print("dc =", dc)

    coeffs = [dc]

    while len(coeffs) < 64:

        symbol = read_huffman_symbol(
            reader,
            ac_decode_table
        )

        if symbol == 0x00:

            while len(coeffs) < 64:
                coeffs.append(0)

            break

        if symbol == 0xF0:
        
            for _ in range(16):
        
                if len(coeffs) >= 64:
                    break
        
                coeffs.append(0)
        
            continue
        
        run = symbol >> 4
        size = symbol & 0x0F
        
        for _ in range(run):
        
            if len(coeffs) >= 64:
                break
        
            coeffs.append(0)
        
        value = read_amplitude(
            reader,
            size
        )
        
        if len(coeffs) < 64:
            coeffs.append(value)

    coeffs = coeffs[:64]
    if len(coeffs) != 64:
    
        print("EROARE")
        print("Len =", len(coeffs))
    return coeffs, dc


# ============================================================
# DECODE ALL BLOCKS
# ============================================================

reader = BitReader(scan_data)

decoded_blocks = []

previous_dc = 0

num_blocks = (width // 8) * (height // 8)
block_counter = 0
for i in range(num_blocks):

    if i % 500 == 0:
        print("Bloc", i)

    block, previous_dc = decode_block(
        reader,
        previous_dc
    )
    block_counter += 1

    decoded_blocks.append(block)
    
    if i in [0,1,2,10,100,500,1000,2000,3000]:

        print()
        print("Bloc", i)
    
        nz = []
    
        for idx, v in enumerate(block):
            if v != 0:
                nz.append((idx, v))
    
        print(nz[:20])

print()
print("Blocuri decodate:", len(decoded_blocks))


from scipy.fft import idctn
from PIL import Image

# ============================================================
# IMAGE BUFFER
# ============================================================

reconstructed = np.zeros(
    (height, width),
    dtype=np.float64
)

block_index = 0

# ============================================================
# REBUILD IMAGE
# ============================================================

for row in range(0, height, 8):

    for col in range(0, width, 8):

        coeffs = decoded_blocks[block_index]

        block = inverse_zigzag(coeffs)

        block = block * Q_rec

        block = idctn(
            block,
            type=2,
            norm="ortho"
        )

        block += 128

        reconstructed[
            row:row+8,
            col:col+8
        ] = block

        block_index += 1

print("Blocuri reconstruite:", block_index)

# ============================================================
# FINAL IMAGE
# ============================================================

reconstructed = np.clip(
    reconstructed,
    0,
    255
)

reconstructed = reconstructed.astype(
    np.uint8
)

# ============================================================
# SAVE
# ============================================================

from PIL import Image

img = Image.fromarray(
    reconstructed.astype(np.uint8)
)

img.save("decoded.png")

print("decoded.png generat")



# ============================================================
# COMPARATIE ENCODER VS DECODER
# ============================================================

import numpy as np

original = np.load("original_blocks.npy")

print()
print("Verific blocurile...")

first_error = None

for i in range(len(decoded_blocks)):

    orig = original[i].tolist()
    dec = decoded_blocks[i]

    if orig != dec:

        first_error = i

        print()
        print("====================================")
        print("PRIMUL BLOC GRESIT =", i)
        print("====================================")

        print()
        print("ORIGINAL:")
        print(orig)

        print()
        print("DECODED:")
        print(dec)

        print()

        for k in range(64):

            if orig[k] != dec[k]:

                print(
                    f"Prima diferenta la coeficientul {k}"
                )

                print(
                    "Original =",
                    orig[k]
                )

                print(
                    "Decoded =",
                    dec[k]
                )

                break

        break

if first_error is None:

    print()
    print("TOATE CELE", len(decoded_blocks),
          "BLOCURI SUNT IDENTICE")