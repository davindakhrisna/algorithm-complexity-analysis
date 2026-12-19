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

Saat tombol **Jalankan Benchmark** ditekan, browser mengirim skenario data dan rentang ukuran `n` ke endpoint `/api/benchmark`. Format rentangnya `awal-akhir` (ukuran dipilih otomatis dan bervariasi) atau `awal-akhir:interval` (misalnya `1000-10000:500`), dengan maksimal 100 ukuran input. Skenario yang tersedia adalah `random`, `sorted_asc`, `sorted_desc`, dan `nearly_sorted`. Server mengambil sampel sebanyak `n` transaksi dari dataset tersebut, kemudian menjalankan Quick Sort iteratif dan rekursif pada sampel tersebut untuk setiap ukuran input dalam rentang. Setelah benchmark selesai, halaman web menampilkan seluruh baris tabel hasil dan tabel **Data dari Dataset** berisi data sampel sebelum dan sesudah diurutkan (5 awal dan 5 akhir, atau semua baris bila opsi **Tampilkan semua data** dicentang). Pengguna juga dapat mencari baris dataset berdasarkan nilai atau rentang `Amount`. Dengan demikian, data yang diurutkan pada setiap benchmark benar-benar berasal dari dataset Credit Card Fraud Detection, bukan data terpisah dari dataset.

## Algoritma

Algoritma Quick Sort, baik versi rekursif maupun iteratif, menggunakan skema partisi Lomuto dengan pivot berupa elemen terakhir (`arr[high]`).

Perbedaan keduanya terletak pada mekanisme eksekusinya. Versi rekursif memanggil dirinya sendiri untuk memproses bagian kiri dan kanan dari pivot. Versi iteratif menyimpan rentang indeks `(low, high)` ke dalam stack eksplisit, kemudian memprosesnya satu per satu menggunakan perulangan `while` hingga stack kosong.

## Grafik Running Time

Grafik perbandingan running time dan data hasil pengujian lengkap dihasilkan dengan menjalankan `python -m src.benchmark` ke folder `results/`.

## Analisis

**Data acak.** Jumlah perbandingan meningkat sesuai dengan kompleksitas $O(n \log n)$. Pada `n = 500` terdapat 5.482 perbandingan, sedangkan pada `n = 10000` terdapat 362.543 perbandingan. Waktu eksekusi versi rekursif dan iteratif relatif sama karena keduanya menggunakan partisi yang identik.

**Data terurut naik (`sorted_asc`).** Pada kondisi ini, pivot selalu berupa elemen terbesar sehingga partisi yang dihasilkan sangat tidak seimbang. Jumlah perbandingan menjadi $\frac{n(n-1)}{2}$, yaitu 499.500 pada `n = 1000` dan 49.995.000 pada `n = 10000`, sehingga kompleksitasnya menjadi $O(n^2)$. Waktu eksekusi versi iteratif meningkat dari sekitar 73 ms menjadi 11.011 ms.

**Batas rekursi.** Versi rekursif mengalami `RecursionError` mulai dari `n = 1000` pada data `sorted_asc` karena kedalaman rekursi melampaui batas call stack Python. Versi iteratif tetap dapat menyelesaikan proses pengurutan karena stack-nya disimpan pada memori biasa. Pada data `sorted_desc` dan `nearly_sorted`, kinerja algoritma juga menurun dibandingkan dengan data acak, namun tidak sebesar pada `sorted_asc` (karena pada dataset ini terdapat banyak nilai `Amount` yang sama).

## Referensi

1. ULB Machine Learning Group. Credit Card Fraud Detection Dataset. Kaggle. https://www.kaggle.com/datasets/mlg-ulb/creditcardfraud

## Cara Menjalankan Program

```bash
python import_dataset.py   # jalankan jika berkas creditcard.csv belum tersedia
python -m src.benchmark
python app.py              # akses melalui http://127.0.0.1:5000
```
