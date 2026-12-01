from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path

OUT=Path(__file__).parent
NAVY='102A43'; TEAL='0E7490'; INK='263746'; MUTED='60717D'; PALE='EAF3F5'; LIGHT='F2F5F7'; GOLD='FFF1D6'; WHITE='FFFFFF'
def shade(cell,color):
    pr=cell._tc.get_or_add_tcPr(); sh=OxmlElement('w:shd'); sh.set(qn('w:fill'),color); pr.append(sh)
def margins(cell,top=100,start=110,bottom=100,end=110):
    pr=cell._tc.get_or_add_tcPr(); m=OxmlElement('w:tcMar')
    for k,v in [('top',top),('start',start),('bottom',bottom),('end',end)]:
        e=OxmlElement('w:'+k); e.set(qn('w:w'),str(v)); e.set(qn('w:type'),'dxa'); m.append(e)
    pr.append(m)
def set_repeat(row):
    pr=row._tr.get_or_add_trPr(); e=OxmlElement('w:tblHeader'); e.set(qn('w:val'),'true'); pr.append(e)
def page_field(run):
    for typ,val in [('begin',None),('instr','PAGE'),('separate',None),('text','1'),('end',None)]:
        e=OxmlElement('w:fldChar' if typ in ['begin','separate','end'] else ('w:instrText' if typ=='instr' else 'w:t'))
        if typ in ['begin','separate','end']: e.set(qn('w:fldCharType'),typ)
        else: e.text=val
        run._r.append(e)
def doc_base(title,header):
    d=Document(); sec=d.sections[0]; sec.top_margin=Inches(.68); sec.bottom_margin=Inches(.68); sec.left_margin=Inches(.78); sec.right_margin=Inches(.78)
    st=d.styles['Normal']; st.font.name='Aptos'; st.font.size=Pt(10.5); st.font.color.rgb=RGBColor.from_string(INK); st._element.rPr.rFonts.set(qn('w:eastAsia'),'Aptos'); st.paragraph_format.space_after=Pt(5); st.paragraph_format.line_spacing=1.08
    for name,size,col in [('Title',25,NAVY),('Heading 1',17,NAVY),('Heading 2',13,TEAL),('Heading 3',11,'6750A4')]:
        s=d.styles[name]; s.font.name='Aptos Display'; s.font.size=Pt(size); s.font.bold=True; s.font.color.rgb=RGBColor.from_string(col); s._element.rPr.rFonts.set(qn('w:eastAsia'),'Aptos Display'); s.paragraph_format.space_before=Pt(10); s.paragraph_format.space_after=Pt(4)
    for name in ['List Bullet','List Number']:
        d.styles[name].font.name='Aptos'; d.styles[name].font.size=Pt(10.5); d.styles[name].paragraph_format.space_after=Pt(2)
    p=sec.header.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.RIGHT; r=p.add_run(header); r.font.size=Pt(8); r.font.bold=True; r.font.color.rgb=RGBColor.from_string(TEAL)
    p=sec.footer.paragraphs[0]; p.alignment=WD_ALIGN_PARAGRAPH.CENTER; r=p.add_run('Fakultas Ekonomi dan Bisnis • Universitas Sam Ratulangi  |  Halaman '); r.font.size=Pt(8); r.font.color.rgb=RGBColor.from_string(MUTED); page_field(p.add_run())
    d.core_properties.title=title; d.core_properties.subject='Pengantar Manajemen SMJ1161 — UAS Take-Home, materi pertemuan 9–15'; d.core_properties.author='Bahan ujian berbasis RPS Pengantar Manajemen'
    return d
def para(d,text='',style=None,align=None,bold=False):
    p=d.add_paragraph(style=style) if style else d.add_paragraph()
    if align is not None:p.alignment=align
    r=p.add_run(text); r.bold=bold; return p
def bullet(d,text,numbered=False):
    p=d.add_paragraph(style='List Number' if numbered else 'List Bullet'); p.add_run(text); return p
