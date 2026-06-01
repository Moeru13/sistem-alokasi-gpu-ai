import os
import random
from flask import Flask, render_template, request, redirect, url_for, session, flash
from algoritma.hungarian import HungarianSolver

app = Flask(__name__)
app.secret_key = os.urandom(24)

# Default data untuk studi kasus 6 (Alokasi Beban Komputasi AI)
DATASET_DEFAULT = [
    "Dataset Citra Satelit (100GB)",
    "Dataset Citra Medis MRI (80GB)",
    "Dataset Citra Wajah LFW (50GB)",
    "Dataset Citra Kendaraan (120GB)",
    "Dataset Citra Ritel COCO (150GB)",
    "Dataset Citra Rontgen Thorax (70GB)",
    "Dataset Citra Hewan ImageNet (200GB)",
    "Dataset Citra Produk E-Commerce (90GB)",
    "Dataset Citra OCR Dokumen (60GB)",
    "Dataset Citra Gestur Tangan (40GB)",
    "Dataset Citra Sidik Jari (30GB)",
    "Dataset Citra Defek Fabrik (110GB)",
    "Dataset Citra Rambu Lalu Lintas (85GB)",
    "Dataset Citra Vegetasi Hutan (130GB)",
    "Dataset Citra Kanker Histopatologi (95GB)",
    "Dataset Citra Deteksi Masker (45GB)",
    "Dataset Citra Ekspresi Wajah (55GB)",
    "Dataset Citra Karakter Plat Nomor (75GB)",
    "Dataset Citra Klasifikasi Sampah (65GB)",
    "Dataset Citra Deteksi Plat Tektonik (140GB)"
]

GPU_DEFAULT = [
    "GPU NVIDIA H100 (Node A)",
    "GPU NVIDIA H100 (Node B)",
    "GPU NVIDIA A100 (80GB)",
    "GPU NVIDIA A100 (40GB)",
    "GPU NVIDIA RTX 4090 (Master)",
    "GPU NVIDIA RTX 4090 (Worker)",
    "GPU NVIDIA RTX 3090 Ti",
    "GPU NVIDIA A30 Tensor",
    "GPU NVIDIA RTX A6000",
    "GPU NVIDIA Tesla T4 (Node 1)",
    "GPU NVIDIA Tesla T4 (Node 2)",
    "GPU NVIDIA RTX 3080",
    "GPU NVIDIA Tesla V100",
    "GPU NVIDIA RTX A5000",
    "GPU NVIDIA RTX A4000",
    "GPU NVIDIA GTX 1080 Ti",
    "GPU NVIDIA A10 Tensor",
    "GPU NVIDIA L4 Tensor Core",
    "GPU NVIDIA L40S Tensor",
    "GPU NVIDIA RTX 4080 Super"
]

# Preset matriks waktu training realistis (menit) untuk ukuran 8x8
# H100 lebih cepat, T4 lebih lambat
PRESET_MATRIKS_8x8 = [
    [40,  70,  90,  120, 150, 180, 210, 300], # Satelit
    [60,  35,  80,  110, 140, 170, 200, 280], # Medis
    [70,  80,  45,  90,  120, 140, 180, 250], # Wajah
    [90,  100, 80,  55,  130, 160, 190, 270], # Kendaraan
    [110, 120, 100, 90,  65,  150, 180, 290], # Ritel
    [90,  100, 80,  70,  110, 50,  150, 240], # Rontgen
    [140, 150, 130, 120, 110, 100, 75,  220], # Hewan
    [170, 180, 160, 150, 130, 120, 110, 90]   # E-Commerce
]

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        try:
            dimensi = int(request.form.get('dimensi', 8))
            if dimensi < 8 or dimensi > 20:
                flash('Ukuran dimensi matriks harus antara 8x8 hingga 20x20 sesuai instruksi penugasan!', 'danger')
                return redirect(url_for('index'))
            
            jenis_optimasi = request.form.get('jenis_optimasi', 'minimasi')
            
            # Ambil nama tugas dan GPU dari input
            nama_tugas = []
            nama_gpu = []
            
            for i in range(dimensi):
                tugas_val = request.form.get(f'tugas_{i}', '').strip()
                gpu_val = request.form.get(f'gpu_{i}', '').strip()
                
                if not tugas_val:
                    tugas_val = DATASET_DEFAULT[i] if i < len(DATASET_DEFAULT) else f"Dataset Citra {i+1}"
                if not gpu_val:
                    gpu_val = GPU_DEFAULT[i] if i < len(GPU_DEFAULT) else f"GPU Unit {i+1}"
                    
                nama_tugas.append(tugas_val)
                nama_gpu.append(gpu_val)
            
            # Simpan konfigurasi ke session
            session['dimensi'] = dimensi
            session['jenis_optimasi'] = jenis_optimasi
            session['nama_tugas'] = nama_tugas
            session['nama_gpu'] = nama_gpu
            
            # Reset matriks biaya sebelumnya
            if 'matriks_biaya' in session:
                session.pop('matriks_biaya')
                
            return redirect(url_for('input_matriks'))
        except Exception as e:
            flash(f'Terjadi kesalahan saat memproses data: {str(e)}', 'danger')
            return redirect(url_for('index'))
            
    # GET: Tampilkan form inisialisasi
    return render_template('index.html', datasets=DATASET_DEFAULT, gpus=GPU_DEFAULT)

