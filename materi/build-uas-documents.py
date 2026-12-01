from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

OUT=Path(__file__).parent
NAVY='102A43'; TEAL='0E7490'; INK='263746'; MUTED='60717D'; PALE='EAF3F5'; LIGHT='F2F5F7'; GOLD='FFF1D6'; WHITE='FFFFFF'; RED='9E3D3C'

def shade(cell, color):
    pr=cell._tc.get_or_add_tcPr(); sh=OxmlElement('w:shd'); sh.set(qn('w:fill'),color); pr.append(sh)
def margins(cell, top=100, start=110, bottom=100, end=110):
    tcPr=cell._tc.get_or_add_tcPr(); m=OxmlElement('w:tcMar')
    for k,v in [('top',top),('start',start),('bottom',bottom),('end',end)]:
        e=OxmlElement('w:'+k); e.set(qn('w:w'),str(v)); e.set(qn('w:type'),'dxa'); m.append(e)
    tcPr.append(m)
def set_repeat_table_header(row):
    trPr=row._tr.get_or_add_trPr(); el=OxmlElement('w:tblHeader'); el.set(qn('w:val'),'true'); trPr.append(el)
def field(run, code):
    begin=OxmlElement('w:fldChar'); begin.set(qn('w:fldCharType'),'begin')
    instr=OxmlElement('w:instrText'); instr.set(qn('xml:space'),'preserve'); instr.text=code
    separate=OxmlElement('w:fldChar'); separate.set(qn('w:fldCharType'),'separate')
    text=OxmlElement('w:t'); text.text='1'
    end=OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'),'end')
    run._r.extend([begin,instr,separate,text,end])
def make_doc(title, short_header, confidential=False):
    d=Document(); sec=d.sections[0]
    sec.top_margin=Inches(.68); sec.bottom_margin=Inches(.68); sec.left_margin=Inches(.78); sec.right_margin=Inches(.78)
    styles=d.styles
    normal=styles['Normal']; normal.font.name='Aptos'; normal.font.size=Pt(10.5); normal.font.color.rgb=RGBColor.from_string(INK)
    normal._element.rPr.rFonts.set(qn('w:eastAsia'),'Aptos'); normal.paragraph_format.space_after=Pt(5); normal.paragraph_format.line_spacing=1.08
    for name,size,color in [('Title',25,NAVY),('Heading 1',17,NAVY),('Heading 2',13,TEAL),('Heading 3',11,'6750A4')]:
        st=styles[name]; st.font.name='Aptos Display' if name!='Heading 3' else 'Aptos'; st.font.size=Pt(size); st.font.bold=True; st.font.color.rgb=RGBColor.from_string(color); st._element.rPr.rFonts.set(qn('w:eastAsia'),st.font.name); st.paragraph_format.space_before=Pt(10); st.paragraph_format.space_after=Pt(4)
    for listname in ['List Bullet','List Number']:
        styles[listname].font.name='Aptos'; styles[listname].font.size=Pt(10.5); styles[listname].paragraph_format.space_after=Pt(2)
    h=sec.header.paragraphs[0]; h.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    r=h.add_run(short_header); r.font.name='Aptos'; r.font.size=Pt(8); r.font.bold=True; r.font.color.rgb=RGBColor.from_string(TEAL)
    f=sec.footer.paragraphs[0]; f.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=f.add_run('Fakultas Ekonomi dan Bisnis • Universitas Sam Ratulangi     |     Halaman '); r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string(MUTED); field(f.add_run(),'PAGE')
    d.core_properties.title=title; d.core_properties.subject='Pengantar Manajemen SMJ1161 — Ujian Akhir Semester Take-Home'; d.core_properties.author='Bahan ujian berbasis RPS Pengantar Manajemen';
    return d

def para(d, text='', bold_prefix=None, style=None, align=None, color=None, italic=False):
    p=d.add_paragraph(style=style) if style else d.add_paragraph()
    if align is not None: p.alignment=align
    if bold_prefix and text.startswith(bold_prefix):
        a=p.add_run(bold_prefix); a.bold=True; p.add_run(text[len(bold_prefix):])
    else: p.add_run(text)
    for r in p.runs:
        if color: r.font.color.rgb=RGBColor.from_string(color)
        if italic: r.italic=True
    return p

def bullet(d, text, numbered=False):
    p=d.add_paragraph(style='List Number' if numbered else 'List Bullet'); p.add_run(text); return p

