"""app.py - Antarmuka Streamlit TeamSpace (KontribusiKu) + latar Empat Sekawan."""
import base64
from datetime import date

import pandas as pd
import streamlit as st

import logika as lg

st.set_page_config(page_title="TeamSpace", page_icon="🧭", layout="wide")

# ------------------------------------------------------------ latar belakang
# 1. Gambar kecil (SVG) yang nanti diulang memenuhi layar
GAMBAR = """
<svg xmlns="http://www.w3.org/2000/svg" width="420" height="300" font-family="monospace" font-weight="bold">
  <g transform="rotate(-12 210 150)">
    <text x="30" y="80" font-size="34" fill="#00e5ff">EMPAT SEKAWAN</text>
    <text x="90" y="220" font-size="34" fill="#ffd000">EMPAT SEKAWAN</text>
  </g>
  <text x="330" y="60" font-size="44" fill="#7cff5c">&lt;/&gt;</text>
  <text x="30" y="170" font-size="44" fill="#ff7a1a">{ }</text>
  <text x="300" y="170" font-size="28" fill="#b388ff">1010</text>
  <text x="40" y="280" font-size="28" fill="#b388ff">#!@</text>
  <text x="330" y="280" font-size="40" fill="#00e5ff">( )</text>
</svg>
"""


def pasang_latar():
    # 2. Ubah gambar menjadi teks supaya bisa dibaca CSS
    kode = base64.b64encode(GAMBAR.encode()).decode()

    # 3. Pasang ke halaman dengan CSS
    st.markdown(f"""
<style>
/* Lapisan atas: gambar. Lapisan bawah: 4 warna di 4 sudut (4 anggota) */
.stApp {{
  background-color: #0b1020;
  background-image:
    url("data:image/svg+xml;base64,{kode}"),
    radial-gradient(circle at top left, #0066ff, transparent 50%),
    radial-gradient(circle at top right, #8a2be2, transparent 50%),
    radial-gradient(circle at bottom left, #00a86b, transparent 50%),
    radial-gradient(circle at bottom right, #ff6a00, transparent 50%);
  background-attachment: fixed;
}}
[data-testid="stHeader"] {{ background: transparent; }}

/* Kotak isi dibuat gelap supaya tulisan tetap terbaca */
[data-testid="stMainBlockContainer"] {{
  background: #111a30;
  border: 3px solid #00e5ff;
  border-radius: 16px;
  margin-top: 3.5rem;
  margin-bottom: 3rem;
  padding: 2rem;
  width: 75%;
}}

/* Spanduk nama kelompok */
[data-testid="stMainBlockContainer"]::before {{
  content: "EMPAT SEKAWAN";
  display: block;
  text-align: center;
  font-size: 2rem;
  font-weight: 800;
  color: white;
  padding: 0.6rem;
  border-radius: 10px;
  background: linear-gradient(90deg, #0066ff, #8a2be2, #00a86b, #ff6a00);
}}
</style>
""", unsafe_allow_html=True)


pasang_latar()  # pasang latar Empat Sekawan di setiap rerun

# ---------------------------------------------------------- session state
if "proyek" not in st.session_state:
    st.session_state.proyek = lg.Proyek()
proyek = st.session_state.proyek

if "menu_aktif" not in st.session_state:
    st.session_state.menu_aktif = "Dashboard"

if "buka_subtugas" not in st.session_state:
    st.session_state.buka_subtugas = False

lg.cek_tugas_otomatis(proyek.tugas)  # tandai terlambat otomatis

STATUS_LABEL = {
    "belum": "⚪ Belum",
    "proses": "🟡 Proses",
    "selesai": "🟢 Selesai",
    "terlambat": "🔴 Terlambat",
}

MENU_LIST = ["Dashboard", "Anggota", "Tugas", "Ubah Status"]


def tampilkan_flash():
    """Menampilkan pesan notifikasi sementara (sukses/error) setelah rerun."""
    if "flash" in st.session_state:
        ok, pesan = st.session_state.pop("flash")
        (st.success if ok else st.error)(pesan)


