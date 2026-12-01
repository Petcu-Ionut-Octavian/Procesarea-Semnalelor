# -*- coding: utf-8 -*-
"""
Created on Fri Nov 20 16:15:44 2026

@author: User
"""
#ex1

import numpy as np
import matplotlib.pyplot as plt

# banda
B = 1

# axa continua pentru desen
t = np.linspace(-3, 3, 2000)

# semnalul original
x = np.sinc(B*t)**2

Fs_list = [1, 1.5, 2, 4]

fig, axs = plt.subplots(2, 2, figsize=(10, 8))

for ax, Fs in zip(axs.ravel(), Fs_list):

    Ts = 1 / Fs

    # punctele de esantionare
    n = np.arange(np.ceil(-3/Ts), np.floor(3/Ts)+1)
    tn = n * Ts

    # esantioane
    xn = np.sinc(B*tn)**2

    # reconstructie Shannon
    xrec = np.zeros_like(t)

    for k in range(len(n)):
        xrec += xn[k] * np.sinc((t - tn[k]) / Ts)

    # semnal original
    ax.plot(t, x, 'k', label='x(t)')

    # reconstructie
    ax.plot(t, xrec, 'g--', label='x̂(t)')

    # puncte esantionate
    ax.stem(tn, xn, linefmt='C1-', markerfmt='C1o', basefmt=' ')

    ax.set_title(f'$F_s={Fs:.2f}$ Hz')
    ax.set_xlim([-3, 3])
    ax.grid(True)

plt.tight_layout()
plt.legend()
plt.savefig("desenul la ex1.pdf")

#%%
#ex2

import numpy as np
import matplotlib.pyplot as plt

N = 100

x0 = np.random.rand(N)
#x0 = np.random.randn(N)

x0 = x0 / np.linalg.norm(x0)
x0 = np.abs(x0)

x1 = np.convolve(x0, x0)
x1 = x1[::2]
x1 = x1 / np.linalg.norm(x1)

x2 = np.convolve(x1, x1)
x2 = x2[::2]
x2 = x2 / np.linalg.norm(x2)

x3 = np.convolve(x2, x2)
x3 = x3[::2]
x3 = x3 / np.linalg.norm(x3)

fig, axs = plt.subplots(4, 1, figsize=(10, 8))

axs[0].plot(x0)
axs[0].set_title("x[n]")

axs[1].plot(x1)
axs[1].set_title("x²[n]")

axs[2].plot(x2)
axs[2].set_title("x⁴[n]")

axs[3].plot(x3)
axs[3].set_title("x⁸[n]")

plt.tight_layout()
plt.savefig("ex 2 semnal random.pdf")


#%%
#ex2

import numpy as np
import matplotlib.pyplot as plt

N = 100

x0 = np.zeros(N)
x0[40:60] = 1

x0 = x0 / np.linalg.norm(x0)

x1 = np.convolve(x0, x0)
x1 = x1[::2]
x1 = x1 / np.linalg.norm(x1)

x2 = np.convolve(x1, x1)
x2 = x2[::2]
x2 = x2 / np.linalg.norm(x2)

x3 = np.convolve(x2, x2)
x3 = x3[::2]
x3 = x3 / np.linalg.norm(x3)

fig, axs = plt.subplots(4, 1, figsize=(10, 8))

axs[0].plot(x0)
axs[0].set_title("x[n]")

axs[1].plot(x1)
axs[1].set_title("x²[n]")

axs[2].plot(x2)
axs[2].set_title("x⁴[n]")

axs[3].plot(x3)
axs[3].set_title("x⁸[n]")

plt.tight_layout()
plt.savefig("ex 2 semnal bloc.pdf")

#%%
#ex2

import numpy as np
import matplotlib.pyplot as plt

N = 100

x0 = np.zeros(N)

# impulsuri dreptunghiulare repetate
for start in [10, 30, 50, 70]:
    x0[start:start+10] = 1