def callout(d, title, body, fill=PALE):
    t=d.add_table(rows=1,cols=1); t.alignment=WD_TABLE_ALIGNMENT.CENTER; c=t.cell(0,0); shade(c,fill); margins(c,140,170,140,170)
    p=c.paragraphs[0]; r=p.add_run(title+'\n'); r.bold=True; r.font.color.rgb=RGBColor.from_string(NAVY); r.font.size=Pt(10.5)
    r=p.add_run(body); r.font.size=Pt(10); r.font.color.rgb=RGBColor.from_string(INK)
    d.add_paragraph().paragraph_format.space_after=Pt(1)

def question_block(d, no, title, coverage, prompt, parts, points='20 poin'):
    d.add_heading(f'SOAL {no} — {title}',level=2)
    p=d.add_paragraph(); p.paragraph_format.space_after=Pt(4)
    r=p.add_run('Cakupan RPS: '); r.bold=True; r.font.color.rgb=RGBColor.from_string(TEAL)
    p.add_run(coverage)
    para(d,prompt)
    for part in parts: bullet(d,part,numbered=True)
    p=d.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.RIGHT; r=p.add_run(f'Bobot: {points}'); r.bold=True; r.font.color.rgb=RGBColor.from_string(NAVY)

def style_table(table, header=True, font_size=9):
    table.alignment=WD_TABLE_ALIGNMENT.CENTER; table.style='Table Grid'
    for ri,row in enumerate(table.rows):
        if ri==0 and header: set_repeat_table_header(row)
        for cell in row.cells:
            cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; margins(cell)
            if ri==0 and header: shade(cell,TEAL)
            for p in cell.paragraphs:
                p.paragraph_format.space_after=Pt(1); p.paragraph_format.space_before=Pt(0)
                for r in p.runs:
                    r.font.size=Pt(font_size)
                    if ri==0 and header: r.bold=True; r.font.color.rgb=RGBColor.from_string(WHITE)

# Student-facing paper
exam=make_doc('Ujian Akhir Semester Take-Home — Pengantar Manajemen','UJIAN AKHIR SEMESTER • PENGANTAR MANAJEMEN')
p=exam.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_before=Pt(10)
r=p.add_run('UNIVERSITAS SAM RATULANGI\nFAKULTAS EKONOMI DAN BISNIS\nPROGRAM STUDI S1 MANAJEMEN'); r.bold=True; r.font.size=Pt(11); r.font.color.rgb=RGBColor.from_string(TEAL)
p=exam.add_paragraph(style='Title'); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run('UJIAN AKHIR SEMESTER\nTAKE-HOME')
p=exam.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('PENGANTAR MANAJEMEN  |  SMJ1161  |  3 SKS'); r.bold=True; r.font.size=Pt(12); r.font.color.rgb=RGBColor.from_string(NAVY)
p=exam.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('Semester 1  •  Program Sarjana (S1)'); r.font.size=Pt(10); r.font.color.rgb=RGBColor.from_string(MUTED)
exam.add_paragraph()
identity=exam.add_table(rows=4,cols=2); identity.style='Table Grid'; identity.alignment=WD_TABLE_ALIGNMENT.CENTER
fields=[('Nama Mahasiswa','________________________________________'),('NIM','________________________________________'),('Kelas','________________________________________'),('Tanggal dan batas pengumpulan','________________________________________')]
for i,(a,b) in enumerate(fields): identity.cell(i,0).text=a; identity.cell(i,1).text=b; margins(identity.cell(i,0)); margins(identity.cell(i,1)); shade(identity.cell(i,0),LIGHT)
exam.add_paragraph()
callout(exam,'FORMAT USULAN TAKE-HOME','Naskah ini dirancang sebagai ujian individual, berbasis kasus dan sumber terbuka. Dosen dapat mengisi tanggal, durasi/jendela pengerjaan, kanal pengumpulan, serta menyesuaikan aturan penggunaan sumber/alat bantu sebelum membagikannya.',GOLD)
exam.add_heading('Petunjuk pengerjaan',level=1)
for x in [
    'Jawab seluruh 5 soal esai. Setiap soal bernilai 20 poin; nilai maksimal 100.',
    'Kerjakan secara individual. Gunakan konsep dan istilah Pengantar Manajemen untuk menganalisis kasus, bukan hanya menyalin definisi.',
    'Panjang yang disarankan 300–500 kata per soal (di luar daftar pustaka). Jawaban perlu terstruktur, jelas, dan langsung menjawab setiap sub-pertanyaan.',
    'Ujian bersifat open-book. Gunakan minimal 3 sumber kredibel secara keseluruhan, termasuk bahan kuliah atau buku rujukan RPS. Cantumkan kutipan dalam teks dan daftar pustaka ringkas; gunakan gaya sitasi yang konsisten.',
    'Semua nama dan data kasus di bawah bersifat fiktif untuk keperluan pembelajaran. Jangan mencari atau mengarang “fakta perusahaan” di luar informasi kasus.',
    'Jaga integritas akademik: tulis dengan kata-kata sendiri, kutip gagasan/data pihak lain, dan ikuti kebijakan dosen/program studi tentang penggunaan AI atau alat bantu digital. Jika penggunaan alat bantu diizinkan, nyatakan secara singkat dan transparan.',
    'Format dokumen yang disarankan: A4, font 11–12 pt, spasi 1,15–1,5. Simpan dengan nama berkas: NIM_Nama_UAS_PengantarManajemen.',
    'Kumpulkan melalui kanal yang ditetapkan dosen sebelum batas waktu. Simpan salinan jawaban dan daftar pustaka.'
]: bullet(exam,x)
callout(exam,'KRITERIA UMUM PENILAIAN','Penguasaan konsep (30%), analisis dan penggunaan bukti kasus (30%), kelayakan serta integrasi rekomendasi (25%), dan kejelasan argumentasi serta sitasi (15%). Rincian per soal terdapat pada panduan dosen; panduan tersebut tidak dibagikan bersama naskah mahasiswa.',PALE)