@app.route('/input-matriks', methods=['GET', 'POST'])
def input_matriks():
    dimensi = session.get('dimensi')
    jenis_optimasi = session.get('jenis_optimasi', 'minimasi')
    nama_tugas = session.get('nama_tugas')
    nama_gpu = session.get('nama_gpu')
    
    if not dimensi or not nama_tugas or not nama_gpu:
        flash('Silakan isi konfigurasi awal terlebih dahulu!', 'warning')
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        try:
            matriks_biaya = []
            for r in range(dimensi):
                baris = []
                for c in range(dimensi):
                    val = float(request.form.get(f'cell_{r}_{c}', 0))
                    if val < 0:
                        flash('Nilai beban komputasi/waktu training tidak boleh negatif!', 'danger')
                        return render_template('input_matriks.html', dimensi=dimensi, nama_tugas=nama_tugas, nama_gpu=nama_gpu, jenis_optimasi=jenis_optimasi)
                    baris.append(val)
                matriks_biaya.append(baris)
                
            session['matriks_biaya'] = matriks_biaya
            return redirect(url_for('proses'))
        except ValueError:
            flash('Pastikan semua sel matriks terisi dengan angka yang valid!', 'danger')
            
    # GET: Tampilkan grid matriks
    preset_tersedia = (dimensi == 8)
    return render_template(
        'input_matriks.html',
        dimensi=dimensi,
        nama_tugas=nama_tugas,
        nama_gpu=nama_gpu,
        jenis_optimasi=jenis_optimasi,
        preset_tersedia=preset_tersedia
    )

@app.route('/api/preset-matriks', methods=['GET'])
def get_preset_matriks():
    dimensi = session.get('dimensi', 8)
    if dimensi == 8:
        return {'status': 'success', 'matriks': PRESET_MATRIKS_8x8}
    else:
        # Generate random values yang masuk akal secara dinamis
        # GPU indeks lebih kecil diasumsikan lebih cepat (H100, A100) dibanding indeks besar (T4, GTX 1080)
        matriks_acak = []
        for r in range(dimensi):
            baris = []
            base_time = random.randint(40, 150) # Waktu dasar dataset tergantung ukuran
            for c in range(dimensi):
                # Faktor GPU: GPU pertama 0.5x - 0.8x base_time, GPU terakhir 2.0x - 3.5x base_time
                gpu_factor = 0.5 + (c / (dimensi - 1)) * 2.0 if dimensi > 1 else 1.0
                waktu = int(base_time * gpu_factor + random.randint(-10, 10))
                baris.append(max(10, waktu)) # minimal 10 menit
            matriks_acak.append(baris)
        return {'status': 'success', 'matriks': matriks_acak}

@app.route('/proses')
def proses():
    dimensi = session.get('dimensi')
    jenis_optimasi = session.get('jenis_optimasi')
    nama_tugas = session.get('nama_tugas')
    nama_gpu = session.get('nama_gpu')
    matriks_biaya = session.get('matriks_biaya')
    
    if not matriks_biaya:
        flash('Silakan isi matriks biaya terlebih dahulu!', 'warning')
        return redirect(url_for('input_matriks'))
        
    # Jalankan solver hungarian secara real-time untuk mengambil langkah-langkahnya
    solver = HungarianSolver(matriks_biaya, nama_tugas, nama_gpu, jenis_optimasi)
    hasil, langkah_langkah = solver.solve()
    
    # Simpan hasil final di session agar bisa diakses di route /hasil tanpa harus memproses ulang
    # (karena data hasil final kecil, aman dari cookie limit)
    session['hasil_final'] = hasil
    
    return render_template(
        'proses.html',
        langkah_langkah=langkah_langkah,
        dimensi=dimensi,
        nama_tugas=nama_tugas,
        nama_gpu=nama_gpu,
        jenis_optimasi=jenis_optimasi
    )

@app.route('/hasil')
def hasil():
    hasil_final = session.get('hasil_final')
    matriks_biaya = session.get('matriks_biaya')
    nama_tugas = session.get('nama_tugas')
    nama_gpu = session.get('nama_gpu')
    jenis_optimasi = session.get('jenis_optimasi')
    
    if not hasil_final or not matriks_biaya:
        flash('Lakukan proses perhitungan terlebih dahulu!', 'warning')
        return redirect(url_for('input_matriks'))
        
    return render_template(
        'hasil.html',
        hasil=hasil_final,
        matriks_biaya=matriks_biaya,
        nama_tugas=nama_tugas,
        nama_gpu=nama_gpu,
        jenis_optimasi=jenis_optimasi
    )

@app.route('/reset')
def reset():
    session.clear()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
