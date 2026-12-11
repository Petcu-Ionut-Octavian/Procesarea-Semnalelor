# -*- coding: utf-8 -*-

from scipy import datasets, ndimage
import numpy as np
import matplotlib.pyplot as plt

# =====================================================
# DATE INITIALE
# =====================================================

X = datasets.face(gray=True)

# FFT imagine originală
Y = np.fft.fft2(X)
freq_db = 20 * np.log10(np.abs(Y) + 1)

# FFT centrată
Ycentrat = np.fft.fftshift(Y)
freq_db_centrat = 20 * np.log10(np.abs(Ycentrat) + 1)

# =====================================================
# ROTIRE
# =====================================================

rotate_angle = 45

X45 = ndimage.rotate(X, rotate_angle)

Y45 = np.fft.fft2(X45)
freq_db_45 = 20 * np.log10(np.abs(Y45) + 1)

Y45centrat = np.fft.fftshift(Y45)
freq_db_45_centrat = 20 * np.log10(np.abs(Y45centrat) + 1)

# =====================================================
# FRECVENȚE PE AXA X
# =====================================================

freq_x = np.fft.fftfreq(X.shape[1])

# =====================================================
# FILTRARE ÎN FRECVENȚĂ
# =====================================================

freq_cutoff = 120

Y_cutoff = Y.copy()
Y_cutoff[freq_db > freq_cutoff] = 0

X_cutoff = np.real(np.fft.ifft2(Y_cutoff))

# FFT imagine filtrată
Y_filtered = np.fft.fft2(X_cutoff)
freq_db_filtered = 20 * np.log10(np.abs(Y_filtered) + 1)

Y_filtered_centrat = np.fft.fftshift(Y_filtered)
freq_db_filtered_centrat = 20 * np.log10(np.abs(Y_filtered_centrat) + 1)

# =====================================================
# FILTRARE INVERSĂ
# =====================================================

freq_cutoff = 120

Y_cutoff2 = Y.copy()
Y_cutoff2[freq_db <= freq_cutoff] = 0

X_cutoff2 = np.real(np.fft.ifft2(Y_cutoff2))

Y_filtered2 = np.fft.fft2(X_cutoff2)
freq_db_filtered2 = 20 * np.log10(np.abs(Y_filtered2) + 1)

Y_filtered2_centrat = np.fft.fftshift(Y_filtered2)
freq_db_filtered2_centrat = 20 * np.log10(np.abs(Y_filtered2_centrat) + 1)


# =====================================================
# ZGOMOT
# =====================================================

pixel_noise = 200

noise = np.random.randint(
    -pixel_noise,
    pixel_noise + 1,
    size=X.shape
)

X_noisy = X.astype(np.int32) + noise
X_noisy = np.clip(X_noisy, 0, 255)

# FFT imagine cu zgomot
Y_noisy = np.fft.fft2(X_noisy)
freq_db_noisy = 20 * np.log10(np.abs(Y_noisy) + 1)

Y_noisy_centrat = np.fft.fftshift(Y_noisy)
freq_db_noisy_centrat = 20 * np.log10(np.abs(Y_noisy_centrat) + 1)

# =====================================================
# MENIU
# =====================================================