exam.add_heading('Kasus terpadu: NusaRasa',level=1)
para(exam,'NusaRasa adalah usaha rintisan makanan olahan berbasis bahan lokal di Manado. Usaha ini memiliki 30 pegawai, melayani pesanan langsung dan daring, serta berencana memperluas pemasaran ke beberapa kota di Indonesia dalam enam bulan. Pemilik ingin memakai sistem pencatatan stok digital dan mempercepat pemenuhan pesanan.')
para(exam,'Dalam tiga bulan terakhir, penjualan meningkat tetapi pesanan terlambat dan beberapa produk tidak konsisten mutunya. Pegawai baru belum mendapat orientasi yang seragam. Tugas persediaan dan penanganan keluhan belum memiliki pemilik yang jelas; keputusan penting sering menunggu persetujuan pemilik. Tim pemasaran dan produksi saling menyalahkan atas janji waktu pengiriman. Informasi perubahan kerja biasanya dikirim melalui grup pesan singkat tanpa konfirmasi pemahaman. Sebagian pegawai merasa beban tambahan tidak diakui, sedangkan pemilik menilai target kerja belum tercapai. Belum ada indikator mutu dan layanan yang dipantau secara rutin.')
para(exam,'NusaRasa memiliki anggaran terbatas. Produk harus memenuhi persyaratan keamanan dan mutu yang berlaku. Pemilik ingin pertumbuhan yang berkelanjutan, perlakuan kerja yang adil, serta reputasi baik di pasar yang semakin luas.')
callout(exam,'Catatan penggunaan kasus','Gunakan hanya informasi dalam kasus. Bila membuat asumsi untuk menyusun rekomendasi, nyatakan asumsi itu, jelaskan alasannya, dan jangan menyajikannya sebagai fakta.',GOLD)