def box(d,title,body,fill=PALE):
    t=d.add_table(rows=1,cols=1); c=t.cell(0,0); shade(c,fill); margins(c,140,170,140,170)
    p=c.paragraphs[0]; r=p.add_run(title+'\n'); r.bold=True; r.font.color.rgb=RGBColor.from_string(NAVY); p.add_run(body)
    d.add_paragraph().paragraph_format.space_after=Pt(1)
def table_style(t,fontsize=9):
    t.style='Table Grid'; t.alignment=WD_TABLE_ALIGNMENT.CENTER
    for i,row in enumerate(t.rows):
        if i==0:set_repeat(row)
        for c in row.cells:
            c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER; margins(c)
            if i==0:shade(c,TEAL)
            for p in c.paragraphs:
                p.paragraph_format.space_after=Pt(1)
                for r in p.runs:
                    r.font.size=Pt(fontsize)
                    if i==0:r.bold=True;r.font.color.rgb=RGBColor.from_string(WHITE)
def qblock(d,n,title,coverage,prompt,parts):
    d.add_heading(f'SOAL {n} — {title}',level=2)
    p=d.add_paragraph(); r=p.add_run('Cakupan RPS: ');r.bold=True;r.font.color.rgb=RGBColor.from_string(TEAL);p.add_run(coverage)
    para(d,prompt)
    for part in parts:bullet(d,part,True)
    p=d.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.RIGHT;r=p.add_run('Bobot: 20 poin');r.bold=True;r.font.color.rgb=RGBColor.from_string(NAVY)

# Naskah mahasiswa
exam=doc_base('UAS Revisi Pertemuan 9–15 — Pengantar Manajemen','UAS TAKE-HOME • REVISI CAKUPAN PERTEMUAN 9–15')
p=exam.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
r=p.add_run('UNIVERSITAS SAM RATULANGI\nFAKULTAS EKONOMI DAN BISNIS\nPROGRAM STUDI S1 MANAJEMEN');r.bold=True;r.font.size=Pt(11);r.font.color.rgb=RGBColor.from_string(TEAL)
p=exam.add_paragraph(style='Title');p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run('UJIAN AKHIR SEMESTER\nTAKE-HOME')
p=exam.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=p.add_run('PENGANTAR MANAJEMEN  |  SMJ1161  |  3 SKS');r.bold=True;r.font.size=Pt(12);r.font.color.rgb=RGBColor.from_string(NAVY)
p=exam.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=p.add_run('REVISI CAKUPAN: MATERI PERTEMUAN 9–15');r.bold=True;r.font.size=Pt(10);r.font.color.rgb=RGBColor.from_string('B64645')
t=exam.add_table(rows=4,cols=2);t.style='Table Grid'
for i,(a,b) in enumerate([('Nama Mahasiswa','________________________________________'),('NIM / Kelas','________________________________________'),('Tanggal ujian','________________________________________'),('Batas pengumpulan','________________________________________')]):
    t.cell(i,0).text=a;t.cell(i,1).text=b;shade(t.cell(i,0),LIGHT);margins(t.cell(i,0));margins(t.cell(i,1))
