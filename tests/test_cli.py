import subprocess
import sys

import pytest

from cli import CLI


def test_perintah_dasar_lewat_cli():
    cli = CLI()
    assert "dibuat" in cli.run_line("mkdir docs")
    assert "dibuat" in cli.run_line("touch docs/a.txt --size 10")
    assert cli.run_line("ls docs") == "a.txt (10 B)"
    assert "sekarang di /docs" in cli.run_line("cd docs")
    assert cli.run_line("ls") == "a.txt (10 B)"
    assert "tipe: file" in cli.run_line("stat a.txt")
    assert "- a.txt (10 B)" in cli.run_line("tree /")
    assert cli.run_line("") == ""
    assert cli.run_line("   ") == ""


def test_touch_tanpa_size_dan_size_invalid():
    cli = CLI()
    assert "dibuat" in cli.run_line("touch kosong.txt")
    assert "0 B" in cli.run_line("ls")
    assert "angka" in cli.run_line("touch x.txt --size abc")
    assert "pemakaian" in cli.run_line("touch x.txt --size")
    assert "pemakaian" in cli.run_line("touch x.txt --size 5 --size 6")
    assert "pemakaian" in cli.run_line("touch x.txt --ukuran 5")
    assert "pemakaian" in cli.run_line("touch")


def test_find_dua_bentuk_ukuran():
    cli = CLI()
    cli.run_line("mkdir docs")
    cli.run_line("touch docs/a.txt --size 10")
    cli.run_line("touch docs/b.txt --size 500")

    assert cli.run_line("find --size 10..500") == "/docs/a.txt (10 B)\n/docs/b.txt (500 B)"
    assert cli.run_line("find --size 10 500") == "/docs/a.txt (10 B)\n/docs/b.txt (500 B)"
    assert cli.run_line("find 10..500") == "/docs/a.txt (10 B)\n/docs/b.txt (500 B)"
    assert cli.run_line("find --size 10..20") == "/docs/a.txt (10 B)"
    assert "tidak ada file" in cli.run_line("find --size 11..20")
    assert "pemakaian" in cli.run_line("find --size 10")
    assert "angka" in cli.run_line("find --size a..b")


def test_tree_flag_dan_urutan_argumen():
    cli = CLI()
    cli.run_line("mkdir /docs")
    cli.run_line("touch /docs/a.txt --size 5")
    cli.run_line("ln /docs /docs/tautan")

    assert "- tautan -> /docs [cycle]" in cli.run_line("tree /docs --follow-links")
    assert "- tautan -> /docs [cycle]" in cli.run_line("tree --follow-links /docs")
    assert "pemakaian" in cli.run_line("tree /docs /lain --follow-links")


def test_perintah_tidak_dikenal_dan_bantuan():
    cli = CLI()
    assert "tidak dikenal" in cli.run_line("hapus /docs")
    assert "mkdir" in cli.run_line("help")
    assert "keluar" in cli.run_line("exit")


def test_pemakaian_argumen_salah():
    cli = CLI()
    assert "pemakaian" in cli.run_line("mkdir")
    assert "pemakaian" in cli.run_line("mkdir a b")
    assert "pemakaian" in cli.run_line("cd")
    assert "pemakaian" in cli.run_line("stat")
    assert "pemakaian" in cli.run_line("ln /a")
    assert "pemakaian" in cli.run_line("rm")


def test_operasi_ilegal_tidak_melempar_exception():
    cli = CLI()
    assert "tidak ada" in cli.run_line("ls /hilang")
    assert "tidak ada" in cli.run_line("cd /hilang")
    assert "tidak ada" in cli.run_line("stat /hilang")
    assert "tidak ada" in cli.run_line("rm /hilang")
    assert "tidak ada" in cli.run_line("tree /hilang")
    assert cli.fs.check_invariants() == []


def test_main_mode_argumen_dan_pipa():
    perintah = [
        sys.executable,
        "main.py",
        "mkdir docs",
        "touch docs/a.txt --size 42",
        "ls /docs",
    ]
    hasil = subprocess.run(perintah, capture_output=True, text=True)
    assert hasil.returncode == 0
    assert "a.txt (42 B)" in hasil.stdout

    pipa = subprocess.run([sys.executable, "main.py"], input="mkdir x\nls /\n", capture_output=True, text=True)
    assert pipa.returncode == 0
    assert "x/" in pipa.stdout

    # 'exit' pada mode pipa menghentikan sisa baris
    pipa_exit = subprocess.run([sys.executable, "main.py"], input="mkdir x\nexit\nls /\n", capture_output=True, text=True)
    assert pipa_exit.returncode == 0
    assert "x/" not in pipa_exit.stdout


def test_main_opsi_order_btree():
    hasil = subprocess.run(
        [sys.executable, "main.py", "--order", "16", "touch file.txt --size 9", "find --size 0..10"],
        capture_output=True,
        text=True,
    )
    assert hasil.returncode == 0
    assert "/file.txt (9 B)" in hasil.stdout