exam.add_heading('Soal esai',level=1)
question_block(exam,1,'Fondasi manajemen dan perkembangan pemikiran','Konsep dasar manajemen, teori manajemen klasik/perilaku/kontemporer, serta manajemen dalam konteks global dan Revolusi Industri 4.0 (RPS materi I–III).','Pemilik NusaRasa berpendapat bahwa “manajemen berarti memastikan pegawai bekerja lebih cepat dan mengikuti instruksi.” Evaluasilah pandangan ini dengan menggunakan konsep manajemen dan perkembangan teori yang dipelajari.',[
    'Jelaskan manajemen sebagai proses mencapai tujuan organisasi melalui fungsi-fungsi manajemen. Hubungkan secara singkat perencanaan, pengorganisasian, pengarahan, dan pengendalian dengan keadaan NusaRasa.',
    'Bandingkan kontribusi dan keterbatasan pendekatan klasik dengan pendekatan perilaku/hubungan manusiawi. Gunakan minimal dua fakta kasus.',
    'Ajukan satu prinsip pendekatan kontemporer yang relevan untuk digitalisasi dan ekspansi lintas kota. Jelaskan satu pertimbangan etis atau risiko yang perlu dikelola.'
])
question_block(exam,2,'Pengambilan keputusan dan perencanaan strategis','Tipe/proses/gaya keputusan, perencanaan, tujuan, MBO dan SWOT (RPS materi IV–VI).','NusaRasa harus memilih prioritas enam bulan ke depan dengan dana terbatas: memperbaiki konsistensi mutu, memperluas promosi digital, atau menambah kapasitas pemenuhan pesanan. Buat rekomendasi keputusan dan rencana awal yang dapat dievaluasi.',[
    'Klasifikasikan keputusan yang dihadapi dan uraikan tahapan pengambilan keputusan yang akan Anda gunakan. Sebutkan informasi penting yang masih perlu dikumpulkan.',
    'Buat SWOT ringkas: minimal dua faktor internal dan dua faktor eksternal secara keseluruhan. Tandai dengan jelas mana kekuatan/kelemahan dan peluang/ancaman, lalu turunkan satu strategi yang konsisten.',
    'Tetapkan satu tujuan enam bulan yang spesifik dan terukur, berikut indikator, penanggung jawab, dan cara meninjau kemajuan. Jelaskan bagaimana tujuan itu dapat dikelola melalui prinsip MBO tanpa mengorbankan mutu atau etika.'
])
question_block(exam,3,'Pengorganisasian, koordinasi, wewenang dan staffing','Pembagian kerja, struktur, rentang kendali, koordinasi, wewenang/delegasi, serta perencanaan SDM, rekrutmen, seleksi dan pengembangan (RPS materi VII, IX–X).','Masalah NusaRasa menunjukkan tanggung jawab persediaan, keluhan pelanggan, dan keputusan operasional belum jelas. Rancang perbaikan organisasi yang proporsional bagi usaha beranggotakan 30 pegawai.',[
    'Usulkan pembagian peran atau struktur sederhana untuk produksi/mutu, persediaan/pemenuhan pesanan, pemasaran/layanan pelanggan. Jelaskan alasan desain dan hubungan koordinasinya.',
    'Terangkan keputusan apa yang dapat didelegasikan, kepada siapa, dengan batas wewenang dan mekanisme pelaporan seperti apa. Bedakan wewenang, tanggung jawab, dan akuntabilitas.',
    'Ajukan dua langkah staffing yang paling mendesak (misalnya pemetaan kebutuhan, seleksi, orientasi, pelatihan atau penghargaan) dan jelaskan indikator bahwa langkah tersebut berhasil.'
])
question_block(exam,4,'Motivasi, komunikasi dan kepemimpinan','Teori motivasi, proses penghargaan, pembentukan perilaku dan keadilan; komunikasi interpersonal/organisasional; kepemimpinan (RPS materi XI–XIII).','Sebagian pegawai merasa beban tambahan tidak diakui; informasi perubahan hanya dibagikan lewat grup pesan; pemasaran dan produksi saling menyalahkan. Rancang pendekatan manajerial yang memperbaiki motivasi dan komunikasi, didukung perilaku kepemimpinan yang sesuai.',[
    'Gunakan minimal dua lensa teori motivasi untuk mendiagnosis situasi. Jelaskan hubungan usaha–kinerja–hasil, persepsi keadilan, atau kebutuhan yang relevan tanpa memberi label pada individu.',
    'Susun cara menyampaikan satu perubahan kerja penting: tentukan audiens, pesan inti, saluran, umpan balik/konfirmasi, dan arah komunikasi (ke bawah, ke atas, horizontal atau diagonal) yang perlu diperkuat.',
    'Jelaskan perilaku pemimpin yang akan Anda lakukan dan satu sistem penghargaan/penguatan yang adil. Sertakan satu risiko efek samping dan cara mencegahnya.'
])
question_block(exam,5,'Perubahan, budaya, konflik dan pengendalian','Pengembangan organisasi, penyebab dan pendekatan perubahan, budaya organisasi, konflik, proses pengendalian dan alat bantu (RPS materi XIV–XV).','NusaRasa mulai memakai pencatatan stok digital sambil meningkatkan konsistensi mutu dan layanan. Perubahan ini dapat memunculkan resistensi, konflik prioritas dan risiko target yang tidak seimbang. Susun rancangan implementasi dan pengendalian yang bertanggung jawab.',[
    'Identifikasi dua sumber resistensi/perubahan dan dua nilai atau kebiasaan budaya yang perlu dibangun. Jelaskan cara melibatkan pegawai dalam perubahan.',
    'Pilih satu konflik lintas fungsi dalam kasus. Jelaskan cara menangani konflik secara konstruktif dan mencegahnya berulang melalui koordinasi atau kejelasan peran.',
    'Rancang siklus pengendalian: tetapkan minimal tiga indikator yang seimbang (misalnya waktu, mutu/keamanan, layanan, atau beban/keadilan), cara membandingkan hasil dengan standar, dan tindakan koreksi bila terjadi penyimpangan.'
])

