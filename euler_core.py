"""Inti simulasi: Metode Euler (murni, tanpa solver ODE) + model populasi."""
import numpy as np


# ---------- MODEL (fungsi slope f(t, P)) ----------
def logistic(t, P, r, K):
    """dP/dt = r P (1 - P/K). Jika P > K maka populasi MENURUN menuju K."""
    return r * P * (1 - P / K)


def malthus(t, P, r):
    """dP/dt = r P. Jika r < 0 maka populasi meluruh eksponensial."""
    return r * P


# ---------- METODE EULER ----------
def euler(f, t0, y0, h, durasi, *params):
    """y_{n+1} = y_n + h * f(t_n, y_n). Mengembalikan (array waktu, array nilai)."""
    n = int(round(durasi / h))
    t = np.zeros(n + 1)
    y = np.zeros(n + 1)
    t[0], y[0] = t0, y0
    for i in range(n):
        slope = f(t[i], y[i], *params)
        y[i + 1] = y[i] + h * slope
        t[i + 1] = t[i] + h
    return t, y


# ---------- SOLUSI EKSAK LOGISTIK (untuk validasi) ----------
def logistic_eksak(t, P0, r, K, t0=0.0):
    return K / (1 + ((K - P0) / P0) * np.exp(-r * (t - t0)))


# ---------- METRIK ----------
def mse(y_asli, y_sim):
    y_asli, y_sim = np.asarray(y_asli, float), np.asarray(y_sim, float)
    return float(np.mean((y_asli - y_sim) ** 2))


def simulasi_ke_tahun(f, tahun, P0, h, *params):
    """Jalankan Euler dari tahun[0] lalu ambil nilainya pada tiap tahun data."""
    durasi = tahun[-1] - tahun[0]
    t, y = euler(f, tahun[0], P0, h, durasi, *params)
    return np.interp(tahun, t, y)


# ---------- PENCARIAN PARAMETER (grid search, murni numpy) ----------
def fit_logistik(tahun, P, h=0.25, n_r=60, n_K=60):
    """Cari (r, K) dengan MSE terkecil. P dalam satuan juta agar angka kecil."""
    P0 = P[0]
    r_grid = np.linspace(0.0005, 0.08, n_r)
    K_grid = np.linspace(0.30 * P0, 0.999 * P.min(), n_K)
    best = (None, None, np.inf)
    for r in r_grid:
        for K in K_grid:
            sim = simulasi_ke_tahun(logistic, tahun, P0, h, r, K)
            e = mse(P, sim)
            if e < best[2]:
                best = (r, K, e)
    return best


def fit_malthus(tahun, P, h=0.25, n_r=400):
    P0 = P[0]
    r_grid = np.linspace(-0.03, 0.0, n_r)
    best = (None, np.inf)
    for r in r_grid:
        sim = simulasi_ke_tahun(malthus, tahun, P0, h, r)
        e = mse(P, sim)
        if e < best[1]:
            best = (r, e)
    return best
