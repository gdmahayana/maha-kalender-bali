"""Inti perhitungan kalender Bali.

Semua perhitungan berangkat dari satu bilangan ``n``: jumlah hari sejak
17 Desember 2023 (Redite Paing Sinta, awal siklus pawukon).

- Pawukon      : ``d = n mod 210`` (berlaku untuk tanggal berapa pun).
- Tithi        : ``t = n - 445 + floor((n - 23) / 63)``, pengalantaka
                 Eka Sungsang ke Pahing (berlaku sejak 2000).
- Sasih & Saka : urutan bulan lunar dari Nyepi 21 Maret 2004 (Saka 1926)
                 dengan pola nampih sasih 19 tahun.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, timedelta
from typing import Iterator, Optional

# --------------------------------------------------------------------------
# Konstanta
# --------------------------------------------------------------------------

ACUAN = date(2023, 12, 17)          # Redite Paing Sinta, d = 0
AWAL_TITHI = date(2000, 1, 1)       # awal era Eka Sungsang ke Pahing
AWAL_SASIH = date(2004, 3, 21)      # Nyepi Saka 1926, awal tabel sasih
SAKA_AWAL = 1926

WUKU = (
    "Sinta", "Landep", "Ukir", "Kulantir", "Tolu", "Gumbreg", "Wariga",
    "Warigadean", "Julungwangi", "Sungsang", "Dungulan", "Kuningan",
    "Langkir", "Medangsia", "Pujut", "Pahang", "Krulut", "Merakih",
    "Tambir", "Medangkungan", "Matal", "Uye", "Menail", "Prangbakat",
    "Bala", "Ugu", "Wayang", "Klawu", "Dukut", "Watugunung",
)
EKAWARA = ("Luang",)
DWIWARA = ("Menga", "Pepet")
TRIWARA = ("Pasah", "Beteng", "Kajeng")
CATURWARA = ("Sri", "Laba", "Jaya", "Menala")
PANCAWARA = ("Umanis", "Paing", "Pon", "Wage", "Kliwon")
SADWARA = ("Tungleh", "Aryang", "Urukung", "Paniron", "Was", "Maulu")
SAPTAWARA = ("Redite", "Soma", "Anggara", "Buda", "Wraspati", "Sukra", "Saniscara")
ASTAWARA = ("Sri", "Indra", "Guru", "Yama", "Ludra", "Brahma", "Kala", "Uma")
SANGAWARA = ("Dangu", "Jangur", "Gigis", "Nohan", "Ogan", "Erangan", "Urungan", "Tulus", "Dadi")
DASAWARA = ("Pandita", "Pati", "Suka", "Duka", "Sri", "Manuh", "Manusa", "Raja", "Dewa", "Raksasa")

URIP_PANCAWARA = (5, 9, 7, 4, 8)
URIP_SAPTAWARA = (5, 4, 3, 7, 8, 6, 9)

SASIH = (
    "Kasa", "Karo", "Katiga", "Kapat", "Kalima", "Kanem", "Kapitu",
    "Kawolu", "Kasanga", "Kadasa", "Desta", "Sada",
)

# Pola nampih sasih (Saka mod 19). Diverifikasi dengan data resmi:
# 2022 (Saka 1944) Nampih Desta, 2024 (Saka 1946) Nampih Sada,
# serta selisih bulan antar-Nyepi 2004-2030.
NAMPIH_DESTA = {0, 6, 11}
NAMPIH_SADA = {3, 8, 14, 16}


# --------------------------------------------------------------------------
# Model data
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class Wewaran:
    ekawara: Optional[str]          # "Luang" atau None
    dwiwara: str
    triwara: str
    caturwara: str
    pancawara: str
    sadwara: str
    saptawara: str
    astawara: str
    sangawara: str
    dasawara: str
    urip_pancawara: int
    urip_saptawara: int


@dataclass(frozen=True)
class TanggalBali:
    masehi: date
    wuku: str
    nomor_wuku: int                 # 1-30
    hari_pawukon: int               # 0-209
    wewaran: Wewaran
    # Bagian lunar: None bila di luar rentang yang didukung
    paro: Optional[str] = None      # "penanggal" / "panglong"
    tanggal: Optional[int] = None   # 1-15
    ngunaratri: bool = False
    tanggal_kedua: Optional[int] = None   # tithi kedua bila ngunaratri
    paro_kedua: Optional[str] = None
    purnama: bool = False
    tilem: bool = False
    sasih: Optional[str] = None
    nampih: bool = False
    saka: Optional[int] = None
    rahinan: tuple = field(default_factory=tuple)

    @property
    def nama_sasih(self) -> Optional[str]:
        if self.sasih is None:
            return None
        return f"Nampih {self.sasih}" if self.nampih else self.sasih

    def __str__(self) -> str:
        w = self.wewaran
        teks = f"{w.saptawara} {w.pancawara} {self.wuku}"
        if self.tanggal is not None:
            tgl = f"{self.paro} {self.tanggal}"
            if self.ngunaratri:
                tgl += f"/{self.tanggal_kedua}" if self.paro_kedua == self.paro else \
                    f"/{self.paro_kedua} {self.tanggal_kedua}"
            teks += f", {tgl}"
        if self.sasih is not None:
            teks += f", sasih {self.nama_sasih}, Saka {self.saka}"
        if self.rahinan:
            teks += " (" + ", ".join(self.rahinan) + ")"
        return teks


# --------------------------------------------------------------------------
# Pawukon
# --------------------------------------------------------------------------

def nomor_hari(tgl: date) -> int:
    """Jumlah hari sejak 17 Desember 2023 (bisa negatif)."""
    return (tgl - ACUAN).days


def hari_pawukon(tgl: date) -> int:
    return nomor_hari(tgl) % 210


def wewaran(tgl: date) -> Wewaran:
    d = hari_pawukon(tgl)
    sapta = d % 7
    panca = (d + 1) % 5
    asta = max(6, 4 + (d - 70) % 210) % 8           # Kala tiga: d = 70..72
    catur = asta % 4                                  # Jaya tiga: d = 70..72
    sanga = max(0, d - 3) % 9                         # Dangu pat: d = 0..3
    dasa = (1 + URIP_PANCAWARA[panca] + URIP_SAPTAWARA[sapta]) % 10
    return Wewaran(
        ekawara="Luang" if dasa % 2 == 0 else None,
        dwiwara=DWIWARA[1] if dasa % 2 == 0 else DWIWARA[0],
        triwara=TRIWARA[d % 3],
        caturwara=CATURWARA[catur],
        pancawara=PANCAWARA[panca],
        sadwara=SADWARA[d % 6],
        saptawara=SAPTAWARA[sapta],
        astawara=ASTAWARA[asta],
        sangawara=SANGAWARA[sanga],
        dasawara=DASAWARA[dasa],
        urip_pancawara=URIP_PANCAWARA[panca],
        urip_saptawara=URIP_SAPTAWARA[sapta],
    )


# --------------------------------------------------------------------------
# Tithi (penanggal/panglong)
# --------------------------------------------------------------------------

def _tithi(n: int) -> int:
    """Nomor tithi absolut. Pada hari ngunaratri, ini tithi kedua."""
    return n - 445 + (n - 23) // 63


def _ngunaratri(n: int) -> bool:
    return n % 63 == 23


def _paro_tanggal(t: int) -> tuple[str, int]:
    pos = t % 30
    return ("penanggal", pos + 1) if pos < 15 else ("panglong", pos - 14)


# --------------------------------------------------------------------------
# Sasih
# --------------------------------------------------------------------------

def _urutan_tahun(saka: int) -> list[tuple[str, bool]]:
    """Urutan sasih dalam satu tahun Saka, dimulai dari Kadasa."""
    urut: list[tuple[str, bool]] = [("Kadasa", False), ("Desta", False)]
    if saka % 19 in NAMPIH_DESTA:
        urut.append(("Desta", True))
    urut.append(("Sada", False))
    if saka % 19 in NAMPIH_SADA:
        urut.append(("Sada", True))
    urut += [(s, False) for s in SASIH[:9]]           # Kasa..Kasanga
    return urut


_M_AWAL = _tithi(nomor_hari(AWAL_SASIH)) // 30


def _sasih(bulan_lunar: int) -> Optional[tuple[int, str, bool]]:
    """Ubah nomor bulan lunar absolut menjadi (saka, sasih, nampih)."""
    sisa = bulan_lunar - _M_AWAL
    if sisa < 0:
        return None
    saka = SAKA_AWAL
    while True:
        urut = _urutan_tahun(saka)
        if sisa < len(urut):
            nama, nampih = urut[sisa]
            return saka, nama, nampih
        sisa -= len(urut)
        saka += 1


# --------------------------------------------------------------------------
# Fungsi utama
# --------------------------------------------------------------------------

def kalender_bali(tgl: date) -> TanggalBali:
    """Hitung semua unsur kalender Bali untuk satu tanggal Masehi."""
    n = nomor_hari(tgl)
    d = n % 210
    ww = wewaran(tgl)
    data = dict(
        masehi=tgl, wuku=WUKU[d // 7], nomor_wuku=d // 7 + 1,
        hari_pawukon=d, wewaran=ww,
    )

    if tgl >= AWAL_TITHI:
        t2 = _tithi(n)
        ngr = _ngunaratri(n)
        t1 = t2 - 1 if ngr else t2
        tithi_hari = {t1 % 30, t2 % 30}
        paro, tanggal = _paro_tanggal(t1)
        data.update(paro=paro, tanggal=tanggal, ngunaratri=ngr,
                    purnama=14 in tithi_hari, tilem=29 in tithi_hari)
        if ngr:
            data["paro_kedua"], data["tanggal_kedua"] = _paro_tanggal(t2)
        info = _sasih(t1 // 30)
        if info is not None:
            data["saka"], data["sasih"], data["nampih"] = info

    hasil = TanggalBali(**data)
    return TanggalBali(**{**data, "rahinan": tuple(_rahinan(hasil))})


def rentang(awal: date, akhir: date) -> Iterator[TanggalBali]:
    """Iterasi kalender Bali dari ``awal`` sampai ``akhir`` (inklusif)."""
    for i in range((akhir - awal).days + 1):
        yield kalender_bali(awal + timedelta(days=i))


# --------------------------------------------------------------------------
# Rahinan
# --------------------------------------------------------------------------

_TUMPEK = {
    "Landep": "Tumpek Landep", "Wariga": "Tumpek Wariga",
    "Kuningan": "Kuningan", "Krulut": "Tumpek Krulut",
    "Uye": "Tumpek Kandang", "Wayang": "Tumpek Wayang",
}


def _rahinan(k: TanggalBali) -> list[str]:
    r: list[str] = []
    d = k.hari_pawukon
    w = k.wewaran
    if d == 3:
        r.append("Pagerwesi")
    if d == 73:
        r.append("Galungan")
    if d == 72:
        r.append("Penampahan Galungan")
    if d == 74:
        r.append("Umanis Galungan")
    if d == 209:
        r.append("Saraswati")
    if d == 0:
        r.append("Banyu Pinaruh")
    if w.saptawara == "Saniscara" and w.pancawara == "Kliwon":
        r.append(_TUMPEK.get(k.wuku, "Tumpek"))
    if w.triwara == "Kajeng" and w.pancawara == "Kliwon":
        r.append("Kajeng Kliwon")
    if w.saptawara == "Anggara" and w.pancawara == "Kliwon":
        r.append("Anggara Kasih")
    if w.saptawara == "Buda" and w.pancawara == "Wage":
        r.append("Buda Cemeng")
    if k.purnama:
        r.append("Purnama")
    if k.tilem:
        r.append("Tilem")
    if k.sasih == "Kapitu" and not k.nampih and k.paro == "panglong" and (
        k.tanggal == 14 or (k.ngunaratri and k.tanggal_kedua == 14)
    ):
        r.append("Siwaratri")
    if k.sasih == "Kasanga" and k.tilem:
        r.append("Tilem Kasanga (Pengerupukan)")
    if _hari_nyepi(k):
        r.append("Nyepi")
    return r


def _hari_nyepi(k: TanggalBali) -> bool:
    """Nyepi = sehari setelah Tilem Kasanga."""
    if k.sasih is None:
        return False
    kemarin = k.masehi - timedelta(days=1)
    if kemarin < AWAL_SASIH:
        return k.masehi == AWAL_SASIH
    n = nomor_hari(kemarin)
    t2 = _tithi(n)
    t1 = t2 - 1 if _ngunaratri(n) else t2
    info = _sasih(t1 // 30)
    if info is None:
        return False
    tilem_kemarin = 29 in {t1 % 30, t2 % 30}
    return tilem_kemarin and info[1] == "Kasanga"


def cari(awal: date, akhir: date, nama_rahinan: str) -> list[date]:
    """Daftar tanggal Masehi di rentang tertentu yang memuat rahinan itu."""
    return [k.masehi for k in rentang(awal, akhir) if nama_rahinan in k.rahinan]


def nyepi(tahun: int) -> Optional[date]:
    """Tanggal Nyepi pada tahun Masehi tertentu (didukung mulai 2004)."""
    hasil = cari(date(tahun, 2, 15), date(tahun, 4, 15), "Nyepi")
    return hasil[0] if hasil else None