exam.add_heading('Pemeriksaan akhir sebelum dikumpulkan',level=1)
for x in ['Saya menjawab kelima soal dan semua butir di dalamnya.','Saya menghubungkan rekomendasi dengan fakta kasus dan konsep kuliah.','Saya menyatakan asumsi, mengutip sumber, dan mencantumkan daftar pustaka.','Saya memeriksa kejelasan bahasa serta mengikuti ketentuan dosen/program studi.']: bullet(exam,x)
exam_path=OUT/'UAS_Pengantar_Manajemen_Take_Home_Mahasiswa.docx'; exam.save(exam_path)

# Separate instructor answer guide
key=make_doc('Kunci Jawaban dan Rubrik — UAS Pengantar Manajemen','RAHASIA DOSEN • KUNCI UAS',True)
p=key.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run('UNIVERSITAS SAM RATULANGI\nFAKULTAS EKONOMI DAN BISNIS\nPROGRAM STUDI S1 MANAJEMEN'); r.bold=True; r.font.size=Pt(11); r.font.color.rgb=RGBColor.from_string(TEAL)
p=key.add_paragraph(style='Title'); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.add_run('KUNCI JAWABAN\nDAN RUBRIK PENILAIAN')
p=key.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('UJIAN AKHIR SEMESTER TAKE-HOME  |  PENGANTAR MANAJEMEN (SMJ1161)'); r.bold=True; r.font.size=Pt(11); r.font.color.rgb=RGBColor.from_string(NAVY)
callout(key,'DOKUMEN UNTUK DOSEN / PENGUJI — JANGAN DIBAGIKAN BERSAMA NASKAH SOAL','Panduan ini memuat arah jawaban dan pembobotan. Jawaban mahasiswa tidak harus sama dengan contoh; berikan nilai pada argumen alternatif yang logis, akurat, berbasis kasus, etis, dan didukung sumber.',GOLD)
key.add_heading('Informasi asesmen',level=1)
para(key,'Lima soal esai wajib, masing-masing 20 poin (total 100). Format take-home open-book. Cakupan disusun mengikuti RPS UAS: materi I–VII dan IX–XV; sesi VIII merupakan evaluasi/UTS, bukan topik baru. Soal 4 mengintegrasikan bahan Sub-CMPK 11 (motivasi), Sub-CMPK 12 (komunikasi), dan kepemimpinan. Sesuaikan tanggal, batas pengerjaan, kanal pengumpulan, dan ketentuan alat bantu dengan kebijakan dosen/prodi.')
key.add_heading('Prinsip penskoran umum',level=1)
for x in ['Nilai konsep dan penerapannya, bukan panjang jawaban atau kesamaan kata dengan kunci.','Terima teori/alat lain yang diajarkan atau dapat dipertanggungjawabkan, bila relevan dan diterapkan benar.','Kurangi nilai untuk klaim tanpa dasar kasus, rekomendasi yang tidak menjawab masalah, kesalahan konsep utama, atau sitasi yang tidak dapat ditelusuri.','Jangan menghukum pilihan strategi yang berbeda dari contoh apabila analisis, kelayakan, risiko dan indikatornya kuat.','Gunakan kebijakan institusi/dosen untuk integritas akademik; indikasi kemiripan atau penggunaan alat bantu perlu ditangani sesuai prosedur, bukan melalui dugaan semata.']: bullet(key,x)
callout(key,'Skala kinerja per dimensi','Penuh: tepat, rinci, terhubung ke bukti, dan logis. Sebagian besar: inti benar dengan kekurangan kecil. Terbatas: konsep disebut tetapi penerapan lemah/parsial. Minimal: klaim tidak jelas atau tidak relevan. Nol: tidak dijawab/tidak menunjukkan capaian.',PALE)

