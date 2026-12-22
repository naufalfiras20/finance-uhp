# Checklist QA — Finance Monitoring

App: https://vfffkwayrjepacmbasmo.supabase.co/functions/v1/app
Penguji: ____________  Tanggal: ____________  Browser/HP: ____________

**Aturan main**
- Ini **data live**. Semua data uji harus diawali **"QA-"** (nama pelanggan, catatan) dan dihapus/dibatalkan setelah dites. Jangan edit faktur/pembayaran asli.
- Jangan ubah angka asli tanpa izin. Kalau perlu cek angka asli, cukup **lihat**, jangan simpan.
- Kalau ada yang salah: catat **halaman, langkah, hasil yang muncul, hasil yang seharusnya**, plus screenshot.
- Tandai: ☑ lulus · ✗ gagal (tulis di kolom catatan) · — tidak dites.

---

## 1. Login & akun
- [ ] Login Master dengan user + sandi benar → masuk dashboard
- [ ] Sandi salah → ditolak, ada pesan jelas, tidak masuk
- [ ] User kosong / sandi kosong → ditolak
- [ ] Logout lalu tekan tombol Back browser → tidak bisa lihat data
- [ ] Refresh halaman saat login → tetap login
- [ ] Login Finance → menu sesuai peran
- [ ] Login Accounting → hanya **lihat**, tombol tambah/edit/hapus tidak ada atau ditolak
- [ ] (Master) buat akun uji, ganti sandi, nonaktifkan → akun nonaktif tidak bisa login; hapus akun uji

## 2. Dashboard
- [ ] Kartu penjualan bulan ini = jumlah faktur terbit bulan itu (cocokkan dengan daftar Faktur)
- [ ] Piutang = jumlah sisa tagihan faktur yang belum lunas
- [ ] Kas diterima bulan ini = jumlah penerimaan bulan itu
- [ ] Klik angka di kartu → rincian muncul dan totalnya sama dengan angka kartu
- [ ] Ganti bulan → semua angka ikut berubah, tidak ada angka bulan lain tercampur

## 3. Target & Realisasi (menu Sales Target)
- [ ] Pilih **November 2026**. Angka yang diharapkan:
  - Belum terbit ≈ **224,9 jt** (14 faktur + 1 draft Dragon Tears)
  - Existing ≈ **268,8 jt** (termasuk Ads Unza 50 jt — kasus khusus, memang masuk)
  - New ≈ **49,6 jt**
  - Total ≈ **543,4 jt**
  - (Excel menunjukkan 493,4 jt; selisih persis 50 jt = Ads Unza. Ini sudah disetujui.)
- [ ] Isi target (mis. 1.385.285.198) → Simpan → tampil di kartu, "Sisa" = target − total, persentase benar
- [ ] Refresh halaman → target tetap tersimpan
- [ ] Target 0 / dikosongkan → target terhapus, tidak error
- [ ] Isi huruf / minus / angka sangat besar → tidak merusak halaman
- [ ] Pindah bulan (‹ ›) lalu kembali → target tiap bulan terpisah, tidak tertukar
- [ ] Tombol **Salin ringkasan** → teks hasil tempel (paste) berisi 6 baris: Belum terbit, Existing, New, Total, Target, Sisa
- [ ] Tabel "Rincian per brand": total kolom sama dengan kartu atas
- [ ] Klik angka Existing / New per brand → rincian faktur muncul
- [ ] Brand BD & AM terisi benar (lihat bagian 8)
- [ ] Ubah tanggal faktur Oktober yang bertanda "belum terbit" → tetap di November (dashboard tidak ikut tanggal)

## 4. Faktur (Penjualan)
- [ ] Daftar faktur: filter bulan, pelanggan, status, pencarian nomor/nama bekerja
- [ ] Buat faktur uji "QA-…": isi pelanggan, baris, qty, harga, diskon, add-on → total = Σ(harga×qty) − diskon + add-on
- [ ] Nomor faktur otomatis berurutan, tidak ganda
- [ ] PPh 0,5% final / 2% PPh 23 / tidak ada → hitungan benar
- [ ] Qty 0, harga minus, diskon > subtotal, kolom kosong → ditolak atau ditangani, tidak jadi total aneh/NaN
- [ ] Teks sangat panjang & karakter aneh (`' " < >`) di nama/catatan → tidak merusak tampilan
- [ ] Cetak / lihat PDF faktur → nomor, pelanggan, total sama dengan layar
- [ ] Edit faktur → riwayat/log tercatat
- [ ] Batalkan faktur uji → tidak dihitung di dashboard & piutang
- [ ] **Cocokkan 5 faktur asli dengan Accurate** (hanya lihat): 7-1814 (53.266.332), 7-1850, 7-1851, 7-1862, 7-1872 → total sama persis

## 5. Draft / Proyeksi
- [ ] Proyeksi per bulan: Dragon Tears ada di **November 2026**
- [ ] Buat draft uji → muncul di proyeksi bulan yang dipilih dan di "Belum terbit" dashboard
- [ ] Terbitkan draft → pindah dari proyeksi ke faktur, nomor terisi
- [ ] Hapus draft uji → hilang dari semua laporan