x0 = x0 / np.linalg.norm(x0)

x1 = np.convolve(x0, x0)
x1 = x1[::2]
x1 = x1 / np.linalg.norm(x1)

x2 = np.convolve(x1, x1)
x2 = x2[::2]
x2 = x2 / np.linalg.norm(x2)

x3 = np.convolve(x2, x2)
x3 = x3[::2]
x3 = x3 / np.linalg.norm(x3)

fig, axs = plt.subplots(4, 1, figsize=(10, 8))

axs[0].plot(x0)
axs[0].set_title("x[n]")

axs[1].plot(x1)
axs[1].set_title("x²[n]")

axs[2].plot(x2)
axs[2].set_title("x⁴[n]")

axs[3].plot(x3)
axs[3].set_title("x⁸[n]")

plt.tight_layout()
plt.savefig("ex 2 semnal rectangle.pdf")


#%%
#ex3

import numpy as np

N = 6 # gradul polinoamelor

p = np.random.randint(-5, 6, N + 1)
q = np.random.randint(-5, 6, N + 1)

# Convolutie
r_conv = np.convolve(p, q)

# Inmultire directa
r_direct = np.zeros(2 * N + 1, dtype=int)

for i in range(N + 1):
    for j in range(N + 1):
        r_direct[i + j] += p[i] * q[j]

print(f'{"Coeficientii lui p":<25}', p)
print(f'{"Coeficientii lui q":<25}', q)
print(f'{"Prin convolutie":<25}', r_conv)
print(f'{"Direct":<25}', r_direct)
print(f'{"Sunt egale":<25}', np.array_equal(r_conv, r_direct))



L = len(p) + len(q) - 1

P = np.fft.fft(p, L)
Q = np.fft.fft(q, L)

R = P * Q

r_fft = np.round(np.fft.ifft(R).real)

print()
print("Cu FFT:")
print(f'{"Lungime FFT:":<25}', L)
#print(f'{"FFT(p):":<25}', np.round(P, 3).tolist())
#print(f'{"FFT(q):":<25}', np.round(Q, 3).tolist())
#print(f'{"FFT(p)*FFT(q):":<25}', np.round(R, 3).tolist())
print(f'{"IFFT rezultat:":<25}', r_fft.astype(int))

#%%
#ex 4
import numpy as np
import matplotlib.pyplot as plt

# Semnal aleator
np.random.seed(42)
n = 20
x = np.random.randn(n)

# Deplasare circulara
d = 4
y = np.roll(x, d)

# Metoda 1: corelatie circulara
r1 = np.fft.ifft(np.fft.fft(x) * np.conj(np.fft.fft(y)))

# Metoda 2: raport spectral
r2 = np.fft.ifft(np.fft.fft(y) / np.fft.fft(x))

# Deplasarea estimata
d_est1 = np.argmax(np.abs(r1))
d_est2 = np.argmax(np.abs(r2))

print("Deplasare reala:", d)
print("Deplasare estimata cu inmultire:", d_est1)
print("Deplasare estimata cu impartire:", d_est2)

# Grafice
plt.figure(figsize=(12,8))

plt.subplot(4,1,1)
plt.stem(x)
plt.title("Semnalul original x")
plt.grid()

plt.subplot(4,1,2)
plt.stem(y)
plt.title(f"Semnalul deplasat y (d={d})")
plt.grid()

plt.subplot(4,1,3)
plt.stem(np.abs(r1))
plt.title("IFFT(FFT(x) * conj(FFT(y)))")
plt.grid()

plt.subplot(4,1,4)
plt.stem(np.abs(r2))
plt.title("IFFT(FFT(y) / FFT(x))")
plt.grid()

plt.tight_layout()
plt.savefig("ex4.pdf")


