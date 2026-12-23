import webnav
# -*- coding: utf-8 -*-
import os, io, base64, re, sys, html, subprocess, datetime
from PIL import Image
ROOT=os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0,ROOT)
from content1 import B1,B2
from content2 import B3,B4,B5
from content3 import B6,B7,B8
from content4 import B9
CH=[B1,B2,B3,B4,B5,B6,B7,B8,B9]
TITLE='Buku Panduan Finance Monitoring'
VERSI='Versi 1.0 · 22 Desember 2026'
fig_n=[0]
WEB=os.environ.get('WEB')
def img_uri(name):
    p=os.path.join(ROOT,'shots',name+'.png')
    im=Image.open(p).convert('RGB')
    W,H=im.size
    if H>420:
        px=im.load();last=H-1
        def rowblank(y):
            ref=px[W-5,y]
            for x in range(200,W-4,6):
                a=px[x,y]
                if abs(a[0]-ref[0])+abs(a[1]-ref[1])+abs(a[2]-ref[2])>14:return False
            return True
        while last>360 and rowblank(last):last-=1
        im=im.crop((0,0,W,min(H,last+28)))
    if WEB:
        od=os.path.join(ROOT,'..','panduan','img');os.makedirs(od,exist_ok=True)
        im.save(os.path.join(od,name+'.jpg'),'JPEG',quality=78,optimize=True);return 'img/'+name+'.jpg'
    buf=io.BytesIO(); im.save(buf,'JPEG',quality=80,optimize=True)
    return 'data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()
def slug(t): return re.sub(r'[^a-z0-9]+','-',re.sub(r'<[^>]+>','',t).lower()).strip('-')
def render():
    toc=[];out=[];chn=0;secn=0
    for blocks in CH:
        for b in blocks:
            k=b[0]
            if k=='h1':
                chn+=1;secn=0;num=str(chn)
                toc.append((1,num,b[1],'c%d'%chn))
                out.append('<section class="chap"><div class="chnum">BAB %d</div><h1 id="c%d">%s</h1></section>'%(chn,chn,b[1]))
            elif k=='h2':
                secn+=1;sid='c%ds%d'%(chn,secn)
                label='%d.%d'%(chn,secn) if chn<9 else ''
                if chn==9:label=''
                toc.append((2,label,b[1],sid))
                out.append('<h2 id="%s">%s%s</h2>'%(sid,('<span class="sn">%s</span> '%label) if label else '',b[1]))
            elif k=='h3': out.append('<h3>%s</h3>'%b[1])
            elif k=='p': out.append('<p>%s</p>'%b[1])
            elif k=='ul': out.append('<ul>%s</ul>'%''.join('<li>%s</li>'%x for x in b[1]))
            elif k=='steps': out.append('<ol class="steps">%s</ol>'%''.join('<li>%s</li>'%x for x in b[1]))
            elif k in('note','tip','warn'):
                lab={'note':'Catatan','tip':'Tips','warn':'Perhatian'}[k]
                out.append('<div class="box %s"><span class="lbl">%s</span><div>%s</div></div>'%(k,lab,b[1]))
            elif k=='table':
                out.append('<table class="tb"><thead><tr>%s</tr></thead><tbody>%s</tbody></table>'%(''.join('<th>%s</th>'%h for h in b[1]),''.join('<tr>%s</tr>'%''.join('<td>%s</td>'%c for c in r) for r in b[2])))
            elif k=='flow':
                fig_n[0]+=1
                out.append('<figure><div class="flow">%s</div><figcaption><b>Gambar %d.</b> %s</figcaption></figure>'%(b[1],fig_n[0],b[2]))
            elif k=='fig':
                fig_n[0]+=1
                leg=''
                if b[3]:
                    leg='<ol class="legend">%s</ol>'%''.join('<li><span class="dot">%d</span><span>%s</span></li>'%(i+1,t) for i,t in enumerate(b[3]))
                out.append('<figure><div class="shot"><img src="%s"></div><figcaption><b>Gambar %d.</b> %s</figcaption>%s</figure>'%(img_uri(b[1]),fig_n[0],b[2],leg))
    return toc,'\n'.join(out)
