# Perbandingan Quick Sort Iteratif dan Rekursif pada Data Transaksi

## Anggota

- 10807253020 - Davinda Khrisna Adyatma
- 108072500169 - Andrian Hidayat
- 108072530007 - Haziel Agalio Sapury

Kelas IF 05-02 (VRO)

## Studi Kasus

Studi kasus yang diambil adalah pengurutan nominal transaksi (`Amount`) dari dataset Credit Card Fraud Detection (Kaggle). Data transaksi disimpan sebagai pasangan `(row_id, amount)`, lalu diurutkan berdasarkan `amount`. Pengurutan ini dibutuhkan sebagai dasar untuk mengolah data transaksi, misalnya mengelompokkan nominal atau mencari transaksi dengan nilai tertentu.

## Algoritma

Quick Sort rekursif dan iteratif sama-sama memakai partisi Lomuto dengan pivot elemen terakhir (`arr[high]`).

Versi rekursif memanggil dirinya sendiri untuk bagian kiri dan kanan pivot. Versi iteratif menyimpan rentang indeks `(low, high)` ke stack eksplisit, lalu memprosesnya satu per satu dengan `while` sampai stack kosong.

## Grafik Running Time

![Grafik perbandingan running time](results/benchmark_chart.svg)

Data lengkap ada di `results/benchmark_results.csv`.

## Analisis

Pada data acak, jumlah perbandingan naik mengikuti $O(n \log n)$. Di `n = 500` ada 5.482 perbandingan, sedangkan di `n = 10000` ada 362.543 perbandingan. Waktu rekursif dan iteratif juga mirip karena keduanya memakai partisi yang sama.

Pada data terurut naik (`sorted_asc`), pivot selalu elemen terbesar sehingga partisi sangat timpang. Perbandingannya menjadi $\frac{n(n-1)}{2}$, yaitu 499.500 di `n = 1000` dan 49.995.000 di `n = 10000`, sehingga masuk $O(n^2)$. Waktu versi iteratif naik dari sekitar 73 ms ke 11.011 ms.

Versi rekursif kena `RecursionError` mulai `n = 1000` pada `sorted_asc` karena kedalaman rekursinya melebihi batas call stack Python. Versi iteratif tetap selesai karena stack-nya disimpan di memori biasa. Pada `sorted_desc` dan `nearly_sorted`, hasilnya juga melambat dibanding data acak walaupun tidak sebesar `sorted_asc` (di dataset ini banyak nilai `Amount` yang sama).

## Referensi

1. ULB Machine Learning Group. Credit Card Fraud Detection Dataset. Kaggle. https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud
2. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. Introduction to Algorithms (3rd ed.). MIT Press, 2009.
3. Python Software Foundation. time.perf_counter. https://docs.python.org/3/library/time.html#time.perf_counter

## Menjalankan

```bash
python import_dataset.py   # kalau creditcard.csv belum ada
python -m src.benchmark
python app.py              # buka http://127.0.0.1:5000
```
