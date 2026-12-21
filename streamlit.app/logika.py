"""logika.py - Class dan fungsi inti TeamSpace (KontribusiKu).

Konsep DDP: Class, Inheritance, Dictionary, List, Perulangan,
Percabangan, Rekursif (subtugas bertingkat), Modul.
"""
from datetime import date

# Dictionary: bobot per tingkat kesulitan
BOBOT_KESULITAN = {"Mudah": 1, "Sedang": 2, "Sulit": 3}
STATUS_VALID = ["belum", "proses", "selesai", "terlambat"]


# ---------------------------------------------------------------- CLASS
class Anggota:
    def __init__(self, nama):
        self.nama = nama

    def __str__(self):
        return self.nama


class Tugas:
    """Tugas dasar. Subclass mengubah pengali bobot dan penalti."""
    jenis = "Tugas"
    pengali_bobot = 1.0
    penalti_terlambat = 0.20  # potongan skor bila selesai lewat tenggat

    def __init__(self, nama, kesulitan, deadline, penanggung_jawab):
        self.nama = nama
        self.kesulitan = kesulitan
        self.deadline = deadline
        self.penanggung_jawab = penanggung_jawab
        self.status = "belum"
        self.tanggal_selesai = None
        self.subtugas = []  # List of Tugas (bertingkat)

    def bobot_sendiri(self):
        return BOBOT_KESULITAN[self.kesulitan] * self.pengali_bobot

    def skor_sendiri(self):
        """Skor kontribusi tugas ini saja (0 bila belum selesai)."""
        if self.status != "selesai":
            return 0.0
        skor = self.bobot_sendiri()
        if self.tanggal_selesai and self.tanggal_selesai > self.deadline:
            skor = skor * (1 - self.penalti_terlambat)
        return skor

    # --- rekursif: jumlahkan tugas + seluruh subtugasnya
    def bobot_total(self):
        total = self.bobot_sendiri()
        for sub in self.subtugas:
            total += sub.bobot_total()
        return total

    def bobot_selesai(self):
        total = self.bobot_sendiri() if self.status == "selesai" else 0.0
        for sub in self.subtugas:
            total += sub.bobot_selesai()
        return total

    def jumlah_tugas(self):
        return 1 + sum(sub.jumlah_tugas() for sub in self.subtugas)


class TugasRevisi(Tugas):
    """Revisi: bobot lebih ringan, penalti lebih ringan."""
    jenis = "Revisi"
    pengali_bobot = 0.5
    penalti_terlambat = 0.10


class TugasPresentasi(Tugas):
    """Presentasi: bobot lebih besar, penalti lebih berat."""
    jenis = "Presentasi"
    pengali_bobot = 1.5
    penalti_terlambat = 0.30


# Dictionary: jenis -> class
JENIS_TUGAS = {"Tugas": Tugas, "Revisi": TugasRevisi, "Presentasi": TugasPresentasi}


class Proyek:
    def __init__(self, nama="Proyek PjBL"):
        self.nama = nama
        self.anggota = []  # List of Anggota
        self.tugas = []    # List of Tugas

    def nama_anggota(self):
        return [a.nama for a in self.anggota]


# ------------------------------------------------------------- FUNGSI
def buat_tugas(jenis, nama, kesulitan, deadline, penanggung_jawab):
    return JENIS_TUGAS[jenis](nama, kesulitan, deadline, penanggung_jawab)


def semua_tugas(daftar_tugas):
    """Ratakan tugas + subtugas (rekursif)."""
    hasil = []
    for t in daftar_tugas:
        hasil.append(t)
        hasil.extend(semua_tugas(t.subtugas))
    return hasil


def update_status_tugas(tugas, status_baru, hari_ini=None):
    """Ubah status tugas dengan validasi. Mengembalikan (berhasil, pesan)."""
    hari_ini = hari_ini or date.today()
    if status_baru not in STATUS_VALID:
        return False, "Status tidak valid."
    if tugas.status == "selesai" and status_baru == "selesai":
        return False, "Tugas sudah selesai."
    if status_baru == "selesai":
        tugas.status = "selesai"
        tugas.tanggal_selesai = hari_ini
        if hari_ini > tugas.deadline:
            return True, "Ditandai selesai (terlambat, skor terkena penalti)."
        return True, "Ditandai selesai tepat waktu."
    tugas.status = status_baru
    tugas.tanggal_selesai = None
    return True, f"Status diubah menjadi '{status_baru}'."


def cek_tugas_otomatis(daftar_tugas, hari_ini=None):
    """Tandai 'terlambat' untuk tugas yang belum selesai dan lewat tenggat."""
    hari_ini = hari_ini or date.today()
    jumlah = 0
    for t in semua_tugas(daftar_tugas):
        if t.status in ("belum", "proses") and t.deadline < hari_ini:
            t.status = "terlambat"
            jumlah += 1
    return jumlah


