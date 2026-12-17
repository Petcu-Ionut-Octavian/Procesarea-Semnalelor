# -*- coding: utf-8 -*-
"""
Created on Fri Dec 11 16:16:01 2026

@author: User
"""

import numpy as np
import matplotlib.pyplot as plt

N = 128

Y = np.zeros((N, N), dtype=complex)

Y[0, 5] = 1
Y[0, N-5] = 1

x = np.real(np.fft.ifft2(Y))

Y2 = np.zeros((N, N), dtype=complex)

Y2[0, 5] = 10
# Y2[0, N-5] = 1   # lipseste

x2 = np.real(np.fft.ifft2(Y2))



norma = np.linalg.norm(x-x2)

print()
print(f"Norma lui x: {np.linalg.norm(x)}")
print(f"Norma lui x2: {np.linalg.norm(x2)}")
print(f"Norma diferentei dintre x si x2: {norma}")


# print(x)

# print(x2)


x[0,0]=10e-4
x2[0,0]=10e-4


fig, ax = plt.subplots(1, 2, figsize=(10, 5))

im1 = ax[0].imshow(x, cmap="gray")
ax[0].set_title("x")
plt.colorbar(im1, ax=ax[0])

im2 = ax[1].imshow(x2, cmap="gray")
ax[1].set_title("x2")
plt.colorbar(im2, ax=ax[1])

plt.tight_layout()
plt.show()





# Recalculare spectre din x si x2
Y = np.fft.fft2(x)
Y2 = np.fft.fft2(x2)

fig, ax = plt.subplots(1, 2, figsize=(12, 5))

im1 = ax[0].imshow(np.abs(Y), cmap="viridis")
ax[0].set_title(r"$|Y|$")
plt.colorbar(im1, ax=ax[0])

im2 = ax[1].imshow(np.abs(Y2), cmap="viridis")
ax[1].set_title(r"$|Y_2|$")
plt.colorbar(im2, ax=ax[1])

plt.tight_layout()
plt.show()