## 6. Pembayaran / Penerimaan
- [ ] Catat pembayaran uji: kas bank + PPh dipotong = nilai alokasi ke faktur
- [ ] Bayar sebagian → status "sebagian", sisa piutang benar
- [ ] Bayar lunas → status lunas, piutang jadi 0
- [ ] Bayar lebih dari sisa → ditolak atau ada peringatan
- [ ] Bayar penuh tanpa potong PPh (klien bayar 99,5%) → PPh dicatat sebagai final, sisa 0
- [ ] Satu pembayaran dialokasikan ke 2 faktur → total alokasi = total pembayaran
- [ ] Batalkan (void) pembayaran uji → faktur kembali berutang
- [ ] Cek 5 pembayaran Nov asli (lihat saja): 7-1852, 7-1862, 7-1863, 7-1865, 7-1870 → nominal & PPh sama dengan Accurate

## 7. Kas, Bank & Proyeksi Cash In
- [ ] Saldo/daftar kas sesuai penerimaan yang dicatat
- [ ] Proyeksi cash in memuat: sudah diterima, faktur terbit (A/R), belum terbit (draft)
- [ ] Faktur yang punya tanggal janji bayar → muncul di tanggal itu
- [ ] Faktur jatuh tempo lewat → dijadwalkan ulang wajar, tidak di masa lalu
- [ ] Ubah rentang tanggal → angka berubah sesuai

## 8. Komisi (BD / AM)
- [ ] Pelanggan **new** → komisi ke **BD**; pelanggan **existing** → ke **AM**
- [ ] Komisi = 1% × (total faktur − PPh faktur)
- [ ] Komisi hanya bisa dibayar setelah klien **lunas**
- [ ] Faktur Ads (mis. 7-1872) → **tidak ada komisi**
- [ ] Faktur lama (sebelum Oktober, komisi dimatikan) → tidak menambah utang komisi
- [ ] Cek pelanggan: Beamarry BD Derry / AM Nata; About The Fit BD Derry; Naisday BD Aul / AM Tesa; Hazel Celeste BD Dion
- [ ] "Dery" dan "Derry" = satu orang (hanya ada penjual Derry)
- [ ] **Diketahui belum lengkap:** Hazel Celeste (AM), Marzano, Skinmee, Hairmony, Upcircle belum punya AM/BD → catat saja, bukan bug
- [ ] Tandai komisi dibayar → status berubah, total utang komisi turun; batalkan tandai → kembali

## 9. Pelanggan & Penjual
- [ ] Tambah pelanggan "QA-…" lengkap dengan BD/AM → tersimpan
- [ ] Nama pelanggan kembar → ada peringatan atau ditangani
- [ ] Edit lalu hapus pelanggan uji; pelanggan yang punya faktur **tidak boleh** terhapus tanpa peringatan
- [ ] Tambah/edit penjual uji; penjual yang dipakai faktur tidak boleh hilang begitu saja

## 10. Laporan & Ekspor
- [ ] Total laporan penjualan per bulan = total di dashboard
- [ ] Umur piutang (aging) → faktur masuk kelompok yang benar
- [ ] Ekspor (jika ada) → buka di Excel, angka sama, tidak ada kolom bergeser
- [ ] Laporan bulan tanpa data → tampil "belum ada", bukan error

## 11. Tampilan & perangkat
- [ ] Chrome desktop, Safari, HP (Android/iPhone): tidak ada tombol terpotong atau tabel yang tidak bisa digulir
- [ ] Mode terang & gelap terbaca
- [ ] Bahasa ID/EN (jika ada tombolnya) → label tidak kosong
- [ ] Format rupiah konsisten (titik ribuan), tidak ada "NaN", "undefined", "null"

## 12. Ketahanan
- [ ] Dua orang login bersamaan, satu edit → yang lain lihat perubahan setelah refresh, data tidak saling timpa
- [ ] Putus internet saat simpan → ada pesan error, data tidak hilang setengah
- [ ] Klik Simpan dua kali cepat → tidak membuat data ganda
- [ ] Daftar panjang (semua faktur 2026) → halaman tetap lancar (< 3 detik)
- [ ] Tutup tab, buka lagi → data sama dengan sebelumnya

## 13. Keamanan dasar
- [ ] Buka link halaman dalam tanpa login → diarahkan ke login
- [ ] Accounting tidak bisa membuka menu Master (akun, hapus data) lewat URL langsung
- [ ] Sandi tidak terlihat di layar atau di URL

---

## Setelah selesai
- [ ] Semua data "QA-…" sudah dihapus / dibatalkan
- [ ] Daftar temuan dikirim ke ____________ (format: halaman · langkah · hasil · seharusnya · screenshot)

## Daftar temuan
| # | Halaman | Langkah | Hasil sekarang | Seharusnya | Tingkat (tinggi/sedang/rendah) |
|---|---------|---------|----------------|------------|-------------------------------|
| 1 | | | | | |
| 2 | | | | | |
| 3 | | | | | |
