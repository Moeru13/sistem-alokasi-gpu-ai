document.addEventListener('DOMContentLoaded', function() {
    
    // ==========================================
    // 1. LOGIKA HALAMAN UTAMA (INDEX.HTML)
    // ==========================================
    const sliderDimensi = document.getElementById('dimensi-slider');
    const kontainerNamaInputs = document.getElementById('kontainer-nama-inputs');

    if (sliderDimensi) {
        // Pembaruan input nama saat slider digeser
        sliderDimensi.addEventListener('input', function() {
            buatInputNamaDinamis(parseInt(this.value));
        });

        // Inisialisasi input nama saat pertama kali load
        buatInputNamaDinamis(parseInt(sliderDimensi.value));
    }

    // Tombol template studi kasus
    const tombolTemplate = document.getElementById('tombol-template-studi-kasus');
    const errorContainer = document.getElementById('error-container');
    if (tombolTemplate && sliderDimensi) {
        tombolTemplate.addEventListener('click', function() {
            const datasets = window.datasetsDefault || [];
            const gpus = window.gpusDefault || [];
            const currentN = parseInt(sliderDimensi.value);

            if (errorContainer) errorContainer.innerHTML = ''; // Hapus error

            for (let i = 0; i < currentN; i++) {
                const inputTugas = document.getElementById(`tugas_input_${i}`);
                const inputGpu = document.getElementById(`gpu_input_${i}`);
                
                if (inputTugas && datasets[i]) {
                    inputTugas.value = datasets[i];
                    inputTugas.style.borderColor = ''; // Reset border
                }
                if (inputGpu && gpus[i]) {
                    inputGpu.value = gpus[i];
                    inputGpu.style.borderColor = ''; // Reset border
                }
            }
        });
    }

    // Tombol bersihkan form
    const tombolBersihkan = document.getElementById('tombol-bersihkan-form');
    if (tombolBersihkan && sliderDimensi) {
        tombolBersihkan.addEventListener('click', function() {
            const currentN = parseInt(sliderDimensi.value);

            if (errorContainer) errorContainer.innerHTML = ''; // Hapus error

            for (let i = 0; i < currentN; i++) {
                const inputTugas = document.getElementById(`tugas_input_${i}`);
                const inputGpu = document.getElementById(`gpu_input_${i}`);
                
                if (inputTugas) {
                    inputTugas.value = '';
                    inputTugas.style.borderColor = ''; // Reset border
                }
                if (inputGpu) {
                    inputGpu.value = '';
                    inputGpu.style.borderColor = ''; // Reset border
                }
            }
        });
    }

    // Validasi submit form konfigurasi
    const formKonfigurasi = document.getElementById('form-konfigurasi');
    if (formKonfigurasi && sliderDimensi) {
        formKonfigurasi.addEventListener('submit', function(event) {
            const currentN = parseInt(sliderDimensi.value);
            let formValid = true;

            for (let i = 0; i < currentN; i++) {
                const inputTugas = document.getElementById(`tugas_input_${i}`);
                const inputGpu = document.getElementById(`gpu_input_${i}`);

                if (!inputTugas || inputTugas.value.trim() === '' || !inputGpu || inputGpu.value.trim() === '') {
                    formValid = false;
                    if (inputTugas && inputTugas.value.trim() === '') {
                        inputTugas.style.borderColor = 'var(--color-danger)';
                    }
                    if (inputGpu && inputGpu.value.trim() === '') {
                        inputGpu.style.borderColor = 'var(--color-danger)';
                    }
                } else {
                    if (inputTugas) inputTugas.style.borderColor = '';
                    if (inputGpu) inputGpu.style.borderColor = '';
                }
            }

            if (!formValid) {
                event.preventDefault(); // Mencegah submit ke halaman selanjutnya
                if (errorContainer) {
                    errorContainer.innerHTML = `
                        <div class="alert alert-danger" style="background: rgba(239, 68, 68, 0.15); border: 1px solid rgba(239, 68, 68, 0.3); color: #fca5a5; margin-bottom: 1.5rem;">
                            <i class="fa-solid fa-circle-exclamation"></i>
                            <div><strong>Peringatan!</strong> Harap isi semua kolom nama Dataset Citra dan Unit GPU terlebih dahulu, atau klik tombol <strong>"Gunakan Template Studi Kasus"</strong>!</div>
                        </div>
                    `;
                    errorContainer.scrollIntoView({ behavior: 'smooth' });

                    // Peringatan otomatis hilang setelah 4 detik
                    if (window.validationTimeout) {
                        clearTimeout(window.validationTimeout);
                    }
                    window.validationTimeout = setTimeout(function() {
                        errorContainer.innerHTML = '';
                        // Kembalikan border input ke warna default
                        for (let i = 0; i < currentN; i++) {
                            const inputTugas = document.getElementById(`tugas_input_${i}`);
                            const inputGpu = document.getElementById(`gpu_input_${i}`);
                            if (inputTugas) inputTugas.style.borderColor = '';
                            if (inputGpu) inputGpu.style.borderColor = '';
                        }
                    }, 4000);
                }
            }
        });
    }

    function buatInputNamaDinamis(n) {
        if (!kontainerNamaInputs) return;
        
        // Data default yang telah di-inject dari backend ke global window object jika ada,
        // atau gunakan backup list berikut.
        const datasets = window.datasetsDefault || [
            "Dataset Citra Satelit (100GB)", "Dataset Citra Medis MRI (80GB)",
            "Dataset Citra Wajah LFW (50GB)", "Dataset Citra Kendaraan (120GB)",
            "Dataset Citra Ritel COCO (150GB)", "Dataset Citra Rontgen Thorax (70GB)",
            "Dataset Citra Hewan ImageNet (200GB)", "Dataset Citra Produk E-Commerce (90GB)",
            "Dataset Citra OCR Dokumen (60GB)", "Dataset Citra Gestur Tangan (40GB)",
            "Dataset Sidik Jari (30GB)", "Dataset Defek Fabrik (110GB)",
            "Dataset Rambu Lalu Lintas (85GB)", "Dataset Vegetasi Hutan (130GB)",
            "Dataset Kanker Histopatologi (95GB)", "Dataset Deteksi Masker (45GB)",
            "Dataset Ekspresi Wajah (55GB)", "Dataset Karakter Plat Nomor (75GB)",
            "Dataset Klasifikasi Sampah (65GB)", "Dataset Deteksi Plat Tektonik (140GB)"
        ];

        const gpus = window.gpusDefault || [
            "GPU NVIDIA H100 (Node A)", "GPU NVIDIA H100 (Node B)",
            "GPU NVIDIA A100 (80GB)", "GPU NVIDIA A100 (40GB)",
            "GPU NVIDIA RTX 4090 (Master)", "GPU NVIDIA RTX 4090 (Worker)",
            "GPU NVIDIA RTX 3090 Ti", "GPU NVIDIA A30 Tensor",
            "GPU NVIDIA RTX A6000", "GPU NVIDIA Tesla T4 (Node 1)",
            "GPU NVIDIA Tesla T4 (Node 2)", "GPU NVIDIA RTX 3080",
            "GPU NVIDIA Tesla V100", "GPU NVIDIA RTX A5000",
            "GPU NVIDIA RTX A4000", "GPU NVIDIA GTX 1080 Ti",
            "GPU NVIDIA A10 Tensor", "GPU NVIDIA L4 Tensor Core",
            "GPU NVIDIA L40S Tensor", "GPU NVIDIA RTX 4080 Super"
        ];

        // Buat struktur grid 2 kolom (kiri & kanan) secara responsif
        kontainerNamaInputs.innerHTML = `
            <div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(320px, 1fr)); gap: 2rem;">
                <div id="kolom-kiri"></div>
                <div id="kolom-kanan"></div>
            </div>
        `;
        
        const kolKiri = document.getElementById('kolom-kiri');
        const kolKanan = document.getElementById('kolom-kanan');
        
        // Buat header kolom untuk kolom kiri dan kanan
        const headerHTML = `
            <div class="flex gap-4 mb-2 font-semibold text-xs text-muted uppercase tracking-wider hidden sm:flex" style="display: flex; gap: 1rem; align-items: center;">
                <div style="width: 24px; min-width: 24px;"></div>
                <div style="flex: 1;">Dataset Citra (Tugas)</div>
                <div style="flex: 1; padding-left: 1rem;">Unit GPU</div>
            </div>
        `;
        
        kolKiri.innerHTML = headerHTML;
        kolKanan.innerHTML = headerHTML;

        const half = Math.ceil(n / 2);

        for (let i = 0; i < n; i++) {
            const targetKol = (i < half) ? kolKiri : kolKanan;
            
            const row = document.createElement('div');
            row.className = 'flex flex-col sm:flex-row gap-2 sm:gap-4 mb-3 items-center';
            row.style.display = 'flex';
            row.style.alignItems = 'center';
            row.style.marginBottom = '0.75rem';
            
            const defDataset = datasets[i] || `Dataset Citra ${i+1}`;
            const defGpu = gpus[i] || `GPU Unit ${i+1}`;
            
            // value sengaja dikosongkan agar pengguna bisa mengisi manual, 
            // tapi tombol template bisa mengisi otomatis.
            // Spacing antar dataset dan unit diatur dengan style margin-left pada kolom GPU.
            row.innerHTML = `
                <div class="w-8 text-center text-sm font-bold text-primary" style="width: 24px; min-width: 24px; color: var(--color-primary); font-weight: 700;">${i+1}</div>
                <div style="flex: 1; width: 100%;">
                    <input type="text" id="tugas_input_${i}" name="tugas_${i}" placeholder="Nama Dataset ${i+1}" value="" class="w-full" style="font-size: 0.9rem;">
                </div>
                <div style="flex: 1; width: 100%; margin-left: 1rem;">
                    <input type="text" id="gpu_input_${i}" name="gpu_${i}" placeholder="Nama GPU ${i+1}" value="" class="w-full" style="font-size: 0.9rem;">
                </div>
            `;
            targetKol.appendChild(row);
        }
    }


    // ==========================================
    // 2. LOGIKA HALAMAN INPUT MATRIKS (INPUT_MATRIKS.HTML)
    // ==========================================
    const tombolAcak = document.getElementById('tombol-acak');
    const tombolPreset = document.getElementById('tombol-preset');

    if (tombolAcak) {
        tombolAcak.addEventListener('click', function() {
            const inputs = document.querySelectorAll('.input-sel');
            inputs.forEach(input => {
                // Generate acak nilai waktu training (menit) antara 15 sampai 350
                // Kita beri bobot agar bervariasi
                const randomVal = Math.floor(Math.random() * 280) + 20;
                input.value = randomVal;
                
                // Tambahkan efek kilau/highlight sebentar saat diacak
                input.style.backgroundColor = 'rgba(6, 182, 212, 0.15)';
                setTimeout(() => {
                    input.style.backgroundColor = '';
                }, 500);
            });
        });
    }

    if (tombolPreset) {
        tombolPreset.addEventListener('click', function() {
            fetch('/api/preset-matriks')
                .then(response => response.json())
                .then(data => {
                    if (data.status === 'success') {
                        const matriks = data.matriks;
                        matriks.forEach((baris, r) => {
                            baris.forEach((nilai, c) => {
                                const input = document.getElementById(`cell_${r}_${c}`);
                                if (input) {
                                    input.value = nilai;
                                    input.style.backgroundColor = 'rgba(16, 185, 129, 0.15)';
                                    setTimeout(() => {
                                        input.style.backgroundColor = '';
                                    }, 600);
                                }
                            });
                        });
                    }
                })
                .catch(err => {
                    console.error("Gagal memuat preset:", err);
                    alert("Gagal memuat preset matriks.");
                });
        });
    }

    // Tombol hapus matriks (set 0)
    const tombolHapusMatriks = document.getElementById('tombol-hapus-matriks');
    if (tombolHapusMatriks) {
        tombolHapusMatriks.addEventListener('click', function() {
            const inputs = document.querySelectorAll('.input-sel');
            inputs.forEach(input => {
                input.value = 0;
                input.style.backgroundColor = 'rgba(239, 68, 68, 0.15)';
                setTimeout(() => {
                    input.style.backgroundColor = '';
                }, 500);
            });
        });
    }


    // ==========================================
    // 3. LOGIKA VISUALISASI LANGKAH (PROSES.HTML)
    // ==========================================
    const containerLangkah = document.querySelectorAll('.langkah-slide');
    const btnPrev = document.getElementById('btn-prev');
    const btnNext = document.getElementById('btn-next');
    const btnPlay = document.getElementById('btn-play');
    const textIndikator = document.getElementById('teks-langkah');
    const progressFill = document.getElementById('proses-progress-bar');
    
    if (containerLangkah.length > 0) {
        let indeksLangkahSekarang = 0;
        const totalLangkah = containerLangkah.length;
        let intervalPutar = null;
        let sedangPutar = false;

        function updateTampilanLangkah() {
            containerLangkah.forEach((slide, idx) => {
                if (idx === indeksLangkahSekarang) {
                    slide.style.display = 'block';
                    // Trigger reflow untuk animasi fade-in
                    slide.style.opacity = '0';
                    setTimeout(() => {
                        slide.style.opacity = '1';
                        slide.style.transition = 'opacity 0.4s ease-in-out';
                    }, 50);
                } else {
                    slide.style.display = 'none';
                }
            });

            // Update indikator teks
            if (textIndikator) {
                textIndikator.textContent = `Langkah ${indeksLangkahSekarang + 1} dari ${totalLangkah}`;
            }

            // Update progress bar
            if (progressFill) {
                const progressPersen = ((indeksLangkahSekarang + 1) / totalLangkah) * 100;
                progressFill.style.width = `${progressPersen}%`;
            }

            // Enable/disable tombol navigasi
            if (btnPrev) btnPrev.disabled = (indeksLangkahSekarang === 0);
            if (btnNext) {
                if (indeksLangkahSekarang === totalLangkah - 1) {
                    btnNext.innerHTML = '<i class="fa-solid fa-check"></i>';
                    btnNext.title = 'Lihat Hasil Akhir';
                } else {
                    btnNext.innerHTML = '<i class="fa-solid fa-chevron-right"></i>';
                    btnNext.title = 'Langkah Berikutnya';
                }
            }
        }

        // Jalankan update pertama kali
        updateTampilanLangkah();

        // Event Tombol Sebelum
        if (btnPrev) {
            btnPrev.addEventListener('click', function() {
                if (indeksLangkahSekarang > 0) {
                    indeksLangkahSekarang--;
                    updateTampilanLangkah();
                    hentikanPutarOtomatis();
                }
            });
        }

        // Event Tombol Sesudah
        if (btnNext) {
            btnNext.addEventListener('click', function() {
                if (indeksLangkahSekarang < totalLangkah - 1) {
                    indeksLangkahSekarang++;
                    updateTampilanLangkah();
                } else {
                    // Jika di langkah akhir, redirect ke halaman hasil
                    hentikanPutarOtomatis();
                    const targetUrl = btnNext.getAttribute('data-url') || '/hasil';
                    window.location.href = targetUrl;
                }
            });
        }

        // Logika Putar Otomatis (Auto-play)
        if (btnPlay) {
            btnPlay.addEventListener('click', function() {
                if (sedangPutar) {
                    hentikanPutarOtomatis();
                } else {
                    mulaiPutarOtomatis();
                }
            });
        }

        function mulaiPutarOtomatis() {
            sedangPutar = true;
            btnPlay.innerHTML = '<i class="fas fa-pause"></i>';
            btnPlay.classList.add('tombol-primer');
            btnPlay.classList.remove('tombol-sekunder');
            
            intervalPutar = setInterval(function() {
                if (indeksLangkahSekarang < totalLangkah - 1) {
                    indeksLangkahSekarang++;
                    updateTampilanLangkah();
                } else {
                    hentikanPutarOtomatis();
                }
            }, 3000); // Putar otomatis setiap 3 detik
        }

        function hentikanPutarOtomatis() {
            sedangPutar = false;
            if (intervalPutar) {
                clearInterval(intervalPutar);
                intervalPutar = null;
            }
            if (btnPlay) {
                btnPlay.innerHTML = '<i class="fas fa-play"></i>';
                btnPlay.classList.remove('tombol-primer');
                btnPlay.classList.add('tombol-sekunder');
            }
        }
    }

    // Logika Toggle Highlight di Halaman Hasil (menggunakan Checkbox baru)
    const checkboxSorotan = document.getElementById('checkbox-sorotan');
    if (checkboxSorotan) {
        checkboxSorotan.addEventListener('change', function() {
            const highlightAktif = this.checked;
            
            // Cari semua sel yang dialokasikan di tabel matriks asli
            const cells = document.querySelectorAll('.tabel-matriks td.sel-alokasi, .tabel-matriks td.sel-alokasi-nonaktif');
            
            cells.forEach(cell => {
                if (highlightAktif) {
                    cell.classList.add('sel-alokasi');
                    cell.classList.remove('sel-alokasi-nonaktif');
                } else {
                    cell.classList.remove('sel-alokasi');
                    cell.classList.add('sel-alokasi-nonaktif');
                }
            });
        });
    }
});
