import re
import shutil
from pathlib import Path


def cari(*pilihan):
    for p in map(Path, pilihan):
        if p.exists():
            return p
    raise SystemExit(f"File tidak ketemu: {pilihan}")


html_path = cari("templates/index.html", "index.html")
css_path = cari("public/style.css", "static/style.css", "style.css")
for p in (html_path, css_path):
    bak = p.with_name(p.name + ".bak")
    if not bak.exists():
        shutil.copy(p, bak)

h = html_path.read_text(encoding="utf-8")


def ganti(pola, baru, jumlah=1):
    global h
    h, n = re.subn(pola, lambda m: baru, h, count=jumlah, flags=re.S)
    if not n:
        print("Dilewati (tidak ketemu):", pola[:60])


# 1. Buang bagian dan script bawaan template yang tidak dipakai
ganti(r'<section id="heavy".*?</section>', "")
ganti(r'<section id="fund".*?</section>', "")
for nama in ("crew-unpack", "heavy-tour"):
    ganti(rf'<script data-8b-part="scene-script:{nama}">.*?</script>', "")

# 2. Identitas dan link
ganti(r'<html lang="en">', '<html lang="id">')
ganti(r'<meta name="description".*?>',
      '<meta name="description" content="Semarak Ramadhan MMS 2027: lomba tahfidz, cerdas cermat, kelas tahsin, dan kajian ilmiah.">')
ganti(r'<meta property="og:title".*?>',
      '<meta property="og:title" content="Semarak Ramadhan MMS 2027">')
ganti(r'<meta property="og:description".*?>',
      '<meta property="og:description" content="Lomba, kelas tahsin, dan kajian ilmiah.">')
ganti(r'<meta property="og:image".*?>', "")
ganti(r'href="style\.css"', 'href="/style.css"')

menu = [("#crew", "Syarat"), ("#drops", "Timeline"), ("#contact", "Kontak")]
links = "".join(
    f'<a class="m-link" href="{u}"><span class="m-link__label">{t}</span></a>' for u, t in menu)
ganti(r'<nav class="nav-links".*?</nav>',
      f'<nav class="nav-links" aria-label="Main">{links}</nav>')
ganti(r'<a class="nav-icon nav-search".*?(?=<a class="m-btn nav-cta")', "")
ganti(r'<a class="m-btn nav-cta".*?</a>',
      '<a class="m-btn nav-cta" href="/daftar">Daftar</a>')
sheet = "".join(
    f'<a class="m-text-2" href="{u}">{t}</a>' for u, t in menu + [("/daftar", "Daftar")])
ganti(r'(?<=</svg></button>)\s*<a class="m-text-2".*?(?=</div>\s*</header>)',
      sheet) if '</svg></button>' in h else ganti(r'<a class="m-text-2".*(?:Join the crew</a>)', sheet)

ganti(r'<a class="m-btn" href="#contact">.*?</a>',
      '<a class="m-btn" href="/daftar">Daftar sekarang</a>')
ganti(r'<a class="m-btn-2" href="#crew">.*?Meet the crew</span></a>',
      '<a class="m-btn-2" href="/daftar"><span class="m-btn-2__label">&nbsp;Daftar sekarang</span></a>')
h = h.replace("See the event", "Lihat timeline").replace(
    "disekitar", "di sekitar")
h = h.replace("<li>Kategori: </li>", "<li>Kategori: (menyusul)</li>").replace(
    "<li>Materi: </li>", "<li>Materi: (menyusul)</li>")
h = h.replace("<li>Terbuka untuk </li>", "<li>Terbuka untuk: (menyusul)</li>").replace("<li>Memiliki</li>",
                                                                                       "<li>Perlengkapan: (menyusul)</li>").replace("<li>Jadwal:</li>", "<li>Jadwal: lihat timeline</li>")

# 3. Timeline: urutkan tanggal, dan rentang tanggal jadi "Berlangsung"
m = re.search(r'(<ol class="ds-list"[^>]*>)(.*?)(</ol>)', h, re.S)
if m:
    rows = re.findall(r'<li class="ds-row".*?</li>', m[2], re.S)
    rows.sort(key=lambda r: re.search(r'datetime="([^"]+)"', r)[1])
    h = h[:m.start(2)] + "\n".join(rows) + h[m.end(2):]

