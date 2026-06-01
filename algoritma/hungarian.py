import copy

class HungarianSolver:
    def __init__(self, matriks_biaya, nama_tugas, nama_gpu, jenis_optimasi='minimasi'):
        """
        matriks_biaya: List[List[float/int]] - matriks asli
        nama_tugas: List[str] - nama tugas AI
        nama_gpu: List[str] - nama GPU
        jenis_optimasi: str - 'minimasi' atau 'maksimasi'
        """
        self.matriks_asli = copy.deepcopy(matriks_biaya)
        self.nama_tugas = nama_tugas
        self.nama_gpu = nama_gpu
        self.jenis_optimasi = jenis_optimasi.lower()
        self.n = len(matriks_biaya)
        
        # Salinan matriks yang akan dimodifikasi selama proses
        self.matriks = copy.deepcopy(matriks_biaya)
        self.langkah_langkah = []

    def solve(self):
        """
        Menyelesaikan masalah penugasan dan merekam setiap langkah.
        """
        # Langkah 1: Matriks Awal
        self.langkah_langkah.append({
            'langkah': 1,
            'judul': 'Matriks Awal',
            'deskripsi': f'Matriks awal beban komputasi (waktu training dalam menit) untuk alokasi dataset ke GPU. Jenis optimasi yang dipilih adalah <strong>{self.jenis_optimasi.upper()}</strong>.',
            'matriks': copy.deepcopy(self.matriks_asli),
            'jenis': 'awal'
        })

        # Jika maksimasi, ubah matriks menjadi masalah minimasi
        if self.jenis_optimasi == 'maksimasi':
            # Cari nilai maksimum di seluruh matriks
            max_val = max(max(baris) for baris in self.matriks)
            for i in range(self.n):
                for j in range(self.n):
                    self.matriks[i][j] = max_val - self.matriks[i][j]
            
            self.langkah_langkah.append({
                'langkah': len(self.langkah_langkah) + 1,
                'judul': 'Konversi Maksimasi ke Minimasi',
                'deskripsi': f'Untuk masalah maksimasi, kita mencari nilai terbesar dalam matriks ({max_val}) dan mengurangkan setiap elemen matriks dari nilai terbesar tersebut agar dapat diselesaikan dengan algoritma Hungarian standar.',
                'matriks': copy.deepcopy(self.matriks),
                'jenis': 'konversi_maksimasi',
                'max_val': max_val
            })

        # Langkah 2: Reduksi Baris
        baris_min = []
        for i in range(self.n):
            val_min = min(self.matriks[i])
            baris_min.append(val_min)
            for j in range(self.n):
                self.matriks[i][j] -= val_min

        self.langkah_langkah.append({
            'langkah': len(self.langkah_langkah) + 1,
            'judul': 'Reduksi Baris',
            'deskripsi': 'Mengurangi setiap elemen pada setiap baris dengan nilai terkecil pada baris tersebut. Hal ini memastikan terdapat minimal satu nilai nol di setiap baris.',
            'matriks': copy.deepcopy(self.matriks),
            'nilai_pengurang': baris_min,
            'arah_reduksi': 'baris',
            'jenis': 'reduksi'
        })

        # Langkah 3: Reduksi Kolom
        kolom_min = []
        for j in range(self.n):
            val_min = min(self.matriks[i][j] for i in range(self.n))
            kolom_min.append(val_min)
            for i in range(self.n):
                self.matriks[i][j] -= val_min

        self.langkah_langkah.append({
            'langkah': len(self.langkah_langkah) + 1,
            'judul': 'Reduksi Kolom',
            'deskripsi': 'Mengurangi setiap elemen pada setiap kolom dengan nilai terkecil pada kolom tersebut. Hal ini memastikan terdapat minimal satu nilai nol di setiap kolom.',
            'matriks': copy.deepcopy(self.matriks),
            'nilai_pengurang': kolom_min,
            'arah_reduksi': 'kolom',
            'jenis': 'reduksi'
        })

        # Ulangi penutupan garis dan pergeseran elemen hingga jumlah garis = N
        iterasi = 1
        while True:
            # Cari matching maksimum pada elemen 0
            matching, garis_baris, garis_kolom = self._cari_garis_penutup_minimum()
            jumlah_garis = len(garis_baris) + len(garis_kolom)

            self.langkah_langkah.append({
                'langkah': len(self.langkah_langkah) + 1,
                'judul': f'Penarikan Garis Penutup Nol (Iterasi {iterasi})',
                'deskripsi': f'Menarik garis seminimal mungkin untuk menutup seluruh angka nol dalam matriks. Ditemukan sebanyak <strong>{jumlah_garis} garis</strong> (Target: {self.n} garis). Karena jumlah garis {jumlah_garis} {"sama dengan" if jumlah_garis == self.n else "kurang dari"} dimensi matriks ({self.n}), maka matriks ini {"sudah" if jumlah_garis == self.n else "BELUM"} optimal.',
                'matriks': copy.deepcopy(self.matriks),
                'garis_baris': list(garis_baris),
                'garis_kolom': list(garis_kolom),
                'jumlah_garis': jumlah_garis,
                'jenis': 'garis'
            })

            if jumlah_garis == self.n:
                break

            # Jika belum optimal, lakukan pergeseran matriks (Langkah 5)
            self.matriks, k = self._geser_elemen_matriks(garis_baris, garis_kolom)
            
            self.langkah_langkah.append({
                'langkah': len(self.langkah_langkah) + 1,
                'judul': f'Pergeseran Nilai Matriks (Iterasi {iterasi})',
                'deskripsi': f'Mengidentifikasi nilai terkecil yang tidak tertutup oleh garis, yaitu <strong>k = {k}</strong>. Kemudian: <br>'
                             f'1. Mengurangkan semua elemen yang tidak tertutup garis dengan {k}. <br>'
                             f'2. Menambahkan semua elemen di persimpangan dua garis dengan {k}.',
                'matriks': copy.deepcopy(self.matriks),
                'nilai_geser': k,
                'jenis': 'pergeseran'
            })
            
            iterasi += 1

        # Langkah Terakhir: Alokasi Optimal
        alokasi = self._tentukan_alokasi_final(matching)
        total_biaya = sum(self.matriks_asli[r][c] for r, c in alokasi)
        
        # Urutkan alokasi berdasarkan baris (tugas)
        alokasi_urut = sorted(alokasi, key=lambda x: x[0])
        
        detail_alokasi = []
        for r, c in alokasi_urut:
            detail_alokasi.append({
                'tugas_idx': r,
                'gpu_idx': c,
                'tugas_nama': self.nama_tugas[r],
                'gpu_nama': self.nama_gpu[c],
                'biaya': self.matriks_asli[r][c]
            })

        self.langkah_langkah.append({
            'langkah': len(self.langkah_langkah) + 1,
            'judul': 'Alokasi Optimal Final',
            'deskripsi': 'Menentukan pasangan tugas AI dan GPU berdasarkan posisi angka nol yang terpilih secara unik. Setiap tugas harus dipasangkan ke tepat satu GPU.',
            'matriks': copy.deepcopy(self.matriks),
            'sel_terpilih': alokasi_urut,
            'jenis': 'final',
            'hasil': {
                'detail': detail_alokasi,
                'total_biaya': total_biaya,
                'jenis_optimasi': self.jenis_optimasi
            }
        })

        return self.langkah_langkah[-1]['hasil'], self.langkah_langkah

    def _cari_garis_penutup_minimum(self):
        """
        Mencari jumlah garis minimum untuk menutup semua nol menggunakan Konig's Theorem.
        Mengembalikan:
            matching: dict {baris: kolom} - pencocokan maksimum angka 0
            garis_baris: set - indeks baris yang ditutupi garis
            garis_kolom: set - indeks kolom yang ditutupi garis
        """
        # Representasi graf bipartit: baris ke kolom yang bernilai 0
        graf = {i: [] for i in range(self.n)}
        for r in range(self.n):
            for c in range(self.n):
                if self.matriks[r][c] == 0:
                    graf[r].append(c)

        # Mencari maximum bipartite matching menggunakan DFS (Hopcroft-Karp sederhana)
        matching = {}
        def dfs(u, visited):
            for v in graf[u]:
                if v not in visited:
                    visited.add(v)
                    if v not in matching or dfs(matching[v], visited):
                        matching[v] = u
                        return True
            return False

        # Inisialisasi matching
        for i in range(self.n):
            dfs(i, set())

        # Balik matching menjadi {baris: kolom}
        matching_baris = {u: v for v, u in matching.items()}

        # Cari vertex cover menggunakan Konig's Theorem
        # 1. Tandai semua baris yang tidak memiliki pasangan matching
        baris_ditandai = set(range(self.n)) - set(matching_baris.keys())
        kolom_ditandai = set()

        antrean = list(baris_ditandai)
        while antrean:
            u = antrean.pop(0)
            # Cari semua kolom yang terhubung dengan u melalui sel 0
            for v in graf[u]:
                if v not in kolom_ditandai:
                    kolom_ditandai.add(v)
                    # Jika kolom v sudah memiliki matching, tandai baris pasangannya dan masukkan ke antrean
                    if v in matching:
                        baris_pasangan = matching[v]
                        if baris_pasangan not in baris_ditandai:
                            baris_ditandai.add(baris_pasangan)
                            antrean.append(baris_pasangan)

        # Garis penutup adalah:
        # - Semua baris yang TIDAK ditandai
        # - Semua kolom yang DITANDAI
        garis_baris = set(range(self.n)) - baris_ditandai
        garis_kolom = kolom_ditandai

        return matching_baris, garis_baris, garis_kolom

    def _geser_elemen_matriks(self, garis_baris, garis_kolom):
        """
        Menyesuaikan elemen matriks menggunakan nilai tidak tertutup minimum (k).
        """
        # Cari nilai minimum dari elemen yang tidak tertutup garis
        uncovered_values = []
        for r in range(self.n):
            if r not in garis_baris:
                for c in range(self.n):
                    if c not in garis_kolom:
                        uncovered_values.append(self.matriks[r][c])

        k = min(uncovered_values) if uncovered_values else 0

        # Lakukan pergeseran
        matriks_baru = copy.deepcopy(self.matriks)
        for r in range(self.n):
            for c in range(self.n):
                in_row = r in garis_baris
                in_col = c in garis_kolom
                
                if not in_row and not in_col:
                    # Tidak tertutup garis -> kurangkan dengan k
                    matriks_baru[r][c] -= k
                elif in_row and in_col:
                    # Persimpangan dua garis -> tambahkan dengan k
                    matriks_baru[r][c] += k

        return matriks_baru, k

    def _tentukan_alokasi_final(self, matching_maksimum):
        """
        Mencari alokasi final yang unik dari sel bernilai 0.
        Jika matching_maksimum sudah mencakup semua baris, kita bisa langsung menggunakannya.
        """
        alokasi = []
        for r, c in matching_maksimum.items():
            alokasi.append((r, c))
            
        # Jika matching tidak lengkap (meskipun secara teori pada langkah akhir pasti lengkap N),
        # kita lakukan pencarian greedy tambahan untuk memastikan kelengkapan.
        if len(alokasi) < self.n:
            used_rows = set(r for r, c in alokasi)
            used_cols = set(c for r, c in alokasi)
            for r in range(self.n):
                if r not in used_rows:
                    for c in range(self.n):
                        if c not in used_cols and self.matriks[r][c] == 0:
                            alokasi.append((r, c))
                            used_rows.add(r)
                            used_cols.add(c)
                            break
                            
        return alokasi