# Observatie:
# Pentru o deplasare circulara d = 4 si un semnal de lungime N = 20,
# metoda bazata pe corelatia circulara:
#     IFFT(FFT(x) * conj(FFT(y)))
# produce un maxim la pozitia N - d = 16.
#
# Metoda bazata pe raportul spectral:
#     IFFT(FFT(y) / FFT(x))
# produce un impuls la pozitia deplasarii d = 4.
#
# Diferenta apare deoarece prima metoda determina deplasarea inversa
# (echivalenta cu -d modulo N), in timp ce a doua recupereaza direct
# operatorul de deplasare.

#%%
#ex 5

import numpy as np
import matplotlib.pyplot as plt


# Fereastra dreptunghiulara
def rectangular_window(N):
    w = np.zeros(N)

    start = N // 4
    stop = 3 * N // 4

    w[start:stop] = 1

    return w


# Fereastra Hanning
def hanning_window(N):
    n = np.arange(N)
    return 0.5 - 0.5 * np.cos(2 * np.pi * n / (N - 1))


# Parametri
Nw = 200
f = 100
A = 1
phi = 0

# Alegem frecventa de esantionare
fs = 1000

# Vector timp
t = np.arange(Nw) / fs

# Sinusoida
x = A * np.sin(2 * np.pi * f * t + phi)

# Ferestre
w_rect = rectangular_window(Nw)
w_hann = hanning_window(Nw)

# Semnale ferestruite
x_rect = x * w_rect
x_hann = x * w_hann

# Afisare
plt.figure(figsize=(12,8))

plt.subplot(3,1,1)
plt.plot(t, x)
plt.title("Sinusoida originala")
plt.grid()

plt.subplot(3,1,2)
plt.plot(t, x_rect)
plt.title("Sinusoida trecuta prin fereastra dreptunghiulara")
plt.grid()

plt.subplot(3,1,3)
plt.plot(t, x_hann)
plt.title("Sinusoida trecuta prin fereastra Hanning")
plt.grid()

plt.tight_layout()
plt.savefig("ex5.pdf")



# Observatie:
# Fereastra dreptunghiulara nu modifica amplitudinea semnalului,
# mentinand valorile constante pe intreaga durata.
#
# Fereastra Hanning atenueaza semnalul la capete si il mentine
# maxim in zona centrala. Aceasta reduce discontinuitatile de la
# margini si fenomenul de spectral leakage in analiza FFT.


#%%
# ============================================================
# EXERCITIUL 6 - FILTRAREA SEMNALULUI DE TRAFIC
# ============================================================

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from scipy.signal import butter, cheby1, filtfilt


# ============================================================
# (a) SELECTAREA UNEI PORTIUNI DE 3 ZILE
# ============================================================

# Citirea fisierului
data = pd.read_csv("Train.csv")

# Selectam prima coloana (modifica daca este nevoie)
signal = data["Count"].values

# 3 zile = 72 ore
x = signal[:72]

plt.figure(figsize=(10,4))
plt.plot(x)
plt.title("Semnal trafic - 3 zile")
plt.xlabel("Ora")
plt.ylabel("Numar vehicule")
plt.grid()
plt.savefig("Semnal trafic - 3 zile.pdf")


# ============================================================
# (b) FILTRARE CU MEDIE ALUNEcATOARE
# ============================================================

windows = [5, 9, 13, 17]

plt.figure(figsize=(10,5))
plt.plot(x, label="Original", linewidth=2)

for w in windows:
    x_smooth = np.convolve(x, np.ones(w), 'valid') / w
    plt.plot(x_smooth, label=f"w={w}")

plt.title("Filtru medie alunecatoare")
plt.xlabel("Ora")
plt.ylabel("Numar vehicule")
plt.legend()
plt.grid()
plt.savefig("Filtru medie alunecatoare.pdf")

# Observatie:
# Cu cat fereastra este mai mare,
# cu atat semnalul devine mai neted,
# dar se pierd mai multe detalii locale.


# ============================================================
# (c) ALEGEREA FRECVENTEI DE TAIERE
# ============================================================

# Perioada de esantionare = 1 ora
Ts = 1

