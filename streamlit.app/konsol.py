"""konsol.py - Versi konsol TeamSpace. Jalankan: python konsol.py"""
import logika as lg

proyek = lg.data_contoh()

while True:
    lg.cek_tugas_otomatis(proyek.tugas)
    print("\n=== TeamSpace - Empat Sekawan ===")
    print("1. Lihat tugas\n2. Tambah anggota\n3. Ubah status tugas\n4. Lihat kontribusi\n0. Keluar")
    pilihan = input("Pilih menu: ").strip()
    daftar = lg.semua_tugas(proyek.tugas)

    if pilihan == "1":
        for nomor, t in enumerate(daftar, start=1):
            print(f"{nomor}. {t.nama} - {t.penanggung_jawab} [{t.status}]")
    elif pilihan == "2":
        nama = input("Nama anggota: ").strip()
        if not nama or nama in proyek.nama_anggota():
            print("Nama kosong atau sudah terdaftar.")
        else:
            proyek.anggota.append(lg.Anggota(nama))
            print("Anggota ditambahkan.")
    elif pilihan == "3":
        teks = input(f"Nomor tugas (1-{len(daftar)}): ")
        if teks.isdecimal() and 1 <= int(teks) <= len(daftar):
            status = input("Status baru (belum/proses/selesai): ").strip().lower()
            berhasil, pesan = lg.update_status_tugas(daftar[int(teks) - 1], status)
            print(pesan)
        else:
            print("Nomor tidak valid.")
    elif pilihan == "4":
        hasil = lg.hitung_kontribusi(proyek.tugas, proyek.nama_anggota())
        for nama, data in hasil.items():
            print(f"{nama}: {data['persen']}%")
        print("Progres kelompok:", lg.hitung_progres_kelompok(proyek.tugas)["persen_selesai"], "%")
    elif pilihan == "0":
        break
    else:
        print("Menu tidak tersedia.")