def baris_tugas(t, level=0):
    return {
        "Tugas": ("   └ " * level) + t.nama,
        "Jenis": t.jenis,
        "Kesulitan": t.kesulitan,
        "Bobot": t.bobot_sendiri(),
        "Deadline": t.deadline,
        "PJ": t.penanggung_jawab,
        "Status": STATUS_LABEL[t.status],
    }


def tabel_tugas(daftar, level=0):
    baris = []
    for t in daftar:
        baris.append(baris_tugas(t, level))
        baris.extend(tabel_tugas(t.subtugas, level + 1))  # rekursif
    return baris


def render_dashboard_kontribusi(kontribusi, peringatan):
    """Tampilkan persentase kontribusi, grafik, dan peringatan."""
    if not kontribusi:
        st.info("Belum ada anggota.")
        return
    df = pd.DataFrame(kontribusi).T
    df.columns = ["Skor", "Bobot Ditugaskan", "Kontribusi (%)"]
    c1, c2 = st.columns([1, 1])
    c1.dataframe(df, use_container_width=True)
    c2.bar_chart(df["Kontribusi (%)"])
    if peringatan:
        for nama, persen, batas in peringatan:
            st.warning(
                f"⚠️ **{nama}** baru berkontribusi {persen}% "
                f"(di bawah batas minimal {batas}%)."
            )
    elif df["Skor"].sum() > 0:
        st.success("✅ Semua anggota berada di atas batas kontribusi minimal.")


# ----------------------------------------------------------------- sidebar
with st.sidebar:
    st.title("🧭 TeamSpace")
    st.caption("Ruang kerja digital kelompok PBL yang efisien dan transparan")
    proyek.nama = st.text_input("Nama proyek", proyek.nama)
    batas_relatif = (
        st.slider(
            "Batas kontribusi minimal (% dari porsi adil)",
            10,
            100,
            50,
            5,
            help="Porsi adil = 100% / jumlah anggota.",
        )
        / 100
    )
    batas_hari = st.slider("Peringatan tenggat (hari)", 1, 14, 3)

    st.divider()
    if st.button("📥 Muat data contoh", use_container_width=True):
        st.session_state.proyek = lg.data_contoh()
        st.session_state.flash = (True, "Data contoh berhasil dimuat.")
        st.rerun()
    if st.button("🗑️ Reset semua data", use_container_width=True):
        st.session_state.proyek = lg.Proyek()
        st.session_state.flash = (True, "Semua data proyek berhasil direset.")
        st.rerun()

st.title(f"📊 {proyek.nama}")
tampilkan_flash()

# Navigasi pakai st.radio horizontal agar posisi tab tidak reset saat st.rerun()
menu = st.radio(
    "Navigasi",
    MENU_LIST,
    key="menu_aktif",
    horizontal=True,
    label_visibility="collapsed",
)
st.divider()

nama_anggota = proyek.nama_anggota()