while True:

    print("\n==============================")
    print("1  - Imagine originala")
    print("2  - FFT")
    print("3  - FFT centrata (fftshift)")
    print("4  - Imagine rotita 45 grade")
    print("5  - FFT dupa rotire")
    print("6  - FFT centrata dupa rotire")
    print("7  - Continut in frecventa")
    print("8  - Imagine filtrata")
    print("9  - Imagine cu zgomot")
    print("10 - Originala vs zgomot")
    print("11 - Original vs FFT vs FFT shift")
    print("12 - FFT imagine cu zgomot")
    print("13 - FFT shift imagine cu zgomot")
    print("14 - FFT imagine filtrata")
    print("15 - FFT shift imagine filtrata")
    print("16 - Comparatie toate spectrele")
    print("17 - Inverse filtering + FFT + FFT shift")
    print("0  - Exit")
    print("==============================")

    opt = input("Optiune: ")

    if opt == "0":
        print("Next...")
        break

    elif opt == "1":

        plt.figure()
        plt.imshow(X, cmap="gray")
        plt.title("Original")
        plt.axis("off")
        plt.show()

    elif opt == "2":

        plt.figure()
        plt.imshow(freq_db)
        plt.title("FFT")
        plt.colorbar()
        plt.show()

    elif opt == "3":

        plt.figure()
        plt.imshow(freq_db_centrat)
        plt.title("FFT shift")
        plt.colorbar()
        plt.show()

    elif opt == "4":

        plt.figure()
        plt.imshow(X45, cmap="gray")
        plt.title("Rotated 45 degrees")
        plt.axis("off")
        plt.show()

    elif opt == "5":

        plt.figure()
        plt.imshow(freq_db_45)
        plt.title("FFT after rotation")
        plt.colorbar()
        plt.show()

    elif opt == "6":

        plt.figure()
        plt.imshow(freq_db_45_centrat)
        plt.title("FFT shift after rotation")
        plt.colorbar()
        plt.show()

    elif opt == "7":

        plt.figure(figsize=(10, 4))
        plt.plot(freq_x, freq_db[0, :])
        plt.title("Frequency content (first row)")
        plt.xlabel("Frequency")
        plt.ylabel("Amplitude (dB)")
        plt.grid(True)
        plt.show()

    elif opt == "8":

        plt.figure()
        plt.imshow(X_cutoff, cmap="gray")
        plt.title("Filtered image")
        plt.axis("off")
        plt.show()

    elif opt == "9":

        plt.figure()
        plt.imshow(X_noisy, cmap="gray")
        plt.title("Noisy image")
        plt.axis("off")
        plt.show()

    elif opt == "10":

        fig, ax = plt.subplots(1, 2, figsize=(12, 5))

        ax[0].imshow(X, cmap="gray")
        ax[0].set_title("Original")
        ax[0].axis("off")

        ax[1].imshow(X_noisy, cmap="gray")
        ax[1].set_title("Noisy")
        ax[1].axis("off")

        plt.show()

    elif opt == "11":

        fig, ax = plt.subplots(1, 3, figsize=(18, 5))

        ax[0].imshow(X, cmap="gray")
        ax[0].set_title("Original")
        ax[0].axis("off")

        ax[1].imshow(freq_db)
        ax[1].set_title("FFT")

        ax[2].imshow(freq_db_centrat)
        ax[2].set_title("FFT shift")

        plt.show()

    elif opt == "12":

        plt.figure()
        plt.imshow(freq_db_noisy)
        plt.title("FFT noisy image")
        plt.colorbar()
        plt.show()

    elif opt == "13":

        plt.figure()
        plt.imshow(freq_db_noisy_centrat)
        plt.title("FFT shift noisy image")
        plt.colorbar()
        plt.show()

    elif opt == "14":

        plt.figure()
        plt.imshow(freq_db_filtered)
        plt.title("FFT filtered image")
        plt.colorbar()
        plt.show()

    elif opt == "15":

        plt.figure()
        plt.imshow(freq_db_filtered_centrat)
        plt.title("FFT shift filtered image")
        plt.colorbar()
        plt.show()

    elif opt == "16":

        fig, ax = plt.subplots(2, 3, figsize=(18, 10))

        ax[0, 0].imshow(freq_db)
        ax[0, 0].set_title("Original FFT")

        ax[0, 1].imshow(freq_db_centrat)
        ax[0, 1].set_title("Original FFT shift")

        ax[0, 2].imshow(freq_db_45_centrat)
        ax[0, 2].set_title("Rotated FFT shift")

        ax[1, 0].imshow(freq_db_noisy_centrat)
        ax[1, 0].set_title("Noisy FFT shift")

        ax[1, 1].imshow(freq_db_filtered_centrat)
        ax[1, 1].set_title("Filtered FFT shift")

        ax[1, 2].imshow(X, cmap="gray")
        ax[1, 2].set_title("Original")

        for a in ax.ravel():
            a.axis("off")

        plt.tight_layout()
        plt.show()
    
    elif opt == "17":

        fig, ax = plt.subplots(1, 3, figsize=(18, 5))
    
        ax[0].imshow(X_cutoff2, cmap="gray")
        ax[0].set_title("Inverse filtering")
        ax[0].axis("off")
    
        im1 = ax[1].imshow(freq_db_filtered2)
        ax[1].set_title("Inverse FFT")
        plt.colorbar(im1, ax=ax[1])
    
        im2 = ax[2].imshow(freq_db_filtered2_centrat)
        ax[2].set_title("Inverse FFT shift")
        plt.colorbar(im2, ax=ax[2])
    
        plt.tight_layout()
        plt.show()

    else:

        print("Optiune invalida!")



