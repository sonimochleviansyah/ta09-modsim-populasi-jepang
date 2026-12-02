"""Ubah CSV World Bank / Kaggle menjadi dataset.csv (Tahun, Populasi) untuk Jepang.

Pemakaian:
    python prepare_data.py file_unduhan.csv
Mendukung 2 format:
 1) World Bank  : API_SP.POP.TOTL_DS2_en_csv_v2_*.csv  (kolom 'Country Name', '1960', ...)
 2) Kaggle      : fredericksalazar  (kolom 'country_name', 'n_1960', ...)
"""
import sys
import pandas as pd

NEGARA = {"Japan", "Jepang"}


def baca(path):
    try:  # World Bank memiliki 4 baris metadata di awal
        df = pd.read_csv(path, skiprows=4)
        if "Country Name" not in df.columns:
            raise ValueError
        kolom_nama = "Country Name"
    except Exception:
        df = pd.read_csv(path)
        kolom_nama = "country_name" if "country_name" in df.columns else "Country Name"
    return df, kolom_nama


def main(path):
    df, kolom_nama = baca(path)
    baris = df[df[kolom_nama].isin(NEGARA)]
    if baris.empty:
        sys.exit("Baris 'Japan' tidak ditemukan. Cek nama kolom negara di file.")
    baris = baris.iloc[0]
    data = []
    for kolom, nilai in baris.items():
        nama = str(kolom).replace("n_", "")
        if nama.isdigit() and pd.notna(nilai):
            data.append((int(nama), float(nilai)))
    out = pd.DataFrame(data, columns=["Tahun", "Populasi"]).sort_values("Tahun")
    out.to_csv("dataset.csv", index=False)
    print(f"dataset.csv dibuat: {len(out)} baris, {out.Tahun.min()}-{out.Tahun.max()}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Pemakaian: python prepare_data.py file_unduhan.csv")
    main(sys.argv[1])
