# Absensi konten 2027

Spreadsheet absensi dan jam posting untuk Narumisa, Atap Langit, dan Obara.

1. `NODE_PATH=$(npm root -g) node karakter.js gambar` menggambar karakternya.
2. `python3 absensi.py gambar absensi.xlsx` membuat file Excel setahun penuh.
3. Unggah ke Google Drive sebagai Google Sheets, lalu set zona waktu ke Asia/Jakarta.

Label warna (dropdown), tombol "Ke hari ini", dan link bulan dipasang langsung di Google Sheets, jadi tidak ada di file Excel.

Catatan: atas permintaan pemilik, sheet yang dipakai sekarang sudah disederhanakan langsung di Google Sheets. Tab akun hanya berisi hari, tanggal, link referensi, platform, status, dan jam upload, ditambah tab REKAP yang terisi otomatis. Skrip di folder ini masih membuat versi lengkap yang pertama.

Obara sekarang punya spreadsheet sendiri, terpisah dari Narumisa dan Atap Langit. Status awalnya WAITING FOR UPLOAD (sebelumnya BELUM). `python3 rekap.py gambar rekap.xlsx` membuat dua tab rekap otomatisnya: REKAP_DUA untuk Narumisa + Atap Langit dan REKAP_OBARA untuk Obara. Tab itu disalin ke spreadsheet masing-masing lalu diganti nama jadi REKAP.