# =========================
# EXERCITIUL 1
# =========================

N = 128

# meshgrid transformă doi vectori 1D în două matrici 2D
# astfel încât fiecare poziție (i,j) să conțină coordonatele
# punctului respectiv din imagine.
# x = np.array([1, 4, 7])
# y = np.array([2, 5, 8])

# X, Y = np.meshgrid(x, y)

# X =
# [[1 4 7]
#  [1 4 7]
#  [1 4 7]]

# Y =
# [[2 2 2]
#  [5 5 5]
#  [8 8 8]]
#
n1, n2 = np.meshgrid(np.arange(N), np.arange(N))




# x[n1,n2] = sin(2πn1 + 3πn2)
x1 = np.sin(2*np.pi*n1 + 3*np.pi*n2)

Y1 = np.fft.fft2(x1)



# x[n1,n2] = sin(4πn1) + cos(6πn2)
x2 = np.sin(4*np.pi*n1/N) + np.cos(6*np.pi*n2/N)

Y2 = np.fft.fft2(x2)






Y3 = np.zeros((N, N), dtype=complex)

Y3[0, 5] = 1
Y3[0, N-5] = 1  # poate fi comentat

x3 = np.real(np.fft.ifft2(Y3))





Y4 = np.zeros((N, N), dtype=complex)

Y4[5, 0] = 1
Y4[N-5, 0] = 1

x4 = np.real(np.fft.ifft2(Y4))





Y5 = np.zeros((N, N), dtype=complex)

Y5[5, 5] = 1
Y5[N-5, N-5] = 1

x5 = np.real(np.fft.ifft2(Y5))








# =========================
# EXERCITIUL 2
# =========================
def snr_db(original, processed):
    signal_power = np.sum(original.astype(float)**2)
    noise_power = np.sum((original - processed)**2)

    return 10*np.log10(signal_power/noise_power)


Y = np.fft.fft2(X)

threshold = np.percentile(np.abs(Y), 95)

Y_comp = Y.copy()
Y_comp[np.abs(Y_comp) < threshold] = 0

X_comp = np.real(np.fft.ifft2(Y_comp))

snr_comp1 = snr_db(X, X_comp)

# plt.imshow(X_comp, cmap='gray')
# plt.title('Compressed image')
# plt.show()



# =====================================================
# COMPRESIE CU TARGET SNR
# =====================================================

Y = np.fft.fft2(X)
Y_shift = np.fft.fftshift(Y)

target_snr = 20

rows, cols = X.shape

crow = rows // 2
ccol = cols // 2

max_radius = min(rows, cols) // 2

found = False

for radius in range(5, max_radius + 1, 5):

    mask = np.zeros((rows, cols))

    for i in range(rows):
        for j in range(cols):

            dist = np.sqrt((i - crow)**2 + (j - ccol)**2)

            if dist <= radius:
                mask[i, j] = 1

    Y_comp_lp = Y_shift * mask

    X_comp_lp = np.real(
        np.fft.ifft2(
            np.fft.ifftshift(Y_comp_lp)
        )
    )

    snr_comp2 = snr_db(X, X_comp_lp)

    if snr_comp2 >= target_snr:
        found = True
        break