CSS='''
@page{size:A4;margin:18mm 16mm 18mm 16mm;@bottom-center{content:counter(page);font:9pt system-ui;color:#888}@bottom-left{content:"Finance Monitoring · Buku Panduan";font:8pt system-ui;color:#aaa}}
@page :first{margin:0;@bottom-center{content:none}@bottom-left{content:none}}
*{box-sizing:border-box}
body{font:10.5pt/1.55 -apple-system,"Segoe UI",system-ui,Helvetica,Arial,sans-serif;color:#1d1d1f;margin:0}
.cover{height:297mm;width:210mm;background:linear-gradient(160deg,#111 0%,#1f1f24 55%,#3a2118 100%);color:#fff;padding:30mm 22mm;position:relative;page-break-after:always}
.cover .brand{letter-spacing:.18em;font-weight:700;font-size:12pt;color:#e0734a}
.cover h1{font-size:40pt;line-height:1.08;margin:70mm 0 8mm;font-weight:700}
.cover p{font-size:13pt;color:#cfcfd4;max-width:130mm}
.cover .ver{position:absolute;left:22mm;bottom:26mm;color:#aaa;font-size:10pt}
.toc{page-break-after:always}
.toc h1{font-size:22pt;margin:0 0 6mm}
.toc a{color:inherit;text-decoration:none}
.toc .l1{font-weight:700;margin-top:3.2mm;font-size:11pt}
.toc .l2{margin-left:7mm;color:#444;font-size:10pt}
.toc .n{display:inline-block;min-width:16mm;color:#e0734a;font-weight:600}
.toc .l1 .n{min-width:16mm}
.toc .row{display:flex;justify-content:space-between;gap:4mm}.toc .row .pg{color:#888;font-weight:400;min-width:8mm;text-align:right}
.chap{page-break-before:always;padding:46mm 0 0}
.chap .chnum{color:#e0734a;font-weight:700;letter-spacing:.2em;font-size:11pt}
.chap h1{font-size:30pt;margin:2mm 0 6mm;line-height:1.1;border-bottom:3px solid #e0734a;padding-bottom:5mm}
h2{font-size:16pt;margin:9mm 0 3mm;page-break-after:avoid;border-bottom:1px solid #ddd;padding-bottom:1.5mm}
h2 .sn{color:#e0734a;margin-right:2mm}
h3{font-size:12pt;margin:6mm 0 2mm;page-break-after:avoid;color:#333}
p{margin:0 0 3mm}
ul,ol{margin:0 0 3.5mm;padding-left:6mm}li{margin:0 0 1.4mm}
ol.steps{list-style:none;padding-left:0;counter-reset:s}
ol.steps li{counter-increment:s;position:relative;padding-left:9mm;margin-bottom:2mm}
ol.steps li::before{content:counter(s);position:absolute;left:0;top:.15mm;width:6mm;height:6mm;border-radius:50%;background:#1d1d1f;color:#fff;font:700 8.5pt/6mm system-ui;text-align:center}
.box{border-radius:3mm;padding:3mm 4mm;margin:3mm 0 4mm;page-break-inside:avoid;font-size:10pt}
.box .lbl{display:block;margin-bottom:.8mm;font-size:9pt;letter-spacing:.06em;text-transform:uppercase;font-weight:700}
.box.note{background:#eef3fb;border-left:1.2mm solid #3b78d0}.box.note .lbl{color:#3b78d0}
.box.tip{background:#eaf6ee;border-left:1.2mm solid #2a9a55}.box.tip .lbl{color:#2a9a55}
.box.warn{background:#fdf0e6;border-left:1.2mm solid #d9822b}.box.warn .lbl{color:#c06a12}
table.tb{border-collapse:collapse;width:100%;margin:2mm 0 5mm;font-size:9.5pt;page-break-inside:auto}
.tb th{background:#1d1d1f;color:#fff;text-align:left;padding:2mm 2.5mm;font-weight:600}
.tb td{padding:2mm 2.5mm;border-bottom:1px solid #e4e4e8;vertical-align:top}
.tb tr:nth-child(even) td{background:#f7f7f9}
.tb tr{page-break-inside:avoid}
figure{margin:3mm 0 6mm;page-break-inside:avoid}
.flow{border:1px solid #d5d5db;border-radius:2.5mm;padding:4mm;background:#fafafc}
.shot{border:1px solid #cfcfd6;border-radius:2.5mm;overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,.12)}
.shot img{display:block;width:100%}
figcaption{font-size:9pt;color:#555;margin:1.8mm 0 1.5mm;text-align:center}
ol.legend{list-style:none;padding:0;margin:1mm 0 0;font-size:9.5pt}
ol.legend li{display:flex;gap:2.5mm;align-items:flex-start;margin-bottom:1.2mm}
.dot{flex:none;width:5.5mm;height:5.5mm;border-radius:50%;background:#e5322d;color:#fff;font:700 8pt/5.5mm system-ui;text-align:center}
'''
PAGES=[]
def main():
    toc,body=render()
    pages=PAGES
    tochtml='<div class="toc"><h1>Daftar Isi</h1>'
    for k,(lv,n,t,i) in enumerate(toc):
        pg=pages[k] if k<len(pages) else ''
        lab=('BAB '+n) if lv==1 else n
        tochtml+='<div class="l%d"><a class="row" href="#%s"><span><span class="n">%s</span>%s</span><span class="pg">%s</span></a></div>'%(lv,i,lab,t,pg)
    tochtml+='</div>'
    howto='''<section class="toc" style="page-break-before:auto"><h1 style="font-size:18pt">Cara memakai buku ini</h1>
<p>Buku ini menjelaskan setiap modul Finance Monitoring langkah demi langkah, dengan gambar layar. Cari bab sesuai tugas Anda lewat Daftar Isi.</p>
<ul><li><b>Lingkaran merah bernomor</b> pada gambar menunjuk elemen yang dijelaskan di daftar bernomor tepat di bawah gambar.</li>
<li><b>Tombol dan menu</b> ditulis tebal, misalnya <b>Simpan</b> atau <b>Proses ▾</b>. Jalur menu ditulis dengan tanda panah, misalnya <b>Penjualan → Faktur Berulang</b>.</li>
<li>Kotak <b style="color:#3b78d0">Catatan</b> berisi informasi tambahan, <b style="color:#2a9a55">Tips</b> berisi cara yang lebih cepat, dan <b style="color:#c06a12">Perhatian</b> berisi hal yang bisa membuat transaksi ditolak atau data berubah.</li>
<li>Semua gambar memakai <b>data contoh</b>. Angka dan nama di aplikasi Anda berbeda.</li>
<li>Tombol yang tidak terlihat di layar Anda berarti peran Anda tidak punya hak itu. Lihat Lampiran A.</li></ul></section>'''
    cover='<div class="cover"><div class="brand">UPSCALE HOUSE</div><h1>Buku Panduan<br>Finance Monitoring</h1><p>Panduan lengkap penggunaan aplikasi: penjualan, faktur dan pembayaran, proyeksi, komisi, kas dan pajak, pengajuan budget, laporan, serta pengaturan.</p><div class="ver">%s<br>Aplikasi internal · Untuk Master, Finance, Accounting, dan Staff</div></div>'%VERSI
    doc='<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>%s%s%s%s</body></html>'%(TITLE,CSS,cover,tochtml,howto,body)
    if WEB:
        extra='''<style>@media screen{body{background:#f3f3f6}.page{max-width:900px;margin:0 auto;background:#fff;padding:0 28px 60px;box-shadow:0 0 20px rgba(0,0,0,.08)}.cover{height:auto;width:auto;min-height:420px;margin:0 -28px;padding:60px 40px;page-break-after:auto}.cover h1{margin-top:60px;font-size:34pt}.cover .ver{position:static;margin-top:40px}.chap{padding:40px 0 0}.toc{page-break-after:auto;padding-top:20px}.dl{display:inline-block;margin-top:18px;padding:8px 16px;background:#e0734a;color:#fff;border-radius:6px;text-decoration:none;font-weight:600;font-size:11pt}.shot img{cursor:zoom-in}}</style>'''
        d2=doc.replace('</head>','<meta name="viewport" content="width=device-width,initial-scale=1">'+extra+webnav.CSS+'</head>').replace('<body>','<body>'+webnav.HTML+'<div class="page">').replace('</body>','</div>'+webnav.JS+'</body>')
        d2=d2.replace('<div class="ver">','<a class="dl" href="Buku-Panduan-Finance-Monitoring.pdf">Unduh PDF</a><div class="ver">')
        open(os.path.join(ROOT,'..','panduan','index.html'),'w',encoding='utf-8').write(d2)
        return toc
    out=os.path.join(ROOT,'Buku-Panduan-Finance-Monitoring.html')
    open(out,'w',encoding='utf-8').write(doc)
    pdf=os.path.join(ROOT,'Buku-Panduan-Finance-Monitoring.pdf')
    chrome='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
    subprocess.run([chrome,'--headless=new','--disable-gpu','--no-pdf-header-footer','--generate-pdf-document-outline','--virtual-time-budget=20000','--print-to-pdf='+pdf,'file://'+out],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=300)
    print('html',os.path.getsize(out)//1024,'KB','pdf',os.path.getsize(pdf)//1024 if os.path.exists(pdf) else None,'KB',flush=True)
    return toc
def two_pass():
    global PAGES
    if WEB:
        PAGES=[]
        main();return
    fig_n[0]=0;PAGES=[]
    toc=main()
    py='/private/tmp/claude-501/s/162281519600/scratchpad/pv/bin/python'
    r=subprocess.run([py,os.path.join(ROOT,'tocpages.py'),os.path.join(ROOT,'Buku-Panduan-Finance-Monitoring.pdf')],capture_output=True,text=True)
    import json
    pgs=json.loads(r.stdout)
    if len(pgs)==len(toc):
        PAGES=pgs;fig_n[0]=0;main()
        print('pages filled',len(pgs))
    else:print('toc mismatch',len(pgs),len(toc),r.stderr[-200:])
two_pass()