key.add_heading('Garis besar jawaban dan rubrik per soal',level=1)
key.add_heading('Soal 1 — Fondasi manajemen dan perkembangan pemikiran (20 poin)',level=2)
para(key,'Pokok jawaban yang diharapkan:')
for x in [
    'Manajemen adalah proses mencapai tujuan secara efektif dan efisien melalui orang/sumber daya; fungsi manajemen dapat dijelaskan sebagai perencanaan, pengorganisasian, pengarahan/kepemimpinan, dan pengendalian. Hubungkan dengan target ekspansi, pembagian peran, komunikasi/motivasi, serta indikator NusaRasa.',
    'Pendekatan klasik menyumbang standardisasi, efisiensi, pembagian tugas, metode kerja dan pengukuran. Keterbatasan jika diterapkan sempit: mengabaikan kebutuhan sosial, kemampuan, pengetahuan pekerja, mutu, keselamatan dan dinamika perubahan. Contoh kasus: fokus “lebih cepat” tanpa memperjelas tanggung jawab atau memastikan kualitas dapat memperbesar keterlambatan/kesalahan.',
    'Pendekatan perilaku/hubungan manusiawi mengakui relasi, komunikasi, kepemimpinan, motivasi dan kelompok kerja; keterbatasannya bila dianggap satu-satunya jawaban tanpa desain proses atau standar yang baik.',
    'Pendekatan kontemporer dapat mengintegrasikan bukti/data, adaptasi lingkungan, sistem kerja lintas fungsi, teknologi digital, orientasi pelanggan, pembelajaran dan tanggung jawab etis. Risiko terkait digitalisasi: keamanan/privasi data, kesenjangan keterampilan/akses, ketergantungan sistem, kualitas pangan atau perbedaan aturan/pasar yang perlu diverifikasi.'
]: bullet(key,x)
t=key.add_table(rows=1,cols=2); t.rows[0].cells[0].text='Dimensi'; t.rows[0].cells[1].text='Poin';
for a,b in [('Konsep/fungsi manajemen serta kaitan dengan kasus','6'),('Perbandingan klasik dan perilaku: kontribusi dan keterbatasan','8'),('Aplikasi kontemporer/global-digital dan etika','6')]:
 c=t.add_row().cells; c[0].text=a; c[1].text=b
style_table(t,font_size=9)

key.add_heading('Soal 2 — Keputusan dan perencanaan strategis (20 poin)',level=2)
para(key,'Arah jawaban yang dapat diterima:')
for x in [
    'Keputusan prioritas strategis/program lintas fungsi untuk horizon enam bulan; dapat dipandang tidak terprogram/berisiko karena keadaan baru dan pilihan berdampak luas. Mahasiswa dapat memakai proses: definisikan masalah/kriteria, kumpulkan informasi, kembangkan alternatif, evaluasi risiko-biaya, pilih, implementasikan, tinjau.',
    'Informasi yang perlu dikumpulkan misalnya tingkat keterlambatan, sumber cacat, kapasitas, biaya dan kemampuan SDM, kebutuhan pelanggan, kewajiban mutu/keamanan serta kemampuan sistem. Jangan mengarang hasil riset; tandai sebagai kebutuhan data.',
    'SWOT harus membedakan faktor internal dan eksternal. Contoh kandidat internal: kekuatan berupa produk berbasis bahan lokal/penjualan yang tumbuh (bila dianggap bukti kekuatan); kelemahan: proses mutu tidak konsisten, onboarding dan pembagian tugas belum jelas. Eksternal: peluang pemasaran digital/pasar kota lain; ancaman: persaingan, biaya logistik, perubahan preferensi, kepatuhan/keamanan. Terima pilihan lain bila logis dan jelas sebagai asumsi.',
    'Tujuan perlu spesifik, terukur, terikat waktu dan seimbang. Contoh: menurunkan keterlambatan pesanan dalam enam bulan sambil mempertahankan/meningkatkan pemenuhan standar mutu; tetapkan baseline dan target setelah data awal diperiksa. MBO melibatkan penyelarasan sasaran, tanggung jawab, peninjauan berkala dan evaluasi, bukan sekadar target sepihak.'
]: bullet(key,x)
t=key.add_table(rows=1,cols=2); t.rows[0].cells[0].text='Dimensi'; t.rows[0].cells[1].text='Poin'
for a,b in [('Klasifikasi dan proses keputusan; kebutuhan informasi','6'),('SWOT akurat dan strategi konsisten','7'),('Tujuan/indikator, tanggung jawab, review dan pagar etika','7')]: c=t.add_row().cells; c[0].text=a; c[1].text=b
style_table(t,font_size=9)