box(exam,'CAKUPAN UJIAN INI','Hanya mencakup RPS pertemuan 9 sampai 15: koordinasi dan wewenang; staffing; motivasi; komunikasi; kepemimpinan; pengembangan organisasi, budaya dan konflik; serta pengendalian. Materi pertemuan 1–7 tidak menjadi cakupan soal revisi ini.',GOLD)
exam.add_heading('Petunjuk pengerjaan',level=1)
for x in [
    'Jawab seluruh 5 soal esai. Bobot setiap soal 20 poin; nilai maksimal 100.',
    'Ujian take-home individual dan open-book. Analisis kasus dengan konsep kuliah; jangan hanya menyalin definisi.',
    'Panjang jawaban yang disarankan 300–500 kata per soal (di luar daftar pustaka). Pastikan semua butir dalam soal terjawab.',
    'Gunakan minimal 3 sumber kredibel secara keseluruhan, termasuk bahan kuliah atau buku rujukan RPS. Cantumkan sitasi dalam teks dan daftar pustaka ringkas secara konsisten.',
    'Kasus bersifat fiktif. Gunakan fakta yang tersedia; jika perlu berasumsi, sebutkan sebagai asumsi dan jelaskan alasannya.',
    'Tulis dengan kata-kata sendiri dan ikuti kebijakan dosen/prodi tentang penggunaan AI atau alat bantu digital. Jika penggunaannya diizinkan, nyatakan secara singkat dan transparan.',
    'Format disarankan A4, font 11–12 pt, spasi 1,15–1,5. Nama berkas: NIM_Nama_UAS_PengantarManajemen_Revisi9-15.',
    'Kumpulkan melalui kanal dan sebelum batas waktu yang ditetapkan dosen.'
]:bullet(exam,x)
box(exam,'KRITERIA UMUM','Penguasaan konsep, analisis berbasis fakta kasus, kelayakan rekomendasi, etika, serta kejelasan argumentasi dan sitasi. Rincian pembobotan tersedia pada dokumen kunci jawaban dosen yang terpisah.',PALE)
exam.add_heading('Kasus terpadu: NusaRasa',level=1)
para(exam,'NusaRasa adalah usaha makanan olahan berbasis bahan lokal di Manado dengan 30 pegawai. Usaha ini melayani pesanan langsung dan daring, serta sedang menyiapkan perluasan pemasaran ke beberapa kota di Indonesia. Dalam enam bulan ke depan, pemilik ingin menerapkan pencatatan persediaan digital dan memperbaiki konsistensi mutu serta ketepatan pemenuhan pesanan. Anggaran dan waktu pelatihan terbatas.')
para(exam,'Saat ini, pembagian tugas persediaan dan penanganan keluhan belum jelas. Keputusan operasional penting sering menunggu pemilik. Tim pemasaran dan produksi berbeda pendapat tentang janji waktu pengiriman kepada pelanggan. Pegawai baru mendapat orientasi yang tidak seragam; beberapa belum terampil menggunakan sistem digital. Sejumlah pegawai merasa beban tambahan dan kegiatan melatih rekan tidak dihargai. Informasi perubahan biasanya dikirim ke grup pesan singkat tanpa konfirmasi pemahaman, dan sebagian staf enggan menyampaikan masalah kepada atasan. Belum ada ukuran kinerja yang ditinjau secara teratur.')
para(exam,'Pemilik ingin perubahan berhasil tanpa mengurangi mutu dan keamanan produk, serta ingin menjaga perlakuan kerja yang adil dan reputasi organisasi.')
box(exam,'Gunakan kasus secara cermat','Jangan menambahkan fakta perusahaan yang tidak tersedia. Rekomendasi boleh memakai asumsi, tetapi harus dinyatakan secara terbuka.',GOLD)
exam.add_heading('Soal esai',level=1)
qblock(exam,1,'Koordinasi, wewenang dan pendelegasian','Pertemuan 9: kebutuhan dan mekanisme koordinasi; hambatan koordinasi; wewenang, kekuasaan/pengaruh, lini-staf, konflik lini-staf, delegasi efektif dan hambatan delegasi.','Ketidakjelasan tugas persediaan, keluhan, dan keputusan operasional menghambat NusaRasa. Analisis ketergantungan kerja antarfungsi dan rancang mekanisme koordinasi serta pembagian wewenang yang sesuai untuk organisasi kecil.',[
    'Identifikasi dua kebutuhan koordinasi dan dua potensi hambatan koordinasi dalam kasus. Usulkan minimal dua mekanisme koordinasi (misalnya prosedur, rapat singkat, sistem informasi bersama, atau peran penghubung) dan jelaskan kapan digunakan.',
    'Bedakan wewenang formal dengan kekuasaan/pengaruh. Usulkan pembagian keputusan yang tetap membedakan peran lini dan staf/pendukung bila relevan, termasuk cara mengurangi konflik di antara keduanya.',
    'Pilih satu keputusan yang layak didelegasikan. Jelaskan penerima, hasil yang diharapkan, batas kewenangan, sumber daya, akuntabilitas, tindak lanjut, serta satu hambatan delegasi dan cara mengatasinya.'
])
qblock(exam,2,'Staffing dan motivasi kerja','Pertemuan 10–11: perencanaan SDM, rekrutmen/seleksi, orientasi, pelatihan/pengembangan, penghargaan; pandangan/model dan teori motivasi, pembentukan perilaku, teori keadilan.','NusaRasa perlu menjalankan sistem persediaan digital dan menjaga mutu, sementara pelatihan terbatas dan sebagian pegawai merasa kontribusinya kurang diakui. Susun intervensi staffing dan motivasi yang realistis serta adil.',[
    'Uraikan urutan tiga langkah staffing yang paling penting sebelum dan sesudah sistem digital diterapkan, mulai dari kebutuhan kompetensi hingga orientasi/pelatihan atau pengembangan. Sebutkan indikator keberhasilannya.',
    'Gunakan minimal dua teori/lensa motivasi untuk menjelaskan apa yang perlu diperiksa (contoh: harapan, keadilan, Herzberg, kebutuhan, atau penguatan). Hubungkan analisis dengan fakta kasus.',
    'Rancang satu sistem penghargaan atau penguatan yang mengakui perilaku kerja yang diinginkan, misalnya mutu, ketepatan, berbagi pengetahuan atau layanan. Jelaskan cara menjaga transparansi, keadilan, dan mencegah efek samping.'
])
qblock(exam,3,'Komunikasi dan kepemimpinan','Pertemuan 12–13: pengertian, interpersonal dan organisasional; arah komunikasi; teori kepemimpinan dan isu terkini.','Informasi perubahan NusaRasa tersebar di grup pesan tanpa konfirmasi, sebagian staf enggan bertanya, dan pemasaran-produksi berkonflik soal janji pengiriman. Rancang pendekatan komunikasi dan kepemimpinan untuk memperbaiki situasi.',[
    'Jelaskan bagaimana pesan perubahan seharusnya dikomunikasikan: tujuan, audiens, isi penting, saluran, umpan balik/konfirmasi, serta arus yang harus diperkuat (ke bawah, ke atas, horizontal, atau kombinasi).',
    'Pilih satu teori/pendekatan kepemimpinan yang relevan (misalnya perilaku, situasional/kontingensi, transformasional, atau pendekatan lain yang telah dipelajari). Jelaskan perilaku konkret pemimpin yang akan dilakukan dan alasan kesesuaiannya.',
    'Jelaskan dua cara membuat komunikasi interpersonal dan iklim penyampaian risiko lebih terbuka, hormat, dan efektif, termasuk satu cara menilai apakah perbaikan terjadi.'
])
qblock(exam,4,'Pengembangan organisasi, budaya dan konflik','Pertemuan 14: kekuatan penyebab perubahan; pendekatan struktural/teknologi; budaya organisasi; definisi, jenis, pengelolaan dan penyelesaian konflik.','Penerapan pencatatan digital mengubah kebiasaan kerja dan kemungkinan menambah ketegangan antara pemasaran dan produksi. Buat rencana perubahan organisasi yang mempertimbangkan manusia, struktur, teknologi, budaya, serta konflik.',[
    'Identifikasi dua kekuatan pendorong dan dua kemungkinan sumber resistensi terhadap perubahan. Susun urutan implementasi yang mencakup komunikasi, pelibatan, penyesuaian struktur/proses, dukungan keterampilan, dan evaluasi.',
    'Sebutkan dua nilai/budaya kerja yang perlu diperkuat agar mutu, pembelajaran, dan kolaborasi lintas fungsi terjaga. Jelaskan contoh perilaku yang menunjukkan nilai tersebut.',
    'Analisis konflik pemasaran-produksi: tentukan jenis/sumber konflik dan usulkan proses penyelesaian yang konstruktif, termasuk kesepakatan pencegahan konflik berulang.'
])
qblock(exam,5,'Pengendalian manajemen','Pertemuan 15: pengertian, pentingnya, tahapan proses, kaitan perencanaan/pengendalian, alat bantu, karakteristik pengendalian efektif, metode kuantitatif dan kualitatif.','Pemilik ingin mengetahui apakah perubahan di NusaRasa berhasil tanpa menciptakan tekanan yang merusak mutu, keselamatan, atau keadilan. Rancang sistem pengendalian sederhana untuk enam bulan pertama.',[
    'Jelaskan tahapan pengendalian dari penetapan standar sampai tindakan koreksi dan umpan balik ke perencanaan. Tunjukkan siapa yang meninjau hasil dan seberapa sering secara wajar.',
    'Tetapkan minimal tiga indikator yang seimbang untuk ketepatan pemenuhan, mutu/keamanan, dan faktor manusia atau layanan. Untuk masing-masing, jelaskan sumber data/standar serta risiko bila indikator dipakai sendirian.',
    'Pilih satu metode kuantitatif dan satu kualitatif yang sesuai. Jelaskan bagaimana sistem dibuat akurat, tepat waktu, dapat dipahami, adil, dan dipakai untuk perbaikan—bukan hanya menghukum.'
])
exam.add_heading('Pemeriksaan akhir',level=1)
for x in ['Saya menjawab kelima soal dan semua sub-pertanyaan.','Setiap analisis hanya menggunakan cakupan pertemuan 9–15.','Saya menghubungkan konsep dengan bukti kasus, menyatakan asumsi, dan mencantumkan sumber.','Saya memeriksa kejelasan bahasa serta mengikuti aturan dosen/prodi.']:bullet(exam,x)
exam_path=OUT/'UAS_Revisi_Pertemuan_9-15_Pengantar_Manajemen_Mahasiswa.docx';exam.save(exam_path)

