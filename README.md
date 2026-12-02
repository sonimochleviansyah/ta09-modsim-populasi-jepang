# TA-09 MOSI - Simulasi Penurunan Populasi Jepang (Logistik + Metode Euler)

Aplikasi Streamlit untuk mensimulasikan penurunan populasi Jepang dengan model logistik
`dP/dt = rP(1 - P/K)` (K < P0 sehingga populasi menurun menuju K) dan model Malthus
`dP/dt = rP` (r < 0), diselesaikan dengan **Metode Euler buatan sendiri** (tanpa solver ODE).

## Struktur
- `app.py` : aplikasi Streamlit
- `euler_core.py` : fungsi Euler, model, MSE, dan grid search parameter
- `prepare_data.py` : mengubah CSV World Bank / Kaggle menjadi `dataset.csv`
- `dataset.csv` : data Tahun, Populasi (Jepang)
- `TA09_Euler_Jepang.ipynb` : notebook proses dari load data sampai hasil

## Cara menjalankan
1. `pip install -r requirements.txt`
2. Unduh data populasi (World Bank SP.POP.TOTL atau Kaggle "World Population 1960-2023"), lalu:
   `python prepare_data.py nama_file_unduhan.csv`  -> menghasilkan `dataset.csv`
3. `streamlit run app.py`

## Cara pakai
Geser slider r, K, h, dan tahun awal. Tombol *Cari parameter terbaik* melakukan grid search
untuk MSE terkecil. MSE ditampilkan real-time.

## Sumber data
World Bank, Population total (SP.POP.TOTL): https://data.worldbank.org/indicator/SP.POP.TOTL
