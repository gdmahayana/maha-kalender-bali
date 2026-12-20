"""Tes dengan tanggal dari kalender resmi dan pemberitaan."""

from datetime import date

import pytest

from maha_kalender_bali import cari, kalender_bali, nyepi

NYEPI = {
    2004: date(2004, 3, 21), 2005: date(2005, 3, 11), 2006: date(2006, 3, 30),
    2007: date(2007, 3, 19), 2008: date(2008, 3, 7), 2009: date(2009, 3, 26),
    2010: date(2010, 3, 16), 2011: date(2011, 3, 5), 2012: date(2012, 3, 23),
    2013: date(2013, 3, 12), 2014: date(2014, 3, 31), 2015: date(2015, 3, 21),
    2016: date(2016, 3, 9), 2017: date(2017, 3, 28), 2018: date(2018, 3, 17),
    2019: date(2019, 3, 7), 2020: date(2020, 3, 25), 2021: date(2021, 3, 14),
    2022: date(2022, 3, 3), 2023: date(2023, 3, 22), 2024: date(2024, 3, 11),
    2025: date(2025, 3, 29), 2026: date(2026, 3, 19), 2027: date(2027, 3, 8),
}


@pytest.mark.parametrize("tahun,tanggal", NYEPI.items())
def test_nyepi(tahun, tanggal):
    assert nyepi(tahun) == tanggal
    k = kalender_bali(tanggal)
    assert k.sasih == "Kadasa" and k.saka == tahun - 78


@pytest.mark.parametrize("tgl", ["2024-02-28", "2024-09-25", "2025-04-23",
                                 "2025-11-19", "2026-06-17", "2027-01-13"])
def test_galungan(tgl):
    k = kalender_bali(date.fromisoformat(tgl))
    assert "Galungan" in k.rahinan
    assert (k.wewaran.saptawara, k.wewaran.pancawara, k.wuku) == ("Buda", "Kliwon", "Dungulan")


def test_wewaran_detik_25_nov_2025():
    k = kalender_bali(date(2025, 11, 25))
    assert (k.wewaran.saptawara, k.wewaran.pancawara, k.wuku) == ("Anggara", "Umanis", "Kuningan")


@pytest.mark.parametrize("tgl,jenis", [
    ("2026-01-18", "Tilem"), ("2026-02-02", "Purnama"), ("2026-02-16", "Tilem"),
    ("2026-03-03", "Purnama"), ("2026-03-18", "Tilem"), ("2026-05-01", "Purnama"),
    ("2026-05-16", "Tilem"), ("2025-03-28", "Tilem"), ("2026-12-23", "Purnama"),
])
def test_purnama_tilem_2026(tgl, jenis):
    assert jenis in kalender_bali(date.fromisoformat(tgl)).rahinan


def test_siwaratri_2026():
    assert cari(date(2026, 1, 1), date(2026, 1, 31), "Siwaratri") == [date(2026, 1, 17)]


def test_nampih_sada_2024():
    # Purnama Sada 21 Juni 2024 termasuk sasih nampih (Bali Post),
    # Tilem Mala Sada 6 Juli 2024, Purnama Kasa 20 Juli 2024.
    k = kalender_bali(date(2024, 6, 21))
    assert k.purnama and k.sasih == "Sada" and k.nampih
    k = kalender_bali(date(2024, 7, 6))
    assert k.tilem and k.sasih == "Sada" and k.nampih
    k = kalender_bali(date(2024, 7, 20))
    assert k.purnama and k.sasih == "Kasa" and not k.nampih


def test_purnama_kapitu_desember_2026():
    k = kalender_bali(date(2026, 12, 23))
    assert k.purnama and k.sasih == "Kapitu" and k.saka == 1948


def test_tumpek_landep_dan_wewaran_khusus():
    k = kalender_bali(date(2023, 12, 30))       # d = 13
    assert "Tumpek Landep" in k.rahinan
    # Kala tiga / Jaya tiga pada Penyekeban-Penampahan Galungan 2026
    for tgl in (date(2026, 6, 14), date(2026, 6, 15), date(2026, 6, 16)):
        w = kalender_bali(tgl).wewaran
        assert (w.astawara, w.caturwara) == ("Kala", "Jaya")
    # Dangu pat: empat hari pertama Sinta
    for i in range(4):
        assert kalender_bali(date(2023, 12, 17 + i)).wewaran.sangawara == "Dangu"


def test_ngunaratri_tilem_2020():
    # 24 Maret 2020: Tilem Kasanga sekaligus penanggal 1 (ngunaratri)
    k = kalender_bali(date(2020, 3, 24))
    assert k.ngunaratri and k.tilem and k.sasih == "Kasanga"


def test_di_luar_rentang():
    k = kalender_bali(date(1990, 1, 1))
    assert k.wuku and k.tanggal is None and k.sasih is None
