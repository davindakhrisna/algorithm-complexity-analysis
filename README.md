# Algorithm Complexity Analysis — Quick Sort pada Data Transaksi

## Identitas Tugas

- **Mata Kuliah / Kelas**: Analisis Kompleksitas Algoritma — `IF 05-02` (`VRO`)
- **Algoritma**: Quick Sort rata-rata $O(n \log n)$ dan kasus terburuk $O(n^2)$
- **Domain & Dataset**: Perbankan & Transaksi — [Credit Card Fraud Detection (Kaggle)](https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud)
- **Skema Partisi**: Lomuto Partition dengan pivot elemen terakhir (`arr[high]`)
- **Format Data**: `list[tuple[int, float]]` berisi `(row_id, amount)`, diurutkan berdasarkan `amount`

### Anggota Kelompok

| NIM | Nama | GitHub |
|---|---|---|
| `10807253020` | Davinda Khrisna Adyatma | [@davindakhrisna](https://github.com/davindakhrisna) |
| `108072500169` | Andrian Hidayat | [@andrianhidayat1106](https://github.com/andrianhidayat1106) |
| `108072530007` | Haziel Agalio Sapury | [@irhziel](https://github.com/irhziel) |

## Deskripsi Studi Kasus

Permasalahan yang diangkat adalah pengurutan nominal transaksi (`Amount`) dari dataset Credit Card Fraud Detection. Setiap transaksi direpresentasikan sebagai pasangan `(row_id, amount)`. Pengurutan nominal penting sebagai tahap dasar analisis transaksi, misalnya untuk mengambil nominal terbesar/terkecil, membagi transaksi ke dalam rentang nilai, atau mendeteksi anomali berbasis nominal. Program membandingkan efisiensi Quick Sort iteratif dan rekursif pada data acak, sudah terurut, terurut menurun, dan hampir terurut.

## Deskripsi Algoritma

Kedua implementasi menggunakan skema partisi Lomuto dengan pivot elemen terakhir:

- **Rekursif** (`quicksort_recursive`): memilih pivot, mempartisi array, lalu memanggil dirinya sendiri untuk subarray kiri dan kanan. Kedalaman pemanggilan sebanding dengan kedalaman rekursi Quick Sort.
- **Iteratif** (`quicksort_iterative`): menggantikan call stack dengan stack eksplisit berisi pasangan indeks `(low, high)`. Selama stack belum kosong, satu rentang diambil, dipartisi, lalu subrentang yang masih berisi minimal dua elemen didorong kembali ke stack.

Keduanya mengembalikan metrik jumlah perbandingan dan kedalaman/ukuran stack maksimum, sehingga efisiensi dapat dibandingkan secara adil.

## Struktur Project

- `import_dataset.py` — mengunduh dataset Credit Card Fraud Detection ke `creditcard.csv`
- `src/data_loader.py` — memuat transaksi dan menghasilkan 4 skenario data
- `src/quicksort.py` — Quick Sort rekursif dan iteratif dengan stack eksplisit
- `src/benchmark.py` — pengukuran benchmark dan pembuatan `results/benchmark_results.csv`
- `app.py` + `templates/` + `static/` — aplikasi web Flask perbandingan running time (offline, tanpa CDN)
- `tests/` — unit test untuk data loader, Quick Sort, benchmark, dan endpoint web
- `results/benchmark_results.csv` — sumber data hasil benchmark
- `results/benchmark_chart.svg` — grafik perbandingan running time dari hasil benchmark

## Setup Environment

### Python + uv (Linux/macOS/Windows)

1. Install uv:

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

   Di Windows (PowerShell):

   ```powershell
   powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
   ```

2. Install Python 3.14.7 dan buat virtual environment:

   ```bash
   uv python install 3.14.7
   uv venv --python 3.14.7
   ```

3. Aktifkan environment:

   ```bash
   source .venv/bin/activate        # Linux/macOS
   .venv\Scripts\activate           # Windows
   ```

4. Install dependency yang sudah di-pin:

   ```bash
   uv pip install -r requirements.txt
   ```

### Nix (opsional)

Project ini juga menyediakan `flake.nix` dengan Python, uv, ruff, pyright, dan black:

```bash
direnv allow
# atau
nix develop
```

## Cara Menjalankan

### 1. Unduh Dataset

```bash
python import_dataset.py
```

Script ini membuat `creditcard.csv` di root project.

### 2. Jalankan Unit Test

```bash
python -m unittest discover -s tests -v
```

Jika `pytest` terpasang, test yang sama juga dapat dijalankan dengan:

```bash
pytest
```

### 3. Jalankan Benchmark

```bash
python -m src.benchmark
```

Perintah ini menjalankan skenario `random`, `sorted_asc`, `sorted_desc`, dan `nearly_sorted` untuk ukuran `n = 500, 1000, 2000, 5000, 10000`, masing-masing 3 kali run, lalu menyimpan hasil ke `results/benchmark_results.csv` dan menampilkan ringkasan tabel di terminal.

### 4. Jalankan Aplikasi Web

```bash
python app.py
```

Buka `http://127.0.0.1:5000` di browser. Dataset dimuat sekali saat aplikasi start. Fitur yang tersedia:

- Memilih algoritma iteratif dan/atau rekursif
- Input ukuran `n` (1–10.000) dengan tombol preset 10 / 100 / 1.000 / 10.000
- Tabel hasil berisi algoritma, `n`, waktu (ms), dan status
- Grafik garis SVG dua seri (iteratif vs rekursif) dengan sumbu dan legend
- `RecursionError` ditampilkan sebagai status `gagal (RecursionError)`, bukan HTTP 500
- Seluruh aset disajikan lokal sehingga aman untuk demo tanpa internet

## Hasil Benchmark

Data lengkap tersimpan di `results/benchmark_results.csv`, dan grafik perbandingan running time tersedia di `results/benchmark_chart.svg`:

![Grafik perbandingan running time Quick Sort iteratif vs rekursif](results/benchmark_chart.svg)

Ringkasan hasil dari `python -m src.benchmark`:

| Skenario | n | Algoritma | Waktu (ms) | Perbandingan | Kedalaman/Stack | Status |
|---|---:|---|---:|---:|---:|---|
| `random` | 500 | iterative | 1.3003 | 5482 | 12 | OK |
| `random` | 500 | recursive | 1.1507 | 5482 | 33 | OK |
| `sorted_asc` | 500 | iterative | 18.2381 | 124750 | 1 | OK |
| `sorted_asc` | 500 | recursive | 16.4666 | 124750 | 500 | OK |
| `sorted_desc` | 500 | iterative | 6.4828 | 56665 | 21 | OK |
| `sorted_desc` | 500 | recursive | 6.3279 | 56665 | 265 | OK |
| `nearly_sorted` | 500 | iterative | 2.2169 | 18116 | 36 | OK |
| `nearly_sorted` | 500 | recursive | 2.1352 | 18116 | 66 | OK |
| `random` | 1000 | iterative | 2.5956 | 12680 | 12 | OK |
| `random` | 1000 | recursive | 2.4027 | 12680 | 56 | OK |
| `sorted_asc` | 1000 | iterative | 73.5142 | 499500 | 1 | OK |
| `sorted_asc` | 1000 | recursive | 73.4977 | - | - | RecursionError |
| `sorted_desc` | 1000 | iterative | 23.7017 | 195041 | 38 | OK |
| `sorted_desc` | 1000 | recursive | 22.7685 | 195041 | 475 | OK |
| `nearly_sorted` | 1000 | iterative | 3.8226 | 26192 | 27 | OK |
| `nearly_sorted` | 1000 | recursive | 3.7936 | 26192 | 65 | OK |
| `random` | 2000 | iterative | 6.3144 | 31216 | 11 | OK |
| `random` | 2000 | recursive | 6.0294 | 31216 | 101 | OK |
| `sorted_asc` | 2000 | iterative | 308.1137 | 1999000 | 1 | OK |
| `sorted_asc` | 2000 | recursive | 229.7306 | - | - | RecursionError |
| `sorted_desc` | 2000 | iterative | 79.3477 | 622590 | 68 | OK |
| `sorted_desc` | 2000 | recursive | 77.0989 | 622590 | 796 | OK |
| `nearly_sorted` | 2000 | iterative | 15.5013 | 93407 | 25 | OK |
| `nearly_sorted` | 2000 | recursive | 14.3464 | 93407 | 121 | OK |
| `random` | 5000 | iterative | 23.4430 | 123860 | 18 | OK |
| `random` | 5000 | recursive | 22.5236 | 123860 | 249 | OK |
| `sorted_asc` | 5000 | iterative | 2175.6507 | 12497500 | 1 | OK |
| `sorted_asc` | 5000 | recursive | 829.4048 | - | - | RecursionError |
| `sorted_desc` | 5000 | iterative | 413.4320 | 2925331 | 150 | OK |
| `sorted_desc` | 5000 | recursive | 357.4631 | - | - | RecursionError |
| `nearly_sorted` | 5000 | iterative | 33.1000 | 205779 | 37 | OK |
| `nearly_sorted` | 5000 | recursive | 32.5357 | 205779 | 258 | OK |
| `random` | 10000 | iterative | 66.2494 | 362543 | 16 | OK |
| `random` | 10000 | recursive | 63.9945 | 362543 | 479 | OK |
| `sorted_asc` | 10000 | iterative | 11011.0323 | 49995000 | 1 | OK |
| `sorted_asc` | 10000 | recursive | 2320.7774 | - | - | RecursionError |
| `sorted_desc` | 10000 | iterative | 1625.9444 | 9532940 | 280 | OK |
| `sorted_desc` | 10000 | recursive | 1128.4771 | - | - | RecursionError |
| `nearly_sorted` | 10000 | iterative | 81.9989 | 508267 | 47 | OK |
| `nearly_sorted` | 10000 | recursive | 80.9055 | 508267 | 475 | OK |

## Analisis Kompleksitas

### Average Case $O(n \log n)$ — Data `random`

Pada data acak, pivot elemen terakhir cenderung membagi array menjadi dua bagian yang relatif seimbang. Jumlah perbandingan versi iteratif dan rekursif identik karena keduanya memakai `partition_lomuto` yang sama. Untuk `random`:

- `n = 500` → 5.482 perbandingan
- `n = 1000` → 12.680 perbandingan
- `n = 2000` → 31.216 perbandingan
- `n = 5000` → 123.860 perbandingan
- `n = 10000` → 362.543 perbandingan

Pertumbuhan ini mengikuti pola $O(n \log n)$, bukan kuadratik. Waktu iteratif dan rekursif juga sangat berdekatan (misalnya 66,25 ms vs 63,99 ms pada `n = 10000`) karena biaya dominan ada di proses partisi, bukan di mekanisme pemanggilan.

### Worst Case $O(n^2)$ — Data Terurut dan Hampir Terurut

Dengan pivot elemen terakhir (`arr[high]`), data yang sudah terurut membuat partisi sangat tidak seimbang:

- **`sorted_asc`**: pivot selalu elemen terbesar sehingga semua elemen lain masuk ke sisi kiri dan partisi hanya memisahkan satu elemen. Perbandingan menjadi $\frac{n(n-1)}{2}$. Terlihat pada hasil: 499.500 (`n = 1000`), 1.999.000 (`n = 2000`), 12.497.500 (`n = 5000`), dan 49.995.000 (`n = 10000`). Ketika `n` naik 10 kali, perbandingan naik sekitar 100 kali, dan waktu iteratif melonjak dari 73,5 ms menjadi 11.011 ms.
- **`sorted_desc`**: pivot selalu elemen terkecil, sehingga partisi juga cenderung memisahkan satu elemen. Pada dataset ini banyak nominal `Amount` yang bernilai sama; karena kondisi partisi memakai `<= pivot`, elemen kembar ikut terkumpul di kiri dan sedikit menyeimbangkan partisi. Meski demikian pertumbuhannya tetap superlinear dan jauh di atas data acak (9.532.940 perbandingan pada `n = 10000`).
- **`nearly_sorted`**: 5% swap acak cukup memutus rantai partisi terburuk sehingga perbandingan turun drastis dibanding `sorted_asc` (508.267 pada `n = 10000`). Namun kedalaman rekursi mencapai 475, sudah dekat dengan batas stack Python, sehingga perbaikan pivot (misalnya median-of-three atau pivot acak) tetap disarankan untuk produksi.

### Call Stack vs Explicit Stack

- **Rekursif**: setiap partisi menambah frame pada call stack Python. Pada `sorted_asc`, kedalaman mencapai `n` sehingga `n = 1000` sudah memicu `RecursionError` (batas default Python sekitar 1000 frame). Pada `sorted_desc`, `n = 5000` dan `n = 10000` juga gagal. Benchmark menangkap `RecursionError` dan mencatatnya sebagai status, bukan menghentikan proses.
- **Iteratif**: range yang harus diproses disimpan pada stack eksplisit di heap. Pada `sorted_asc`, stack mencapai ukuran maksimum 1 karena hanya satu subrange non-kosong yang didorong; pada `sorted_desc` maksimum 280 untuk `n = 10000`. Versi iteratif tidak pernah terkena `RecursionError` dan tetap menyelesaikan semua skenario, meskipun kompleksitas waktunya tetap $O(n^2)$ untuk kasus terburuk.

Kesimpulannya, kedua implementasi memiliki kompleksitas algoritmik yang sama karena memakai skema partisi yang sama; perbedaan utamanya adalah ketahanan terhadap batas call stack Python. Untuk data terurut berukuran besar, versi iteratif lebih aman, sedangkan perbaikan skema pivot diperlukan jika ingin menghindari $O(n^2)$.

## Referensi

1. ULB Machine Learning Group. *Credit Card Fraud Detection Dataset*. Kaggle: https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud
2. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. (2009). *Introduction to Algorithms* (3rd ed.). MIT Press. (Bab 7: Quicksort)
3. Python Software Foundation. *time.perf_counter — Python 3 Documentation*: https://docs.python.org/3/library/time.html#time.perf_counter