def _kumpulkan_skor(tugas, skor, ditugaskan):
    """Rekursif: tambahkan skor tiap tugas/subtugas ke penanggung jawabnya."""
    pj = tugas.penanggung_jawab
    skor[pj] = skor.get(pj, 0.0) + tugas.skor_sendiri()
    ditugaskan[pj] = ditugaskan.get(pj, 0.0) + tugas.bobot_sendiri()
    for sub in tugas.subtugas:
        _kumpulkan_skor(sub, skor, ditugaskan)


def hitung_kontribusi(daftar_tugas, daftar_anggota):
    """Dictionary: nama -> {skor, bobot_ditugaskan, persen}.

    persen = skor anggota / total skor seluruh anggota * 100
    (skor sudah memuat penalti keterlambatan).
    """
    skor, ditugaskan = {}, {}
    for nama in daftar_anggota:  # pastikan semua anggota ada
        skor[nama] = 0.0
        ditugaskan[nama] = 0.0
    for t in daftar_tugas:
        _kumpulkan_skor(t, skor, ditugaskan)

    total = sum(skor.get(n, 0.0) for n in daftar_anggota)
    hasil = {}
    for nama in daftar_anggota:
        persen = (skor[nama] / total * 100) if total > 0 else 0.0
        hasil[nama] = {
            "skor": round(skor[nama], 2),
            "bobot_ditugaskan": round(ditugaskan[nama], 2),
            "persen": round(persen, 1),
        }
    return hasil


def cek_kontribusi_rendah(kontribusi, batas_relatif=0.5):
    """Anggota dengan persen < batas_relatif x porsi adil (100/n).

    Mengembalikan list (nama, persen, batas). Kosong bila belum ada skor.
    """
    n = len(kontribusi)
    if n == 0 or sum(v["skor"] for v in kontribusi.values()) == 0:
        return []
    batas = (100 / n) * batas_relatif
    peringatan = []
    for nama, data in kontribusi.items():
        if data["persen"] < batas:
            peringatan.append((nama, data["persen"], round(batas, 1)))
    return peringatan


def hitung_progres_kelompok(daftar_tugas):
    """Ringkasan progres: jumlah per status dan persen bobot selesai."""
    per_status = {s: 0 for s in STATUS_VALID}
    for t in semua_tugas(daftar_tugas):
        per_status[t.status] += 1
    total_bobot = sum(t.bobot_total() for t in daftar_tugas)
    bobot_selesai = sum(t.bobot_selesai() for t in daftar_tugas)
    persen = (bobot_selesai / total_bobot * 100) if total_bobot > 0 else 0.0
    return {
        "total_tugas": sum(per_status.values()),
        "per_status": per_status,
        "persen_selesai": round(persen, 1),
    }


def filter_tugas_tenggat(daftar_tugas, batas_hari=3, hari_ini=None):
    """Tugas belum selesai yang tenggatnya dalam `batas_hari` ke depan."""
    hari_ini = hari_ini or date.today()
    hasil = []
    for t in semua_tugas(daftar_tugas):
        sisa = (t.deadline - hari_ini).days
        if t.status != "selesai" and 0 <= sisa <= batas_hari:
            hasil.append((t, sisa))
    hasil.sort(key=lambda x: x[1])
    return hasil


def data_contoh():
    """Proyek contoh untuk demo."""
    from datetime import timedelta
    h = date.today()
    p = Proyek("Proyek Akhir DDP")
    for n in ["Adam", "Nanda", "Ammar", "Khezia"]:
        p.anggota.append(Anggota(n))
    t1 = buat_tugas("Tugas", "Analisis kebutuhan", "Sedang", h - timedelta(days=5), "Adam")
    update_status_tugas(t1, "selesai", h - timedelta(days=6))
    t2 = buat_tugas("Tugas", "Menulis logika.py", "Sulit", h - timedelta(days=1), "Nanda")
    update_status_tugas(t2, "selesai", h)  # telat -> penalti
    t3 = buat_tugas("Tugas", "Antarmuka Streamlit", "Sulit", h + timedelta(days=2), "Ammar")
    t3.status = "proses"
    sub = buat_tugas("Tugas", "Halaman dashboard", "Sedang", h + timedelta(days=1), "Ammar")
    t3.subtugas.append(sub)
    t4 = buat_tugas("Revisi", "Revisi proposal", "Mudah", h + timedelta(days=3), "Khezia")
    t5 = buat_tugas("Presentasi", "Presentasi akhir", "Sedang", h + timedelta(days=10), "Khezia")
    p.tugas.extend([t1, t2, t3, t4, t5])
    return p