# =========================
# EXERCITIUL 3
# =========================

snr_before = snr_db(X, X_noisy)

Y_noisy = np.fft.fft2(X_noisy)

threshold = np.percentile(np.abs(Y_noisy), 90)

Y_denoised = Y_noisy.copy()
Y_denoised[np.abs(Y_denoised) < threshold] = 0

X_denoised = np.real(np.fft.ifft2(Y_denoised))

snr_after = snr_db(X, X_denoised)

# print("Eliminare valori mici, pastrez top 10%")
# print("SNR înainte:", snr_before)
# print("SNR după:", snr_after)

# plt.imshow(X_denoised, cmap='gray')
# plt.title('Denoised image')
# plt.show()




# =====================================================
# DENOISING CU LOW-PASS FILTER
# =====================================================

Y_noisy = np.fft.fft2(X_noisy)
Y_shift = np.fft.fftshift(Y_noisy)

rows, cols = X_noisy.shape

crow = rows // 2
ccol = cols // 2

radius = 50

mask = np.zeros((rows, cols))

for i in range(rows):
    for j in range(cols):

        dist = np.sqrt((i - crow)**2 + (j - ccol)**2)

        if dist <= radius:
            mask[i, j] = 1

Y_denoised2 = Y_shift * mask

X_denoised2 = np.real(
    np.fft.ifft2(
        np.fft.ifftshift(Y_denoised2)
    )
)

snr_after2 = snr_db(X, X_denoised2)

# print("Cu low pass")
# print("SNR înainte :", snr_before)
# print("SNR după low-pass :", snr_after2)

# plt.imshow(X_denoised2, cmap='gray')
# plt.title('Denoised image')
# plt.show()