# Frecventa de esantionare
fs = 1 / Ts

# Frecventa Nyquist
f_nyquist = fs / 2

# Frecventa de taiere aleasa
fc = 0.1

# Frecventa normalizata
Wn = fc / f_nyquist

print("Frecventa esantionare =", fs)
print("Frecventa Nyquist =", f_nyquist)
print("Frecventa taiere =", fc)
print("Frecventa normalizata =", Wn)

# Observatie:
# Frecventa normalizata trebuie sa fie intre 0 si 1,
# unde 1 reprezinta frecventa Nyquist.


# ============================================================
# (d) PROIECTAREA FILTRELOR
# ============================================================

order = 5
rp = 5

# Filtru Butterworth
b_butter, a_butter = butter(order, Wn, btype='low')

# Filtru Chebyshev I
b_cheby, a_cheby = cheby1(order, rp, Wn, btype='low')


# ============================================================
# (e) FILTRAREA SEMNALULUI
# ============================================================

x_butter = filtfilt(b_butter, a_butter, x)
x_cheby = filtfilt(b_cheby, a_cheby, x)

plt.figure(figsize=(12,6))

plt.plot(x, label="Original", linewidth=2)
plt.plot(x_butter, label="Butterworth", linewidth=2)
plt.plot(x_cheby, label="Chebyshev", linewidth=2)

plt.title("Comparatie filtre")
plt.xlabel("Ora")
plt.ylabel("Numar vehicule")
plt.legend()
plt.grid()
plt.savefig("Comparatie filtre.pdf")

# Observatie:
#
# Butterworth:
# - raspuns neted
# - fara ondulatii in banda de trecere
# - potrivit pentru semnale de trafic
#
# Chebyshev:
# - tranzitie mai abrupta
# - introduce ondulatii controlate de rp
# - elimina mai agresiv frecventele inalte


# ============================================================
# (f) REPROIECTAREA FILTRELOR
# ============================================================

# Butterworth ordin mai mic
b_but3, a_but3 = butter(3, Wn, 'low')
x_but3 = filtfilt(b_but3, a_but3, x)

# Butterworth ordin mai mare
b_but8, a_but8 = butter(8, Wn, 'low')
x_but8 = filtfilt(b_but8, a_but8, x)

plt.figure(figsize=(12,6))
plt.plot(x, label="Original")
plt.plot(x_but3, label="Butterworth ordin 3")
plt.plot(x_but8, label="Butterworth ordin 8")
plt.legend()
plt.grid()
plt.title("Efectul ordinului filtrului Butterworth")
plt.savefig("Efectul ordinului filtrului Butterworth.pdf")


# ============================================================
# CHEBYSHEV CU ALTE VALORI rp
# ============================================================

b_cheb1, a_cheb1 = cheby1(5, 1, Wn, 'low')
x_cheb1 = filtfilt(b_cheb1, a_cheb1, x)

b_cheb10, a_cheb10 = cheby1(5, 10, Wn, 'low')
x_cheb10 = filtfilt(b_cheb10, a_cheb10, x)

plt.figure(figsize=(12,6))
plt.plot(x, label="Original")
plt.plot(x_cheb1, label="Chebyshev rp=1")
plt.plot(x_cheb10, label="Chebyshev rp=10")
plt.legend()
plt.grid()
plt.title("Efectul parametrului rp")
plt.savefig("Efectul parametrului rp.pdf")

# Observatie:
#
# rp mic:
# - ondulatii reduse
# - raspuns mai stabil
#
# rp mare:
# - ondulatii mai pronuntate
# - tranzitie mai abrupta
#
# In general, pentru date de trafic,
# Butterworth de ordin 5 sau 6 ofera un compromis bun
# intre netezire si pastrarea formei semnalului.



#%%

import pandas as pd

data = pd.read_csv("Train.csv")

print(data.head())      # primele 5 linii
print()
print(data.columns)     # numele coloanelor
print()
print(data.info())      # tipurile de date








