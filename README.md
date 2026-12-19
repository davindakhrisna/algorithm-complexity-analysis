# Perbandingan Algoritma Quick Sort Iteratif dan Rekursif pada Data Transaksi

## Anggota Kelompok

- 108072530020 - Davinda Khrisna Adyatma
- 108072500169 - Andrian Hidayat
- 108072530007 - Haziel Agalio Sapury

Kelas IF 05-02 (VRO)

## Studi Kasus

Studi kasus yang diambil adalah pengurutan nominal transaksi (`Amount`) dari dataset Credit Card Fraud Detection yang bersumber dari Kaggle. Setiap transaksi direpresentasikan sebagai pasangan `(row_id, amount)` dan diurutkan berdasarkan nilai `amount`. Proses pengurutan ini diperlukan sebagai dasar bagi pengolahan data transaksi lebih lanjut, misalnya pengelompokan nominal atau pencarian transaksi dengan nilai tertentu.

## Penggunaan Dataset di Web

Halaman web memuat `creditcard.csv` di sisi server. Kolom yang digunakan hanya `Amount`, lalu setiap baris diubah menjadi pasangan `(row_id, amount)`. Total baris yang dimuat ditampilkan langsung pada halaman web.

Saat tombol **Jalankan Benchmark** ditekan, browser mengirim satu atau beberapa ukuran `n` (multi input, dipisahkan koma) ke endpoint `/api/benchmark`. Server mengambil sampel sebanyak `n` transaksi dari dataset tersebut (`random`, `sorted_asc`, `sorted_desc`, atau `nearly_sorted`), kemudian menjalankan Quick Sort iteratif dan rekursif pada sampel tersebut untuk setiap ukuran input yang dipilih. Setelah benchmark selesai, halaman web menampilkan tabel hasil untuk semua ukuran input dan tabel **Data dari Dataset** berisi lima transaksi pertama sebelum diurutkan dan hasil setelah diurutkan. Dengan demikian, data yang diurutkan pada setiap benchmark benar-benar berasal dari dataset Credit Card Fraud Detection, bukan data terpisah dari dataset.

## Algoritma

Algoritma Quick Sort, baik versi rekursif maupun iteratif, menggunakan skema partisi Lomuto dengan pivot berupa elemen terakhir (`arr[high]`).

Perbedaan keduanya terletak pada mekanisme eksekusinya. Versi rekursif memanggil dirinya sendiri untuk memproses bagian kiri dan kanan dari pivot. Versi iteratif menyimpan rentang indeks `(low, high)` ke dalam stack eksplisit, kemudian memprosesnya satu per satu menggunakan perulangan `while` hingga stack kosong.

## Grafik Running Time

![Grafik perbandingan running time](results/benchmark_chart.svg)

Data hasil pengujian secara lengkap tersedia pada berkas `results/benchmark_results.csv`.

## Analisis

**Data acak.** Jumlah perbandingan meningkat sesuai dengan kompleksitas $O(n \log n)$. Pada `n = 500` terdapat 5.482 perbandingan, sedangkan pada `n = 10000` terdapat 362.543 perbandingan. Waktu eksekusi versi rekursif dan iteratif relatif sama karena keduanya menggunakan partisi yang identik.

**Data terurut naik (`sorted_asc`).** Pada kondisi ini, pivot selalu berupa elemen terbesar sehingga partisi yang dihasilkan sangat tidak seimbang. Jumlah perbandingan menjadi $\frac{n(n-1)}{2}$, yaitu 499.500 pada `n = 1000` dan 49.995.000 pada `n = 10000`, sehingga kompleksitasnya menjadi $O(n^2)$. Waktu eksekusi versi iteratif meningkat dari sekitar 73 ms menjadi 11.011 ms.

**Batas rekursi.** Versi rekursif mengalami `RecursionError` mulai dari `n = 1000` pada data `sorted_asc` karena kedalaman rekursi melampaui batas call stack Python. Versi iteratif tetap dapat menyelesaikan proses pengurutan karena stack-nya disimpan pada memori biasa. Pada data `sorted_desc` dan `nearly_sorted`, kinerja algoritma juga menurun dibandingkan dengan data acak, namun tidak sebesar pada `sorted_asc` (karena pada dataset ini terdapat banyak nilai `Amount` yang sama).

## Referensi

1. ULB Machine Learning Group. Credit Card Fraud Detection Dataset. Kaggle. https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud
2. Cormen, T. H., Leiserson, C. E., Rivest, R. L., & Stein, C. Introduction to Algorithms (3rd ed.). MIT Press, 2009.
3. Python Software Foundation. time.perf_counter. https://docs.python.org/3/library/time.html#time.perf_counter

## Cara Menjalankan Program

```bash
python import_dataset.py   # jalankan jika berkas creditcard.csv belum tersedia
python -m src.benchmark
python app.py              # akses melalui http://127.0.0.1:5000
```