while True:

    print("\n==============================")
    print("EXERCITII")
    print("==============================")
    print("ex1.1  - x1 + FFT x1")
    print("ex1.2  - x2 + FFT x2")
    print("ex1.3  - x3 + FFT x3")
    print("ex1.4  - x4 + FFT x4")
    print("ex1.5  - x5 + FFT x5")
    print("ex1.6  - Toate")
    print("ex2    - Compresie imagine")
    print("ex3    - Eliminare zgomot")
    print("0       - Exit")

    opt = input("Optiune: ")

    if opt == "0":
        break

    elif opt == "ex1.1":

        fig, ax = plt.subplots(1, 2, figsize=(10, 5))

        ax[0].imshow(x1, cmap="gray")
        ax[0].set_title("x1")

        ax[1].imshow(np.log(np.abs(Y1)+1))
        ax[1].set_title("FFT x1")

        plt.tight_layout()
        plt.show()

    elif opt == "ex1.2":

        fig, ax = plt.subplots(1, 2, figsize=(10, 5))

        ax[0].imshow(x2, cmap="gray")
        ax[0].set_title("x2")

        ax[1].imshow(np.log(np.abs(Y2)+1))
        ax[1].set_title("FFT x2")

        plt.tight_layout()
        plt.show()

    elif opt == "ex1.3":

        fig, ax = plt.subplots(1, 2, figsize=(10, 5))

        ax[0].imshow(x3, cmap="gray")
        ax[0].set_title("x3")

        ax[1].imshow(np.log(np.abs(Y3)+1))
        ax[1].set_title("FFT x3")

        plt.tight_layout()
        plt.show()

    elif opt == "ex1.4":

        fig, ax = plt.subplots(1, 2, figsize=(10, 5))

        ax[0].imshow(x4, cmap="gray")
        ax[0].set_title("x4")

        ax[1].imshow(np.log(np.abs(Y4)+1))
        ax[1].set_title("FFT x4")

        plt.tight_layout()
        plt.show()

    elif opt == "ex1.5":

        fig, ax = plt.subplots(1, 2, figsize=(10, 5))

        ax[0].imshow(x5, cmap="gray")
        ax[0].set_title("x5")

        ax[1].imshow(np.log(np.abs(Y5)+1))
        ax[1].set_title("FFT x5")

        plt.tight_layout()
        plt.show()

    elif opt == "ex1.6":
    
        fig, ax = plt.subplots(2, 5, figsize=(20, 8))
    
        ax[0,0].imshow(x1, cmap="gray")
        ax[0,0].set_title("x1")
    
        ax[1,0].imshow(np.log(np.abs(Y1)+1))
        ax[1,0].set_title("FFT x1")
    
        ax[0,1].imshow(x2, cmap="gray")
        ax[0,1].set_title("x2")
    
        ax[1,1].imshow(np.log(np.abs(Y2)+1))
        ax[1,1].set_title("FFT x2")
    
        ax[0,2].imshow(x3, cmap="gray")
        ax[0,2].set_title("x3")
    
        ax[1,2].imshow(np.log(np.abs(Y3)+1))
        ax[1,2].set_title("FFT x3")
    
        ax[0,3].imshow(x4, cmap="gray")
        ax[0,3].set_title("x4")
    
        ax[1,3].imshow(np.log(np.abs(Y4)+1))
        ax[1,3].set_title("FFT x4")
    
        ax[0,4].imshow(x5, cmap="gray")
        ax[0,4].set_title("x5")
    
        ax[1,4].imshow(np.log(np.abs(Y5)+1))
        ax[1,4].set_title("FFT x5")
    
        for a in ax.ravel():
            a.axis("off")
    
        plt.tight_layout()
        plt.show()

            
    elif opt == "ex2":
        
        if not found:
            print("Nu s-a atins SNR-ul dorit.")
            continue
    
        print("Compresie prin percentile")
        print("SNR =", round(snr_comp1, 2), "dB")
    
        if found:
            print("\nCompresie prin eliminarea frecventelor inalte")
            print("Target SNR =", target_snr, "dB")
            print("SNR obtinut =", round(snr_comp2, 2), "dB")
            print("Radius =", radius)
        else:
            print("\nNu s-a atins SNR-ul dorit.")
    
        fig, ax = plt.subplots(1, 3, figsize=(18, 5))
    
        ax[0].imshow(X, cmap="gray")
        ax[0].set_title("Original")
        ax[0].axis("off")
    
        ax[1].imshow(X_comp, cmap="gray")
        ax[1].set_title(
            f"Percentile\nSNR={snr_comp1:.2f} dB"
        )
        ax[1].axis("off")
    
        ax[2].imshow(X_comp_lp, cmap="gray")
        ax[2].set_title(
            f"Low-pass\nSNR={snr_comp2:.2f} dB"
        )
        ax[2].axis("off")
    
        plt.tight_layout()
        plt.show()
        
    elif opt == "ex3":

        print("SNR inainte :", snr_before)
        print("SNR dupa threshold :", snr_after)
        print("SNR dupa low-pass :", snr_after2)
    
        fig, ax = plt.subplots(2, 2, figsize=(10, 5))
    
        ax[0,0].imshow(X, cmap="gray")
        ax[0,0].set_title("Original")
        ax[0,0].axis("off")
    
        ax[0,1].imshow(X_noisy, cmap="gray")
        ax[0,1].set_title("Noisy")
        ax[0,1].axis("off")
    
        ax[1,0].imshow(X_denoised, cmap="gray")
        ax[1,0].set_title(f"Threshold\nSNR={snr_after:.2f} dB")
        ax[1,0].axis("off")
    
        ax[1,1].imshow(X_denoised2, cmap="gray")
        ax[1,1].set_title(f"Low-pass\nSNR={snr_after2:.2f} dB")
        ax[1,1].axis("off")
    
        plt.tight_layout()
        plt.show()

    else:
        print("Optiune invalida!")