js = """<script>
(() => {
  const hariIni = new Date();
  hariIni.setHours(0, 0, 0, 0);
  let terdekat = true;
  document.querySelectorAll('#drops .ds-row').forEach(row => {
    const t = row.querySelector('time');
    const [y, m, d] = t.getAttribute('datetime').split('-').map(Number);
    const rentang = t.textContent.match(/(\\d+)\\s*-\\s*(\\d+)/);
    const mulai = Math.round((new Date(y, m - 1, d) - hariIni) / 86400000);
    const akhir = Math.round((new Date(y, m - 1, rentang ? Number(rentang[2]) : d) - hariIni) / 86400000);
    row.querySelector('.m-link__label').textContent =
      mulai > 0 ? `H-${mulai}` : akhir < 0 ? 'Selesai' : rentang ? 'Berlangsung' : 'Hari ini!';
    if (akhir >= 0 && terdekat) { row.setAttribute('data-next', ''); terdekat = false; }
  });
})();
</script>"""
ganti(r"<script>\s*\(\(\) => \{\s*const hariIni.*?</script>", js)

# 4. Tanya jawab, kontak, footer
tanya = [
    ("Bagaimana cara daftar?",
     "Klik tombol Daftar, pilih lomba, isi formulir, lalu kirim."),
    ("Apa yang perlu disiapkan untuk lomba tahfidz?",
     "Bukti capaian hafalan dan rekaman suara asli tanpa editing."),
    ("Ayat apa yang direkam?", "Anak: QS. Al-Mursalat 1-19. Dewasa: QS. Maryam 1-5."),
]
daftar = "".join(
    f'<details><summary><span class="m-text-6">{q}</span><span class="m-btn-3" aria-hidden="true"><svg viewBox="0 0 20 20"><path d="M10 4v12M4 10h12"/></svg></span></summary><p class="m-text">{a}</p></details>' for q, a in tanya)
ganti(r'<div class="fq-list".*?</details>\s*</div>',
      f'<div class="fq-list" data-8b-items=":scope > details">{daftar}</div>')
ganti(r"Ask us<br>anything", "Tanya<br>jawab")
ganti(r'<a data-8b-placeholder="email" class="m-link" href="mailto:hello@.*?</a>', "")
ganti(r"Say hi(?=<svg)", "Salam!")
kontak = "".join(f'<li class="m-tape"><span class="m-text-5">{k}</span><span class="m-text-6">{v}</span></li>' for k, v in [
                 ("WhatsApp panitia", "[isi nomor]"), ("Instagram", "[isi akun]"), ("Email", "[isi email]")])
ganti(r'<ul class="ct-tapes".*?</ul>',
      f'<ul class="ct-tapes" data-8b-items=":scope > li">{kontak}</ul>')
ganti(r'<figure class="ct-photo.*?</figure>', "")
ganti(r'<footer id="footer".*?</footer>',
      '<footer id="footer"><p class="m-text-6">Semarak Ramadhan MMS 2027</p><p class="ft-copy m-text-5">Design: <a href="https://8b.com/" data-8b-credit>8B</a></p></footer>')
html_path.write_text(h, encoding="utf-8")

c = css_path.read_text(encoding="utf-8")
if "/* rapikan */" not in c:
    c += """
/* rapikan */
#footer { display: flex; flex-wrap: wrap; justify-content: space-between; }
#drops .ds-row { grid-template-columns: 120px minmax(0, 1fr) 130px 120px 100px; }
#drops .m-badge { white-space: normal; text-align: center; }
#contact { grid-template-areas: "say" "tapes"; grid-template-columns: minmax(0, 1fr); }
@media (max-width: 899px) { #drops .ds-row { grid-template-columns: 86px minmax(0, 1fr) auto; } }
"""
    css_path.write_text(c, encoding="utf-8")
print("Selesai. Cadangan file lama ada di *.bak")
