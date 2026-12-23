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
VERSI='Versi 1.1 · 23 Desember 2026'
LOGO='data:image/png;base64,'+base64.b64encode(open(os.path.join(ROOT,'logo.png'),'rb').read()).decode()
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
                out.append('<section class="chap"><h1 id="c%d"><span class="chnum">%d</span> %s</h1></section>'%(chn,chn,b[1]))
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
body{font:10.5pt/1.5 -apple-system,"Segoe UI",system-ui,Helvetica,Arial,sans-serif;color:#1a1a1a;margin:0}
.cover{height:297mm;width:210mm;background:#fff;padding:24mm 22mm;position:relative;page-break-after:always}
.cover .brand img{display:block;width:46mm}
.cover h1{font-size:30pt;line-height:1.15;margin:62mm 0 5mm;font-weight:600}
.cover p{font-size:11.5pt;color:#444;max-width:125mm}
.cover .ver{position:absolute;left:22mm;right:22mm;bottom:24mm;border-top:1px solid #1a1a1a;padding-top:3mm;color:#444;font-size:9.5pt}
.toc{page-break-after:always}
.toc h1{font-size:18pt;font-weight:600;margin:0 0 5mm}
.toc a{color:inherit;text-decoration:none}
.toc .l1{font-weight:600;margin-top:3mm;font-size:10.5pt}
.toc .l2{color:#333;font-size:10pt}
.toc .n{display:inline-block;width:12mm}
.toc .row{display:flex;justify-content:space-between;gap:4mm}.toc .row .pg{color:#333;font-weight:400;min-width:8mm;text-align:right}
.chap{page-break-before:always}
.chap h1{font-size:21pt;font-weight:600;margin:0 0 6mm;line-height:1.2;border-bottom:1.5px solid #1a1a1a;padding-bottom:3mm}
.chap .chnum{display:inline-block;min-width:12mm}
h2{font-size:14pt;font-weight:600;margin:9mm 0 2.5mm;page-break-after:avoid}
h2 .sn{display:inline-block;min-width:12mm}
h3{font-size:11pt;font-weight:600;margin:5.5mm 0 1.5mm;page-break-after:avoid}
p{margin:0 0 3mm}
ul,ol{margin:0 0 3.5mm;padding-left:6mm}li{margin:0 0 1.2mm}
ol.steps li{padding-left:1.5mm}
.box{border-top:1px solid #bbb;border-bottom:1px solid #bbb;padding:2.2mm 0;margin:3.5mm 0 4.5mm;page-break-inside:avoid;font-size:10pt;display:flex;gap:4mm}
.box .lbl{flex:none;width:20mm;font-weight:600}
.box.warn .lbl{color:#b3261e}
table.tb{border-collapse:collapse;width:100%;margin:2mm 0 5mm;font-size:9.5pt;page-break-inside:auto;border-bottom:1px solid #1a1a1a}
.tb th{text-align:left;padding:1.6mm 3mm 1.6mm 0;font-weight:600;border-top:1px solid #1a1a1a;border-bottom:1px solid #1a1a1a;vertical-align:bottom}
.tb td{padding:1.7mm 3mm 1.7mm 0;border-bottom:1px solid #ddd;vertical-align:top}
.tb tr{page-break-inside:avoid}
figure{margin:3.5mm 0 6mm;page-break-inside:avoid}
.flow{padding:2mm 0}
.shot{border:1px solid #bbb}
.shot img{display:block;width:100%}
figcaption{font-size:9pt;color:#444;margin:1.6mm 0 2mm}figcaption b{font-weight:600;color:#1a1a1a}
ol.legend{list-style:none;padding:0;margin:1mm 0 0;font-size:9.5pt}
ol.legend li{display:flex;gap:2.5mm;align-items:flex-start;margin-bottom:1.1mm}
.dot{flex:none;width:5mm;height:5mm;border-radius:50%;background:#e5322d;color:#fff;font:600 8pt/5mm system-ui;text-align:center}
'''
PAGES=[]
def main():
    toc,body=render()
    pages=PAGES
    tochtml='<div class="toc"><h1>Daftar Isi</h1>'
    for k,(lv,n,t,i) in enumerate(toc):
        pg=pages[k] if k<len(pages) else ''
        lab=n
        tochtml+='<div class="l%d"><a class="row" href="#%s"><span><span class="n">%s</span>%s</span><span class="pg">%s</span></a></div>'%(lv,i,lab,t,pg)
    tochtml+='</div>'
    howto='''<section class="toc" style="page-break-before:auto"><h1>Cara memakai buku ini</h1>
<p>Buku ini menjelaskan setiap modul Finance Monitoring langkah demi langkah, dengan gambar layar. Cari bab sesuai tugas Anda lewat Daftar Isi.</p>
<ul><li><b>Lingkaran merah bernomor</b> pada gambar menunjuk elemen yang dijelaskan di daftar bernomor tepat di bawah gambar.</li>
<li><b>Tombol dan menu</b> ditulis tebal, misalnya <b>Simpan</b> atau <b>Proses ▾</b>. Jalur menu ditulis dengan tanda panah, misalnya <b>Penjualan → Faktur Berulang</b>.</li>
<li><b>Catatan</b> berisi informasi tambahan, <b>Tips</b> berisi cara yang lebih cepat, dan <b>Perhatian</b> berisi hal yang bisa membuat transaksi ditolak atau data berubah.</li>
<li>Semua gambar memakai <b>data contoh</b>. Angka dan nama di aplikasi Anda berbeda.</li>
<li>Tombol yang tidak terlihat di layar Anda berarti peran Anda tidak punya hak itu. Lihat Lampiran A.</li></ul></section>'''
    cover='<div class="cover"><div class="brand"><img alt="Upscale House Project" src="'+LOGO+'"></div><h1>Buku Panduan <br>Finance Monitoring</h1><p>Panduan lengkap penggunaan aplikasi: penjualan, faktur dan pembayaran, proyeksi, komisi, kas dan pajak, pengajuan budget, laporan, serta pengaturan.</p><div class="ver">%s<br>Aplikasi internal · Untuk Master, Finance, Accounting, dan Operasional</div></div>'%VERSI
    doc='<!DOCTYPE html><html lang="id"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head><body>%s%s%s%s</body></html>'%(TITLE,CSS,cover,tochtml,howto,body)
    if WEB:
        extra='''<style>@media screen{.page{max-width:860px;margin:0 auto;padding:36px 36px 60px}.cover{height:auto;width:auto;padding:0 0 24px}.cover .brand img{width:170px}.cover h1{margin:44px 0 12px;font-size:26pt}.cover .ver{position:static;margin-top:28px}.toc{padding-top:20px}.dl{display:inline-block;margin-top:6px;color:#0066cc}.shot img{cursor:zoom-in}}</style>'''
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
