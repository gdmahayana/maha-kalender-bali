# maha-kalender-bali

Pustaka Python kecil tanpa dependensi untuk mengubah tanggal Masehi menjadi kalender Bali: wuku, wewaran (eka–dasa wara), penanggal/panglong, ngunaratri, Purnama/Tilem, sasih (termasuk nampih), tahun Saka, dan rahinan utama.

```python
from datetime import date
from maha_kalender_bali import kalender_bali, cari, nyepi

k = kalender_bali(date(2026, 12, 20))
print(k)
# Redite Umanis Warigadean, penanggal 12, sasih Kapitu, Saka 1948

k.wuku                  # 'Warigadean'
k.wewaran.dasawara      # 'Pati'
k.sasih, k.saka         # ('Kapitu', 1948)

nyepi(2027)                                           # date(2027, 3, 8)
cari(date(2027, 1, 1), date(2027, 12, 31), "Galungan")
# [date(2027, 1, 13), date(2027, 8, 11)]
```

## Algoritma singkat

Semua perhitungan berangkat dari `n`, yaitu jumlah hari sejak **17 Desember 2023** (Redite Paing Sinta).

| Bagian | Rumus | Rentang berlaku |
|---|---|---|
| Pawukon | `d = n mod 210`; wuku = `d div 7`; saptawara = `d mod 7`; pancawara = `(d + 1) mod 5`; triwara = `d mod 3`; sadwara = `d mod 6` | semua tanggal |
| Kala tiga / Jaya tiga | astawara & caturwara tertahan pada `d = 70, 71, 72` | semua tanggal |
| Dangu pat | sangawara tertahan Dangu pada `d = 0..3` | semua tanggal |
| Dasawara | `(1 + urip panca + urip sapta) mod 10`; Luang/Pepet bila hasilnya genap | semua tanggal |
| Tithi | `t = n − 445 + floor((n − 23) / 63)`; `t mod 30`: 0–14 penanggal, 15–29 panglong | sejak 1 Jan 2000 |
| Ngunaratri | `n mod 63 = 23` (selalu hari Anggara) | sejak 1 Jan 2000 |
| Sasih | bulan lunar ke-`floor(t / 30)`, dihitung dari Nyepi 21 Mar 2004 | sejak 21 Mar 2004 |
| Nampih | Saka mod 19 ∈ {0, 6, 11} → Nampih Desta; ∈ {3, 8, 14, 16} → Nampih Sada | sejak Saka 1926 |

Catatan penting:

- **Fase ngunaratri.** Patokan "Anggara Pahing wuku Sungsang" saja tidak cukup, karena kombinasi itu muncul setiap 210 hari, sedangkan siklus ngunaratri 63 hari hanya mengenai satu dari tiga kemunculannya. Karena itu fase dipatok ke tanggal acuan.
- **Pengalantaka.** Rumus tithi memakai *Eka Sungsang ke Pahing*, yang berlaku sejak tahun 2000. Untuk tanggal sebelum itu, `tanggal` dan `sasih` bernilai `None`. Bila kelak aturan pengalantaka diubah, rumus ini perlu diperbarui.
- **Nyepi** dihitung sebagai sehari setelah Tilem Kasanga. Cara ini menangani kasus Tilem dan penanggal 1 yang jatuh pada hari yang sama, seperti 24 Maret 2020.

## Pengujian

```bash
pip install pytest
pytest
```

Tes memakai tanggal dari kalender resmi dan pemberitaan: Nyepi 2004–2027, Galungan 2024–2027, Purnama/Tilem 2026, Siwaratri 2026, dan Nampih Sada 2024. Bila menemukan tanggal yang tidak cocok dengan kalender resmi, silakan buka *issue* dengan menyertakan sumbernya.

## Batasan

- Ala ayuning dewasa, ingkel, dan paringkelan belum dicakup.
- Pola nampih sasih diverifikasi untuk periode 2004–2027. Untuk tahun-tahun jauh ke depan, tetap cocokkan dengan kalender resmi (PHDI).

## Sampai kapan berlaku?

- **Pawukon** berlaku selamanya karena murni siklus 210 hari.
- **Tithi (Purnama/Tilem).** Rumus 64 tithi per 63 hari sedikit lebih lambat dari bulan sebenarnya, sehingga bergeser sekitar 1 hari per 120 tahun terhadap purnama astronomis rata-rata. Purnama versi rumus sekitar 0,65 hari lebih awal pada 2026, hampir tepat pada 2100, dan sekitar 0,8 hari lebih lambat pada 2200. Secara matematis, rumus ini layak sampai sekitar abad ke-22.
- **Sasih/nampih.** Siklus 19 tahun hanya meleset sekitar 1 hari per dua abad lebih, jadi tidak menjadi pembatas.
- **Batas sebenarnya adalah keputusan.** Pengalantaka sudah diganti tiga kali (1953, 1971, 2000). Bila PHDI atau para sulinggih menetapkan aturan baru, rumus tithi di pustaka ini perlu diperbarui. Pustaka ini akurat selama *Eka Sungsang ke Pahing* masih berlaku resmi.

## Rujukan

- Pustaka Java *SakaCalendar* (Edy Santosa) dan *balinese-date-java-lib* (Peradnya), dipakai sebagai pembanding algoritma. Kode pustaka ini ditulis sendiri, bukan salinan.
- Dershowitz & Reingold, *Calendrical Calculations*, bab Pawukon.
- Ardhana, I.B.S., *Pokok-Pokok Wariga*.

## Lisensi

MIT
