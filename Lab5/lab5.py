# -*- coding: utf-8 -*-
"""
Created on Fri Nov 13 16:11:59 2026

@author: User
"""

import numpy as np
import matplotlib.pyplot as plt

# Citire date
x = np.genfromtxt('Train.csv',delimiter=',',skip_header=1,usecols=2)

# =====================================================
# a) Frecventa de esantionare
# =====================================================

Ts = 3600  # secunde (1 ora)
fs = 1 / Ts

print("a)")
print("Ts =", Ts, "s")
print("fs =", fs, "Hz")
print()

# =====================================================
# b) Numarul de esantioane
# =====================================================

N = len(x)

print("b)")
print("Numar esantioane =", N)
print()

# =====================================================
# c) Durata semnalului
# =====================================================

durata_sec = N * Ts
durata_ore = N
durata_zile = N / 24

print("c)")
print("Durata =", durata_sec, "secunde")
print("Durata =", durata_ore, "ore")
print("Durata =", durata_zile, "zile")
print()


# =====================================================
# d) Transformata Fourier si afisarea modulului
# =====================================================

X = np.fft.fft(x)

# Modulul transformatei normalizat
X_abs = np.abs(X) / N

# Pastram doar jumatate din spectru
X_abs = X_abs[:N // 2]

# Vectorul frecventelor
f = fs * np.linspace(0, N // 2 - 1, N // 2)

print("d)")
print("Transformata Fourier calculata.")
print()

plt.figure(figsize=(10, 5))
plt.plot(f, X_abs)
plt.xlabel("Frecventa [Hz]")
plt.ylabel("|X(f)|")
plt.title("Modulul transformatei Fourier")
plt.grid(True)
plt.xscale('log')
plt.yscale('log')
plt.show()


# =====================================================
# e) Eliminarea componentei continue
# =====================================================

X_fara_dc = X.copy()
X_fara_dc[0] = 0

plt.figure(figsize=(10, 5))
plt.plot(f, np.abs(X_fara_dc[:N//2]))
plt.xlabel("Frecventa [Hz]")
plt.ylabel("|X(f)|")
plt.title("Spectrul fara componenta continua")
plt.grid()
plt.xscale('log')
plt.yscale('log')
plt.show()



# =====================================================
# f) Frecventa dominanta
# =====================================================
save_val=X[0]
X[0]=0
k_max = np.argmax(np.abs(X[:N//2]))
f_max = f[k_max]

print("f)")
print("Frecventa dominanta =", f_max, "Hz")
print("Perioada =", 1/f_max, "ore")

print()
print(f"{'Frecventa(1/h)':<18} | {'Amplitudine':<12} | {'Ore':<10} | {'Zile':<10} | {'Sapt.':<10} | {'Luni':<10} | {'Ani':<10}")
print("-"*100)

ind = np.argsort(np.abs(X[:N//2]))[-4:]

for i in ind[::-1]:
    T_ore = 1 / f[i]

    print(
        f"{f[i]:<18.8e} | "
        f"{np.abs(X[i]):<12.2f} | "
        f"{T_ore:<10.2f} | "
        f"{T_ore/24:<10.2f} | "
        f"{T_ore/(24*7):<10.2f} | "
        f"{T_ore/(24*30):<10.2f} | "
        f"{T_ore/(24*365):<10.2f}"
    )



# =====================================================
# g) O luna de trafic incepand cu o zi de luni
# =====================================================

print("\n\ng)")

import pandas as pd

df = pd.read_csv("Train.csv")

# cautam prima zi de luni dupa esantionul 1000
start = None

for i in range(1000, len(df)):
    if pd.to_datetime(df["Datetime"][i], dayfirst=True).weekday() == 0:
        start = i
        break

# o luna ~ 30 zile = 30*24 ore
lungime = 30 * 24

plt.figure(figsize=(14, 5))
plt.plot(df["Count"][start:start+lungime])
plt.title(f"Trafic pe o luna (start = {start})")
plt.xlabel("Ore")
plt.ylabel("Numar masini")
plt.grid()
plt.show()

print("Esantion start:", start)
print("Data start:", df["Datetime"][start])








# =====================================================
# h) Cum identificam data
# =====================================================


print("""
h) Metoda propusă pentru estimarea datei de început a setului de date

1. Se identifică mai întâi periodicitatea săptămânală din semnal.
   Zilele de sâmbătă și duminică tind să aibă un trafic diferit de zilele
   lucrătoare, astfel încât pot fi localizate intervalele care corespund
   weekendurilor. Odată identificat modelul săptămânal, se poate determina
   succesiunea probabilă a zilelor săptămânii.

2. După stabilirea structurii săptămânale, se analizează variațiile pe termen
   lung ale traficului și se compară cu comportamentul tipic al traficului
   urban în diferite anotimpuri. Valorile mai mari sau mai mici ale traficului,
   împreună cu modificările graduale ale acestuia, pot indica trecerea dintre
   anotimpuri.

3. Se analizează eventualele perioade atipice care pot corespunde
   sărbătorilor legale sau vacanțelor. Acestea produc de regulă scăderi
   sau creșteri caracteristice ale traficului. Distribuția acestor evenimente
   este comparată cu calendarul pentru a restrânge intervalele posibile.

4. După identificarea săptămânilor, anotimpurilor și a perioadelor asociate
   sărbătorilor, se poate estima anul corespunzător datelor analizate.

5. Estimarea finală poate fi verificată prin compararea statisticilor anuale
   (de exemplu media traficului) cu valori cunoscute pentru aceeași intersecție
   sau pentru intersecții similare.

Acuratețea metodei depinde de regularitatea traficului, de existența
sărbătorilor sau evenimentelor speciale și de nivelul de zgomot al datelor.
""")


plt.figure(figsize=(15,5))
plt.plot(x, linewidth=0.5)
plt.title("Traficul pe intreaga perioada")
plt.xlabel("Ora")
plt.ylabel("Numar masini")
plt.grid()
plt.show()


# =====================================================
# i) Filtrare low-pass in domeniul Fourier
# =====================================================

X_filtrat = np.fft.fft(x)
N = len(x)

# pastram doar primele 100 componente Fourier
cutoff = 183

X_filtrat[cutoff:N-cutoff] = 0   # daca comentez aici se suprapun perfect

x_filtrat = np.fft.ifft(X_filtrat).real

plt.figure(figsize=(15,5))
plt.plot(x, label="Original", alpha=0.5)
plt.plot(x_filtrat, label="Filtrat", linewidth=2)
plt.title("Semnal original vs. semnal filtrat")
plt.xlabel("Esantion")
plt.ylabel("Numar masini")
# plt.xlim(2500,3000)
# plt.ylim(0,200)
plt.legend()
plt.grid()
plt.show()


print("""
Am ales k = 183 deoarece acesta este aproximativ indicele pentru care
frecvența ajunge la 10^-2 (1/oră). Componentele spectrale cu frecvențe
mai mari de 10^-2 corespund unor perioade mai mici de aproximativ 100 de ore
(≈ 4.17 zile) și sunt considerate în principal variații rapide sau zgomot.

Prin urmare, păstrez componentele cu frecvențe sub 10^-2 (1/oră),
care descriu fenomene periodice importante precum ciclul săptămânal,
lunar sau sezonier, și elimin componentele de frecvență mai mare.
""")



#%%

import pandas as pd

df = pd.read_csv("Train.csv")

print(df.head())
print(df.shape)
print(df.columns)














