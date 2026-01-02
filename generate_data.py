import pandas as pd
import random

titles = [
    "Penerapan Algoritma Genetika untuk Penjadwalan Mata Kuliah",
    "Analisis Sentimen pada Twitter Menggunakan Naive Bayes",
    "Sistem Pakar Diagnosa Penyakit Tanaman Padi dengan Metode Forward Chaining",
    "Implementasi Deep Learning untuk Deteksi Objek pada Video CCTV",
    "Rancang Bangun Aplikasi E-Commerce Berbasis Web dengan K-Means Clustering",
    "Optimasi Jalur Distribusi Barang Menggunakan Ant Colony Optimization",
    "Sistem Temu Kembali Informasi Dokumen Teks dengan Metode Vector Space Model",
    "Klasifikasi Citra X-Ray Paru-Paru Menggunakan Convolutional Neural Network",
    "Aplikasi Chatbot Layanan Akademik Menggunakan Natural Language Processing",
    "Prediksi Harga Saham Menggunakan Long Short-Term Memory (LSTM)",
    "Pengembangan Sistem Informasi Geografis Pemetaan Daerah Rawan Banjir",
    "Analisis Perbandingan Algoritma Sorting Quick Sort dan Merge Sort",
    "Sistem Keamanan Jaringan Menggunakan Intrusion Detection System (IDS)",
    "Penerapan Internet of Things (IoT) untuk Monitoring Suhu Ruangan Server",
    "Deteksi Hoax pada Berita Online Menggunakan Support Vector Machine",
    "Implementasi Kriptografi AES-256 untuk Keamanan File Dokumen",
    "Sistem Rekomendasi Pemilihan Jurusan Kuliah dengan Metode AHP",
    "Augmented Reality untuk Pengenalan Hewan Langka pada Anak Usia Dini",
    "Pengolahan Citra Digital untuk Deteksi Kematangan Buah Tomat",
    "Analisis Performa Web Server Apache dan Nginx pada Platform Linux"
]

authors = [f"Mahasiswa {i}" for i in range(1, 21)]
years = [random.randint(2018, 2024) for _ in range(20)]

abstracts = [
    f"Penelitian ini membahas tentang {t.lower()}. Metode yang digunakan memberikan hasil yang cukup baik dalam menyelesaikan masalah yang ada. Diharapkan sistem ini dapat membantu pengguna." 
    for t in titles
]

df = pd.DataFrame({
    'Judul': titles,
    'Penulis': authors,
    'Tahun': years,
    'Abstrak': abstracts
})

df.to_excel('data_ta.xlsx', index=False)
print("Dummy data 'data_ta.xlsx' created successfully.")