# Kunci dan rubrik dosen — file terpisah
key=doc_base('Kunci Jawaban dan Rubrik UAS Revisi Pertemuan 9–15','RAHASIA DOSEN • UAS REVISI 9–15')
p=key.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=p.add_run('UNIVERSITAS SAM RATULANGI\nFAKULTAS EKONOMI DAN BISNIS\nPROGRAM STUDI S1 MANAJEMEN');r.bold=True;r.font.size=Pt(11);r.font.color.rgb=RGBColor.from_string(TEAL)
p=key.add_paragraph(style='Title');p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.add_run('KUNCI JAWABAN\nDAN RUBRIK PENILAIAN')
p=key.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER;r=p.add_run('UAS TAKE-HOME • PENGANTAR MANAJEMEN • REVISI PERTEMUAN 9–15');r.bold=True;r.font.size=Pt(11);r.font.color.rgb=RGBColor.from_string(NAVY)
box(key,'RAHASIA DOSEN/PENGUJI — JANGAN DIBAGIKAN BERSAMA NASKAH MAHASISWA','Kunci ini memuat arah jawaban dan pembobotan. Jawaban alternatif dapat memperoleh nilai penuh jika konsepnya tepat, didukung fakta kasus, logis, layak dan etis.',GOLD)
key.add_heading('Batas cakupan dan prinsip penskoran',level=1)
para(key,'Kunci ini hanya mencakup RPS pertemuan 9–15: (9) koordinasi dan wewenang; (10) staffing; (11) motivasi; (12) komunikasi; (13) kepemimpinan; (14) pengembangan organisasi, budaya dan konflik; (15) pengendalian. Soal pertemuan 1–8 tidak termasuk revisi ini. Lima soal wajib, 20 poin setiap soal, total 100.')
for x in ['Nilai penalaran dan penerapan, bukan kecocokan kata dengan contoh jawaban.','Terima strategi atau teori lain yang relevan dan benar. Jika mahasiswa mengajukan asumsi, nilai apakah asumsi dinyatakan dan digunakan secara konsisten.','Kurangi nilai bila jawaban hanya berisi definisi, tidak memakai fakta kasus, atau menyarankan tindakan tanpa tanggung jawab/indikator yang jelas.','Jangan menetapkan satu opsi manajerial sebagai satu-satunya jawaban. Pertimbangkan konteks organisasi kecil, anggaran terbatas, mutu dan keamanan produk, keadilan, serta kelayakan implementasi.']:bullet(key,x)