# --------------------------------------------------------------- dashboard
if menu == "Dashboard":
    progres = lg.hitung_progres_kelompok(proyek.tugas)
    m = st.columns(5)
    m[0].metric("Total tugas", progres["total_tugas"])
    for kolom, status in zip(m[1:], lg.STATUS_VALID):
        kolom.metric(STATUS_LABEL[status], progres["per_status"][status])
    st.progress(
        min(progres["persen_selesai"] / 100, 1.0),
        text=f"Progres kelompok (berbobot): {progres['persen_selesai']}%",
    )

    st.subheader("Kontribusi anggota")
    kontribusi = lg.hitung_kontribusi(proyek.tugas, nama_anggota)
    peringatan = lg.cek_kontribusi_rendah(kontribusi, batas_relatif)
    render_dashboard_kontribusi(kontribusi, peringatan)
    st.caption(
        "Skor = bobot tugas selesai dikurangi penalti jika selesai "
        "lewat tenggat. Revisi berbobot 0,5×, Presentasi 1,5×."
    )

    if kontribusi:
        df_unduh = pd.DataFrame(kontribusi).T.reset_index()
        df_unduh.columns = ["Anggota", "Skor", "Bobot Ditugaskan", "Kontribusi (%)"]
        st.download_button(
            label="📄 Unduh Rekap Kontribusi (CSV)",
            data=df_unduh.to_csv(index=False).encode("utf-8"),
            file_name="rekap_kontribusi_teamspace.csv",
            mime="text/csv",
        )

    st.subheader(f"⏰ Tenggat ≤ {batas_hari} hari")
    mendekati = lg.filter_tugas_tenggat(proyek.tugas, batas_hari)
    if mendekati:
        for t, sisa in mendekati:
            kata = "hari ini" if sisa == 0 else f"{sisa} hari lagi"
            st.write(f"- **{t.nama}** ({t.penanggung_jawab}) — {kata}")
    else:
        st.write("Tidak ada tugas yang mendekati tenggat.")

# ----------------------------------------------------------------- anggota
elif menu == "Anggota":
    with st.form("form_anggota", clear_on_submit=True):
        nama = st.text_input("Nama anggota")
        if st.form_submit_button("Tambah anggota"):
            nama = nama.strip()
            if not nama:
                st.error("Nama tidak boleh kosong.")
            elif nama in nama_anggota:
                st.error("Nama sudah terdaftar.")
            else:
                proyek.anggota.append(lg.Anggota(nama))
                st.session_state.flash = (
                    True,
                    f"Anggota '{nama}' berhasil ditambahkan.",
                )
                st.rerun()

    if proyek.anggota:
        daftar_semua = lg.semua_tugas(proyek.tugas)
        data_anggota = []
        for a in proyek.anggota:
            tugas_a = [t for t in daftar_semua if t.penanggung_jawab == a.nama]
            selesai_a = sum(1 for t in tugas_a if t.status == "selesai")
            data_anggota.append(
                {
                    "Nama Anggota": a.nama,
                    "Total Tugas": len(tugas_a),
                    "Tugas Selesai": selesai_a,
                }
            )
        st.subheader("Daftar & Beban Kerja Anggota")
        st.dataframe(
            pd.DataFrame(data_anggota), use_container_width=True, hide_index=True
        )
    else:
        st.info("Belum ada anggota. Tambahkan dulu sebelum membuat tugas.")