key.add_heading('Soal 3 — Pengorganisasian, koordinasi, wewenang dan staffing (20 poin)',level=2)
para(key,'Contoh arah jawaban:')
for x in [
    'Rancangan sederhana dapat menetapkan pemilik proses produksi/mutu; persediaan dan pemenuhan pesanan; pemasaran/layanan pelanggan; serta koordinator/pemilik usaha yang menetapkan kebijakan dan memantau. Struktur fungsional ringan atau tim lintas fungsi dapat diterima bila alur serah-terima dan akuntabilitasnya jelas.',
    'Koordinasi misalnya jadwal operasional bersama, standar informasi pesanan, rapat singkat antarunit, satu sumber data stok, prosedur eskalasi masalah mutu/keluhan, dan definisi siapa berwenang menghentikan produk bermasalah.',
    'Delegasi harus menyebut tugas/hasil yang diharapkan, kewenangan dan batas keputusan, sumber daya, tenggat, standar mutu/keselamatan, jalur pelaporan, dan mekanisme evaluasi. Wewenang = hak mengambil tindakan yang sah dalam peran; tanggung jawab = kewajiban melaksanakan; akuntabilitas = kewajiban menjelaskan hasil. Delegasi tidak menghapus akuntabilitas pimpinan.',
    'Staffing: memetakan beban/kompetensi; menyusun seleksi yang relevan dan adil; orientasi SOP/keamanan produk; pelatihan sistem digital; evaluasi kebutuhan tenaga; atau penghargaan sesuai kebijakan. Indikator bisa tingkat kesalahan setelah onboarding, kompetensi terverifikasi, waktu pemenuhan, atau retensi—dengan baseline yang jelas.'
]: bullet(key,x)
t=key.add_table(rows=1,cols=2); t.rows[0].cells[0].text='Dimensi'; t.rows[0].cells[1].text='Poin'
for a,b in [('Desain struktur/peran dan koordinasi','7'),('Pendelegasian, batas wewenang dan akuntabilitas','7'),('Langkah staffing serta indikator evaluasi','6')]: c=t.add_row().cells; c[0].text=a; c[1].text=b
style_table(t,font_size=9)

key.add_heading('Soal 4 — Motivasi, komunikasi dan kepemimpinan (20 poin)',level=2)
para(key,'Pokok jawaban yang diharapkan:')
for x in [
    'Diagnosis tidak menyimpulkan pegawai malas. Teori harapan: cek apakah usaha dapat menjadi kinerja (pelatihan/alat/kejelasan), kinerja terhubung pada hasil (janji/pengukuran konsisten), dan hasil bernilai bagi pegawai. Teori keadilan: cek persepsi kontribusi dan hasil, kriteria, proses, perlakuan. Alternatif relevan: Herzberg, kebutuhan, penetapan tujuan, penguatan, atau motivasi intrinsik.',
    'Komunikasi perubahan perlu audiens/pihak terdampak, apa-mengapa-kapan-siapa-bagaimana, saluran yang tepat (dokumen resmi disertai pengarahan/dialog untuk perubahan kompleks), ruang tanya dan konfirmasi pemahaman; jelaskan arah yang diperkuat. Untuk koordinasi konflik: horizontal antara pemasaran dan produksi; umpan balik ke atas perlu aman.',
    'Kepemimpinan dapat menunjukkan mendengar aktif, kejelasan prioritas, keteladanan, dukungan, pelibatan dan tindak lanjut. Penghargaan dapat mengakui kualitas, kolaborasi, pelatihan rekan atau layanan—not volume saja. Hindari janji yang tak bisa dipenuhi, favoritisme, target yang mendorong jalan pintas atau membuka informasi pribadi.',
    'Sertakan indikator dan pagar: ketepatan/kelengkapan pesanan, kepuasan, persepsi keadilan/umpan balik, atau pelatihan selesai; pantau efek samping terhadap mutu, beban kerja dan keselamatan.'
]: bullet(key,x)
t=key.add_table(rows=1,cols=2); t.rows[0].cells[0].text='Dimensi'; t.rows[0].cells[1].text='Poin'
for a,b in [('Diagnosis dengan ≥2 lensa motivasi','7'),('Rencana komunikasi (audiens, pesan, saluran, umpan balik/arah)','6'),('Perilaku kepemimpinan, penghargaan adil dan mitigasi risiko','7')]: c=t.add_row().cells; c[0].text=a; c[1].text=b
style_table(t,font_size=9)