def rubric(title,coverage,expected,rows):
    key.add_heading(title,level=2)
    p=key.add_paragraph();r=p.add_run('Cakupan: ');r.bold=True;r.font.color.rgb=RGBColor.from_string(TEAL);p.add_run(coverage)
    para(key,'Pokok jawaban yang diharapkan:')
    for item in expected:bullet(key,item)
    t=key.add_table(rows=1,cols=2);t.rows[0].cells[0].text='Dimensi penilaian';t.rows[0].cells[1].text='Poin'
    for a,b in rows:
        c=t.add_row().cells;c[0].text=a;c[1].text=str(b)
    table_style(t,9)

rubric('Soal 1 — Koordinasi, wewenang dan pendelegasian','Pertemuan 9',[
    'Kebutuhan koordinasi: kesesuaian janji penjualan dengan kapasitas produksi; pembaruan stok lintas fungsi; penanganan keluhan dan eskalasi isu mutu. Hambatan: peran kabur, informasi terlambat, keputusan terpusat, prioritas unit berbeda.',
    'Mekanisme dapat berupa SOP/standar serah-terima, sistem stok bersama, rapat koordinasi singkat, pemilik proses/penghubung, jalur eskalasi, atau jadwal produksi-pemasaran. Jawaban menjelaskan alasan, bukan hanya daftar.',
    'Wewenang formal berasal dari posisi/delegasi; kekuasaan/pengaruh adalah kemampuan memengaruhi tindakan/sumber daya dan dapat bersumber dari keahlian atau relasi. Struktur lini dan staf dapat disederhanakan: lini bertanggung jawab pada operasi/hasil, fungsi pendukung memberi keahlian/saran; batas konsultasi dan keputusan perlu jelas.',
    'Delegasi efektif menetapkan hasil/tugas, orang yang kompeten, batas keputusan, sumber daya, standar, waktu pelaporan dan akuntabilitas. Hambatan seperti takut kehilangan kontrol, kurang kepercayaan/kompetensi atau wewenang tidak sepadan diatasi dengan pelatihan, kejelasan batas, dukungan dan tinjauan berkala.'
],[('Analisis kebutuhan/hambatan koordinasi dan mekanismenya',7),('Pembedaan wewenang/kekuasaan serta lini-staf',6),('Rancangan delegasi, batas, akuntabilitas dan solusi hambatan',7)])
rubric('Soal 2 — Staffing dan motivasi kerja','Pertemuan 10–11',[
    'Urutan staffing dapat dimulai dengan memetakan pekerjaan/kompetensi dan beban; menetapkan kebutuhan SDM; merekrut/menyeleksi dengan kriteria relevan; memberi orientasi; melatih sistem, prosedur mutu dan keselamatan; kemudian memberi pengembangan serta penghargaan. Tidak semua langkah harus dipilih bila prioritas dan urutan dijelaskan.',
    'Lensa harapan: cek apakah pegawai punya kemampuan/alat untuk mencapai kinerja, apakah kinerja benar-benar terhubung pada hasil, dan apakah hasil bernilai. Lensa keadilan: bandingkan kontribusi dan hasil, serta periksa proses dan perlakuan. Alternatif seperti Herzberg, kebutuhan, penetapan tujuan, teori penguatan diterima jika diterapkan akurat.',
    'Sistem penghargaan perlu kriteria transparan, bukti terukur, konsistensi, perhatian pada kontribusi mentoring/kolaborasi/mutu, serta pertimbangan preferensi yang wajar. Pembentukan perilaku memberi penguatan tepat waktu untuk perilaku yang diinginkan; jangan hanya mengukur kecepatan/kuantitas hingga mendorong jalan pintas.',
    'Indikator dapat berupa penyelesaian pelatihan dengan demonstrasi kompetensi, kesalahan stok, ketepatan order, kepuasan, atau persepsi keadilan. Hindari klaim bahwa satu hadiah memotivasi semua orang.'
],[('Rencana staffing yang berurutan dan indikator',7),('Diagnosis motivasi memakai minimal dua lensa',7),('Penghargaan/penguatan yang adil dan mitigasi efek samping',6)])
rubric('Soal 3 — Komunikasi dan kepemimpinan','Pertemuan 12–13',[
    'Pesan perubahan menyatakan tujuan, apa yang berubah, siapa terdampak, kapan, langkah, pemilik bantuan dan standar; saluran tertulis resmi dapat disertai pengarahan/dialog untuk tanya jawab. Konfirmasi melalui parafrase, contoh penggunaan atau umpan balik, bukan hanya status “dibaca”.',
    'Arah yang relevan: ke bawah untuk kebijakan/prosedur; ke atas untuk masalah/risiko dengan iklim aman; horizontal untuk koordinasi pemasaran-produksi; mungkin diagonal bila lintas tingkat dan fungsi. Saluran dipilih menurut kompleksitas, urgensi, privasi dan kebutuhan dokumentasi.',
    'Teori kepemimpinan yang dipilih harus dijelaskan singkat lalu diterjemahkan ke perilaku. Contoh: pendekatan situasional menyesuaikan arahan/dukungan dengan kompetensi dan kesiapan; transformasional mengartikulasikan tujuan bersama dan mendorong pembelajaran; pendekatan perilaku menekankan dukungan dan struktur tugas. Terima teori lain yang telah diajarkan.',
    'Komunikasi interpersonal yang efektif meliputi mendengarkan aktif, pertanyaan klarifikasi, umpan balik spesifik/faktual, bahasa hormat dan tindak lanjut; iklim terbuka mensyaratkan respons tanpa pembalasan dan saluran eskalasi. Indikator bisa kecepatan resolusi pertanyaan, kesalahan akibat salah paham, atau masukan staf.'
],[('Rancangan pesan, saluran, arah dan konfirmasi',8),('Pemilihan teori kepemimpinan dan perilaku terapan',7),('Keterbukaan interpersonal, etika dan evaluasi',5)])
rubric('Soal 4 — Pengembangan organisasi, budaya dan konflik','Pertemuan 14',[
    'Pendorong perubahan: digitalisasi, ekspansi, kebutuhan ketepatan, mutu atau pelanggan. Resistensi mungkin muncul dari kecemasan teknologi, beban tambahan, kurang keterampilan, ketidakjelasan manfaat/kuasa, atau pengalaman perubahan. Rencana bertahap dapat mencakup penjelasan, pelibatan, pelatihan, uji coba, dukungan dan peninjauan.',
    'Nilai budaya yang mungkin: orientasi mutu/keamanan, kolaborasi lintas fungsi, pembelajaran, keterbukaan melaporkan kesalahan dan layanan. Jawaban menyebut perilaku nyata yang memperkuat nilai, bukan slogan saja.',
    'Konflik pemasaran-produksi dapat bersumber dari ketergantungan tugas dan sasaran berbeda; dapat bersifat tugas/proses, dan bila personal perlu diredakan. Solusi: data kapasitas bersama, standar janji layanan, forum dialog/fasilitasi, tujuan bersama, pemilik keputusan dan eskalasi. Tentukan tindakan pencegahan konflik berulang.'
],[('Pendorong/resistensi serta langkah perubahan dan pelibatan',7),('Budaya yang diinginkan beserta perilaku pendukung',5),('Diagnosis konflik dan penyelesaian/pencegahannya',8)])
rubric('Soal 5 — Pengendalian manajemen','Pertemuan 15',[
    'Siklus: tetapkan standar/target dan tanggung jawab; ukur hasil aktual; bandingkan dengan standar; analisis penyimpangan/penyebab; lakukan koreksi dan tindak lanjut; gunakan pembelajaran untuk memperbarui perencanaan. Frekuensi review disesuaikan risiko dan kemampuan tim.',
    'Indikator seimbang: waktu pemenuhan/keterlambatan; tingkat kesesuaian mutu dan keamanan/keluhan; serta indikator layanan atau manusia seperti penyelesaian pelatihan, beban kerja atau persepsi keadilan. Definisikan sumber, pemilik, baseline dan batas mutu. Jelaskan risiko mengukur satu dimensi saja.',
    'Metode kuantitatif dapat berupa dashboard stok, tingkat cacat, ketepatan waktu atau daftar periksa angka. Metode kualitatif dapat berupa audit proses, wawancara/umpan balik, observasi atau tinjauan keluhan. Pilihan lain diterima jika sesuai tujuan.',
    'Pengendalian efektif akurat, tepat waktu, ekonomis, mudah dipahami, fokus pada titik kritis, fleksibel, dapat ditindaklanjuti, dan adil. Kontrol dipakai untuk tindakan koreksi/pembelajaran, bukan semata menyalahkan; jaga privasi dan hindari target yang memicu manipulasi.'
],[('Urutan proses kontrol, tanggung jawab dan umpan balik',6),('Indikator seimbang, definisi dan risiko ukuran tunggal',7),('Metode kuantitatif dan kualitatif yang sesuai',3),('Karakteristik kontrol efektif, koreksi dan etika',4)])
key.add_heading('Interpretasi nilai per soal',level=1)
t=key.add_table(rows=1,cols=3);t.rows[0].cells[0].text='Nilai';t.rows[0].cells[1].text='Kategori';t.rows[0].cells[2].text='Deskripsi'
for vals in [('18–20','Sangat baik','Konsep akurat, analisis kasus kuat, rekomendasi terukur dan etis.'),('15–17','Baik','Inti konsep dan aplikasi tepat; ada kekurangan kecil.'),('11–14','Cukup','Pemahaman dasar tampak, analisis/integrasi terbatas.'),('6–10','Perlu perbaikan','Jawaban parsial; hubungan konsep-kasus lemah.'),('0–5','Belum tercapai','Tidak menjawab inti atau miskonsepsi mendasar.')]:
    c=t.add_row().cells
    for i,v in enumerate(vals):c[i].text=v
table_style(t,8.5)
key.add_heading('Rujukan administratif',level=1)
para(key,'Acuan: RPS Pengantar Manajemen SMJ1161 Universitas Sam Ratulangi (17 Oktober 2025), khususnya pertemuan 9–15 dan bahan kajian yang tercantum untuk koordinasi/wewenang, staffing, motivasi, komunikasi, kepemimpinan, perubahan/budaya/konflik, serta pengendalian. Daftar pustaka pada kertas ujian dan edisi bacaan dapat disesuaikan dengan sumber yang benar-benar digunakan dalam kelas.')
key_path=OUT/'Kunci_Jawaban_Rubrik_UAS_Revisi_Pertemuan_9-15_Dosen.docx';key.save(key_path)
print(exam_path);print(key_path)
