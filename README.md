# Quick Sort Iteratif vs Rekursif: Adu Performa di Data Transaksi

## Anggota

- 10807253020 - Davinda Khrisna Adyatma
- 108072500169 - Andrian Hidayat
- 108072530007 - Haziel Agalio Sapury

Kelas IF 05-02 (VRO)

## Studi Kasus

Di proyek ini kita ngurutin nominal transaksi (`Amount`) dari dataset Credit Card Fraud Detection di Kaggle. Tiap transaksi disimpan sebagai pasangan `(row_id, amount)`, terus diurutin berdasarkan `amount`. Urutan ini berguna buat bahan olah data transaksi selanjutnya, misalnya ngelompokin nominal atau nyari transaksi dengan nilai tertentu.

## Algoritma

Quick Sort versi rekursif dan iteratif sama-sama pakai partisi Lomuto, dengan pivot di elemen terakhir (`arr[high]`).

Bedanya ada di cara jalannya. Versi rekursif manggil dirinya sendiri buat sisi kiri dan kanan pivot. Versi iteratif nyimpen rentang indeks `(low, high)` ke stack eksplisit, lalu ngeprosesnya satu per satu pakai `while` sampai stack-nya kosong.

## Grafik Running Time

![Grafik perbandingan running time](results/benchmark_chart.svg)

Data lengkapnya ada di `results/benchmark_results.csv`.

## Analisis

**Data acak.** Jumlah perbandingan naik sesuai $O(n \log n)$. Di `n = 500` ada 5.482 perbandingan, sedangkan di `n = 10000` jadi 362.543. Waktu eksekusi rekursif dan iteratif juga hampir sama, soalnya partisi yang dipakai identik.

**Data terurut naik (`sorted_asc`).** Di sini pivot selalu jatuh ke elemen terbesar, jadi partisinya super timpang. Perbandingannya jadi $\frac{n(n-1)}{2}$, yaitu 499.500 di `n = 1000` dan 49.995.000 di `n = 10000`, alias masuk $O(n^2)$. Waktu versi iteratif ikut melonjak dari sekitar 73 ms ke 11.011 ms.

**Batas rekursi.** Versi rekursif kena `RecursionError` mulai `n = 1000` di `sorted_asc`, karena kedalaman rekursinya nembus batas call stack Python. Versi iteratif aman dan tetap kelar, soalnya stack-nya disimpan di memori biasa. Di `sorted_desc` dan `nearly_sorted`, performanya juga lebih lambat dibanding data acak, tapi nggak separah `sorted_asc` (karena di dataset ini banyak nilai `Amount` yang kembar).

## Referensi

1. ULB Machine Learning Group. Credit Card Fraud Detection Dataset. Kaggle. https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud
2. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. Introduction to Algorithms (3rd ed.). MIT Press, 2009.
3. Python Software Foundation. time.perf_counter. https://docs.python.org/3/library/time.html#time.perf_counter

## Cara Menjalankan

```bash
python import_dataset.py   # kalau creditcard.csv belum ada
python -m src.benchmark
python app.py              # buka http://127.0.0.1:5000
```