# ------------------------------------------------------------------- tugas
elif menu == "Tugas":
    if not nama_anggota:
        st.warning("Tambahkan anggota terlebih dahulu.")
    else:
        with st.form("form_tugas", clear_on_submit=True):
            c = st.columns(2)
            nama_t = c[0].text_input("Nama tugas")
            jenis = c[1].selectbox("Jenis", list(lg.JENIS_TUGAS))
            c = st.columns(3)
            kesulitan = c[0].selectbox("Tingkat kesulitan", list(lg.BOBOT_KESULITAN))
            deadline = c[1].date_input("Tenggat", value=date.today())
            pj = c[2].selectbox("Penanggung jawab", nama_anggota)
            if st.form_submit_button("Simpan tugas"):
                if not nama_t.strip():
                    st.error("Nama tugas tidak boleh kosong.")
                else:
                    proyek.tugas.append(
                        lg.buat_tugas(jenis, nama_t.strip(), kesulitan, deadline, pj)
                    )
                    st.session_state.flash = (
                        True,
                        f"Tugas '{nama_t.strip()}' berhasil ditambahkan.",
                    )
                    st.rerun()

        if proyek.tugas:
            with st.expander(
                "➕ Tambah subtugas ke tugas yang ada",
                expanded=st.session_state.buka_subtugas,
            ):
                induk_list = lg.semua_tugas(proyek.tugas)
                # Pakai st.form supaya isian tidak memicu rerun satu per satu
                # (rerun inilah yang membuat dropdown menutup sendiri).
                with st.form("form_subtugas", clear_on_submit=True):
                    idx = st.selectbox(
                        "Tugas induk",
                        range(len(induk_list)),
                        format_func=lambda i: induk_list[i].nama,
                    )
                    c = st.columns(4)
                    sn = c[0].text_input("Nama subtugas")
                    sk = c[1].selectbox("Kesulitan", list(lg.BOBOT_KESULITAN))
                    sd = c[2].date_input("Tenggat", value=date.today())
                    sp = c[3].selectbox("PJ", nama_anggota)
                    kirim_sub = st.form_submit_button("Tambah subtugas")

                if kirim_sub:
                    st.session_state.buka_subtugas = True  # tetap terbuka
                    if sn.strip():
                        induk_list[idx].subtugas.append(
                            lg.buat_tugas("Tugas", sn.strip(), sk, sd, sp)
                        )
                        st.session_state.flash = (
                            True,
                            f"Subtugas '{sn.strip()}' berhasil ditambahkan.",
                        )
                    else:
                        st.session_state.flash = (
                            False,
                            "Nama subtugas tidak boleh kosong.",
                        )
                    st.rerun()

            st.subheader("Daftar Tugas")
            f1, f2 = st.columns(2)
            filter_pj = f1.selectbox("Filter Penanggung Jawab", ["Semua"] + nama_anggota)
            filter_status = f2.selectbox(
                "Filter Status",
                ["Semua"] + list(lg.STATUS_VALID),
                format_func=lambda s: (
                    "Semua Status" if s == "Semua" else STATUS_LABEL[s]
                ),
            )

            df_tugas_view = pd.DataFrame(tabel_tugas(proyek.tugas))
            if filter_pj != "Semua":
                df_tugas_view = df_tugas_view[df_tugas_view["PJ"] == filter_pj]
            if filter_status != "Semua":
                df_tugas_view = df_tugas_view[
                    df_tugas_view["Status"] == STATUS_LABEL[filter_status]
                ]

            if df_tugas_view.empty:
                st.info("Tidak ada tugas yang sesuai dengan filter.")
            else:
                st.dataframe(df_tugas_view, use_container_width=True, hide_index=True)

            with st.expander("🗑️ Hapus tugas utama"):
                hapus = st.selectbox(
                    "Pilih tugas",
                    range(len(proyek.tugas)),
                    format_func=lambda i: proyek.tugas[i].nama,
                )
                if st.button("Hapus"):
                    nama_terhapus = proyek.tugas[hapus].nama
                    proyek.tugas.pop(hapus)
                    st.session_state.flash = (
                        True,
                        f"Tugas '{nama_terhapus}' berhasil dihapus.",
                    )
                    st.rerun()
        else:
            st.info("Belum ada tugas.")

# ------------------------------------------------------------------ status
elif menu == "Ubah Status":
    daftar = lg.semua_tugas(proyek.tugas)
    if not daftar:
        st.info("Belum ada tugas.")
    else:
        i = st.selectbox(
            "Pilih tugas",
            range(len(daftar)),
            format_func=lambda k: f"{daftar[k].nama} — {daftar[k].penanggung_jawab}",
        )
        tugas = daftar[i]
        st.write(
            f"Status saat ini: **{STATUS_LABEL[tugas.status]}** · "
            f"Tenggat: {tugas.deadline}"
        )
        opsi_status = ["belum", "proses", "selesai"]
        idx_awal = opsi_status.index(tugas.status) if tugas.status in opsi_status else 0
        status_baru = st.radio(
            "Status baru",
            opsi_status,
            index=idx_awal,
            horizontal=True,
        )
        if st.button("Perbarui status"):
            ok, pesan = lg.update_status_tugas(tugas, status_baru)
            st.session_state.flash = (ok, pesan)
            st.rerun()
        st.caption(
            "Tugas yang belum selesai dan lewat tenggat otomatis "
            "berstatus 'terlambat'. Selesaikan untuk menghitung skor."
        )