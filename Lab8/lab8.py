# -*- coding: utf-8 -*-

import numpy as np
import matplotlib.pyplot as plt
from statsmodels.tsa.ar_model import AutoReg
from sklearn.metrics import mean_squared_error


# =====================================================
# PARAMETRI GLOBALI 
# =====================================================

N = 1000

# Trend de grad 2
TREND_A = 0.0001
TREND_B = 0.01
TREND_C = 10

# Sezon
AMP1 = 5
AMP2 = 3

FREQ1 = 1 / 50
FREQ2 = 1 / 120

# zgomot
NOISE_STD = 2

# model AR
P = 20

# predictie m pasi
M = 5

# seed pentru reproductibilitate
SEED = 42


# =====================================================
# (a) GENERAREA SERIEI
# =====================================================

np.random.seed(SEED)

t = np.arange(N)

trend = TREND_A * t**2 + TREND_B * t + TREND_C

season = (
    AMP1 * np.sin(2 * np.pi * FREQ1 * t)
    + AMP2 * np.sin(2 * np.pi * FREQ2 * t)
)

noise = np.random.normal(0, NOISE_STD, N)

x = trend + season + noise


# =====================================================
# AFISARE COMPONENTE
# =====================================================

fig, ax = plt.subplots(4, 1, figsize=(12, 10))

ax[0].plot(t, trend)
ax[0].set_title("Trend")

ax[1].plot(t, season)
ax[1].set_title("Sezon")

ax[2].plot(t, noise)
ax[2].set_title("Zgomot")

ax[3].plot(t, x)
ax[3].set_title("Serie finala")

plt.tight_layout()
# plt.show()
plt.savefig("Afisare componente.pdf")


# =====================================================
# (b) AUTOCORELATIE
# =====================================================

autocorr_full = np.correlate(x, x, mode='full')

autocorr = autocorr_full[N - 1:]

autocorr = autocorr / autocorr[0]

plt.figure(figsize=(10, 5))
plt.plot(autocorr)
plt.title("Autocorelatie")
plt.xlabel("Lag")
plt.ylabel("ACF (AutoCorrelation Function)")
plt.grid()
# plt.show()
plt.savefig("ACF (AutoCorrelation Function).pdf")


# =====================================================
# (c) MODEL AR(p)
# =====================================================

model = AutoReg(x, lags=P)

model_fit = model.fit()

pred = model_fit.predict(
    start=P,
    end=N - 1
)

plt.figure(figsize=(12, 6))

plt.plot(x, label='Original')

plt.plot(
    np.arange(P, N),
    pred,
    label=f'AR({P})',
    linewidth=2
)

plt.legend()
plt.grid()
# plt.show()
plt.savefig("Predictii.pdf")


# =====================================================
# EROARE AR
# =====================================================

mse = mean_squared_error(x[P:], pred)

print()
print("===== AR =====")
print(f"Ordin p = {P}")
print(f"MSE = {mse:.6f}")


# =====================================================
# (d) PREDICTIE M PASI IN VIITOR
# =====================================================

future = model_fit.predict(
    start=N,
    end=N + M - 1
)

print()
print(f"Predictie pentru urmatorii {M} pasi:")
print(future)

plt.figure(figsize=(12, 6))

# seria originală
plt.plot(t, x, label="Serie originala")

# punctele prezise în viitor
t_future = np.arange(N, N + M)

plt.stem(
    t_future,
    future,
    linefmt='r-',
    markerfmt='ro',
    basefmt='k-',
    label=f'Predictii {M} pasi'
)

plt.xlabel("n")
plt.ylabel("x[n]")
plt.title("Predictie AR in viitor")
plt.legend()
plt.grid(True)
plt.xlim(900,1100)

# plt.show()
plt.savefig("Predictie AR in viitor.pdf")


# =====================================================
# TUNING AUTOMAT p
# =====================================================

print()
print("===== TUNING p =====")

split = int(0.8 * N)

train = x[:split]
test = x[split:]

candidate_p = [1, 2, 5, 10, 20, 30, 40, 50]

mse_values = []

best_p = None
best_mse = np.inf

for p in candidate_p:

    try:

        model = AutoReg(train, lags=p)
        fit = model.fit()

        pred = fit.predict(
            start=len(train),
            end=len(train) + len(test) - 1
        )

        mse = mean_squared_error(test, pred)

        mse_values.append(mse)

        print(f"p={p:2d}   mse={mse:.6f}")

        if mse < best_mse:
            best_mse = mse
            best_p = p

    except Exception as e:

        mse_values.append(np.nan)
        print(f"p={p}: eroare -> {e}")


print()
print(f"Cel mai bun p = {best_p}")
print(f"MSE minim = {best_mse:.6f}")



plt.figure(figsize=(8,5))

plt.plot(candidate_p, mse_values, '-o')

plt.xlabel("p")
plt.ylabel("MSE")
plt.title("MSE in functie de ordinul AR(p)")
plt.grid(True)

# plt.show()
plt.savefig("MSE in functie de ordinul AR(p).pdf")