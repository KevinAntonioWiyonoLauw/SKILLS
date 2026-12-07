# Draf Uji — Laras Baik

Cache MCP pada arsitektur mikroservis memperpendek waktu respons sekaligus menaikkan konsistensi data antar layanan. Penelitian ini menguji dua strategi cache, yaitu cache lokal per layanan dan cache terdistribusi, pada beban 500 permintaan per detik selama 30 menit. Pengujian dijalankan di atas klaster tiga node dengan spesifikasi 4 vCPU dan 8 GB RAM per node.

Hasil pengujian menunjukkan cache terdistribusi menurunkan latensi persentil ke-95 dari 412 ms menjadi 138 ms, atau turun 66,5% (Tabel 3). Tingkat kesalahan pembacaan turun dari 2,4% ke 0,7%, sedangkan cache lokal justru menaikkan angka tersebut menjadi 3,1% akibat ketidakcocokan versi antar replika. Temuan ini sejalan dengan hasil Saputra dan Handoko (2024) yang melaporkan penalti invalidasi serupa pada klaster Redis.

Biaya konsistensi tidaklah nol. Cache terdistribusi menambah 18 ms pada jalur tulis, dan penambahan itu membuat operasi tulis 9% lebih lambat dibandingkan tanpa cache. Angka tersebut masih berada di bawah ambang yang dapat diterima untuk sistem inventori, tetapi perlu diperhitungkan pada beban tulis dominan. Dengan demikian, pilihan strategi cache bergantung pada rasio baca terhadap tulis pada masing-masing layanan, bukan pada satu ukuran tunggal.

Konfigurasi uji memakai masa berlaku 60 detik dan kebijakan pengusiran LRU. Penulis berpendapat bahwa angka ini terlalu pendek untuk katalog produk yang berubah dua kali sehari [penulis].