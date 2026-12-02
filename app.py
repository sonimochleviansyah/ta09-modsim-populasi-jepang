"""TA-09 MOSI - Simulasi Penurunan Populasi Jepang (Logistik + Euler) - Streamlit."""
import os
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

from euler_core import (logistic, malthus, simulasi_ke_tahun, mse,
                        fit_logistik, fit_malthus)

st.set_page_config(page_title="Simulasi Populasi Jepang", layout="wide")
st.title("Simulasi Penurunan Populasi Jepang")
st.caption("Model Logistik & Malthus dengan Metode Euler (implementasi manual, tanpa solver ODE)")

# ---------------- DATA ----------------
@st.cache_data
def muat(path_atau_file):
    df = pd.read_csv(path_atau_file)
    df = df[["Tahun", "Populasi"]].dropna().sort_values("Tahun")
    df["Juta"] = df["Populasi"] / 1e6
    return df

if os.path.exists("dataset.csv"):
    data = muat("dataset.csv")
else:
    st.warning("dataset.csv tidak ditemukan. Unggah CSV dengan kolom Tahun dan Populasi.")
    up = st.file_uploader("Unggah dataset.csv", type="csv")
    if up is None:
        st.stop()
    data = muat(up)

tahun_puncak = int(data.loc[data["Juta"].idxmax(), "Tahun"])
tahun_min, tahun_max = int(data["Tahun"].min()), int(data["Tahun"].max())

# ---------------- SIDEBAR ----------------
st.sidebar.header("Pengaturan")
mulai = st.sidebar.slider("Tahun awal simulasi (P0 diambil dari data)",
                          tahun_min, tahun_max - 5, min(tahun_puncak + 2, tahun_max - 5))
sub = data[data["Tahun"] >= mulai].reset_index(drop=True)
tahun = sub["Tahun"].to_numpy(float)
P = sub["Juta"].to_numpy(float)
P0 = P[0]

h = st.sidebar.select_slider("Step size h (tahun)", options=[0.05, 0.1, 0.25, 0.5, 1.0, 2.0, 5.0], value=0.5)
tahun_prediksi = st.sidebar.slider("Prediksi ke depan (tahun)", 0, 50, 20)

if "r" not in st.session_state:
    st.session_state.r, st.session_state.K = 0.01, float(0.9 * P.min())
    st.session_state.rm = -0.002

if st.sidebar.button("Cari parameter terbaik (grid search)"):
    with st.spinner("Mencari r dan K dengan MSE terkecil..."):
        r_b, K_b, _ = fit_logistik(tahun, P)
        rm_b, _ = fit_malthus(tahun, P)
    st.session_state.r, st.session_state.K, st.session_state.rm = float(r_b), float(K_b), float(rm_b)

r = st.sidebar.slider("r  (laju, logistik)", 0.0005, 0.08, float(np.clip(st.session_state.r, 0.0005, 0.08)), 0.0005, format="%.4f")
K = st.sidebar.slider("K  (populasi keseimbangan, juta)", float(0.3 * P0), float(P0 * 1.2),
                      float(np.clip(st.session_state.K, 0.3 * P0, P0 * 1.2)), 0.5)
rm = st.sidebar.slider("r Malthus (negatif = menurun)", -0.03, 0.01, float(np.clip(st.session_state.rm, -0.03, 0.01)), 0.0005, format="%.4f")

if K >= P0:
    st.sidebar.info("K >= P0: logistik akan NAIK menuju K. Untuk penurunan, pilih K < P0.")
if h * r > 2:
    st.sidebar.error("h * r > 2: Euler tidak stabil. Kecilkan h.")

# ---------------- SIMULASI ----------------
sim_log = simulasi_ke_tahun(logistic, tahun, P0, h, r, K)
sim_mal = simulasi_ke_tahun(malthus, tahun, P0, h, rm)
mse_log, mse_mal = mse(P, sim_log), mse(P, sim_mal)

# proyeksi ke depan
tahun_all = np.arange(tahun[0], tahun[-1] + tahun_prediksi + 1, 1.0)
proy_log = simulasi_ke_tahun(logistic, tahun_all, P0, h, r, K)
proy_mal = simulasi_ke_tahun(malthus, tahun_all, P0, h, rm)

# ---------------- METRIK ----------------
c1, c2, c3, c4 = st.columns(4)
c1.metric("MSE Logistik (juta²)", f"{mse_log:.4f}")
c2.metric("MSE Malthus (juta²)", f"{mse_mal:.4f}")
c3.metric("RMSE Logistik (juta)", f"{mse_log ** 0.5:.3f}")
c4.metric("Puncak populasi di data", f"{tahun_puncak}")

# ---------------- GRAFIK ----------------
fig, ax = plt.subplots(figsize=(11, 5.5))
ax.plot(data["Tahun"], data["Juta"], color="lightgray", lw=2, label="Data asli (seluruh periode)")
ax.plot(tahun, P, "ko", ms=4, label="Data asli (periode simulasi)")
ax.plot(tahun_all, proy_log, "r--", label=f"Euler Logistik (r={r:.4f}, K={K:.1f})")
ax.plot(tahun_all, proy_mal, "b-.", label=f"Euler Malthus (r={rm:.4f})")
ax.axvline(tahun[-1], color="gray", ls=":", lw=1)
ax.set_xlabel("Tahun")
ax.set_ylabel("Populasi (juta jiwa)")
ax.set_title(f"Populasi Jepang: data vs simulasi Euler (h = {h})")
ax.legend()
ax.grid(True, alpha=0.4)
st.pyplot(fig)

st.subheader(f"Proyeksi populasi pada {int(tahun_all[-1])}")
p1, p2 = st.columns(2)
p1.metric("Logistik (juta)", f"{proy_log[-1]:.2f}")
p2.metric("Malthus (juta)", f"{proy_mal[-1]:.2f}")

with st.expander("Tabel data vs simulasi"):
    st.dataframe(pd.DataFrame({"Tahun": tahun.astype(int), "Data (juta)": P,
                               "Logistik": sim_log, "Malthus": sim_mal}))

st.caption("Catatan: logistik tunggal hanya bisa naik atau turun menuju K, sehingga simulasi dimulai "
           "dari periode pasca-puncak populasi.")