key.add_heading('Soal 5 — Perubahan, budaya, konflik dan pengendalian (20 poin)',level=2)
para(key,'Contoh jawaban yang memadai:')
for x in [
    'Sumber resistensi dapat berupa ketidakjelasan manfaat, takut salah/kehilangan kendali, kurang keterampilan digital, perubahan beban, kurang pelibatan atau pengalaman perubahan sebelumnya. Nilai budaya yang membantu: mutu dan keamanan, keterbukaan melaporkan masalah, belajar, kerja lintas fungsi, layanan pelanggan, dan perlakuan hormat. Perlu komunikasi tujuan, pelatihan, uji coba, dukungan dan umpan balik.',
    'Konflik pemasaran–produksi dapat ditangani dengan menyepakati data kapasitas, janji layanan, pemilik keputusan dan prosedur eskalasi; fasilitasi dialog berbasis fakta; klarifikasi tujuan bersama. Bukan menyalahkan personal atau membungkam perbedaan.',
    'Siklus kontrol: tetapkan standar/baseline, ukur hasil, bandingkan dengan target, analisis selisih/akar masalah, lakukan koreksi dan tindak lanjut. Indikator seimbang meliputi keterlambatan/lead time, mutu/keamanan dan keluhan pelanggan; dapat pula beban kerja atau keadilan. Jelaskan definisi, frekuensi, pemilik data dan tindakan jika menyimpang.',
    'Indikator harus berada pada lingkup pengaruh wajar, memakai sumber data yang konsisten, dan tidak mendorong manipulasi. Gunakan kontrol kualitatif/kuantitatif serta perlindungan privasi; peninjauan untuk perbaikan, bukan semata hukuman.'
]: bullet(key,x)
t=key.add_table(rows=1,cols=2); t.rows[0].cells[0].text='Dimensi'; t.rows[0].cells[1].text='Poin'
for a,b in [('Analisis perubahan, resistensi, budaya dan pelibatan','7'),('Penanganan konflik dan pencegahan berulang','5'),('Siklus kontrol, indikator seimbang dan tindakan koreksi','8')]: c=t.add_row().cells; c[0].text=a; c[1].text=b
style_table(t,font_size=9)

key.add_heading('Rekomendasi interpretasi nilai',level=1)
t=key.add_table(rows=1,cols=3); t.rows[0].cells[0].text='Rentang'; t.rows[0].cells[1].text='Interpretasi'; t.rows[0].cells[2].text='Gambaran umum'
for a,b,c in [('18–20','Sangat baik','Konsep akurat, analisis kasus mendalam, usulan terukur dan etis.'),('15–17','Baik','Konsep dan aplikasi tepat; ada kekurangan kecil pada detail/indikator.'),('11–14','Cukup','Pemahaman dasar tampak, tetapi analisis atau integrasi masih terbatas.'),('6–10','Perlu perbaikan','Jawaban parsial, banyak klaim umum atau hubungan dengan kasus lemah.'),('0–5','Belum tercapai','Tidak menjawab pokok soal atau terdapat miskonsepsi mendasar.')]:
    row=t.add_row().cells; row[0].text=a; row[1].text=b; row[2].text=c
style_table(t,font_size=8.5)
key.add_heading('Catatan rujukan dan administrasi',level=1)
para(key,'Cakupan mengacu pada RPS Pengantar Manajemen SMJ1161 Universitas Sam Ratulangi (17 Oktober 2025), khususnya deskripsi UAS minggu ke-16: Materi I–VII dan IX–XV. Rujukan kuliah utama dalam RPS mencakup Stoner & Wankel, Robbins & Coulter, Hill & McShane, Schermerhorn, serta Handoko. Dosen dapat memperbarui daftar rujukan sesuai edisi yang tersedia, memberi bobot/format sitasi yang ditetapkan program studi, dan menyesuaikan pertanyaan dengan materi yang benar-benar telah diajarkan.')
key_path=OUT/'Kunci_Jawaban_Rubrik_UAS_Pengantar_Manajemen_Dosen.docx'; key.save(key_path)
print(exam_path); print(key_path)
