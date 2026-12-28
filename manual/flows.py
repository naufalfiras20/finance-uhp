# -*- coding: utf-8 -*-
def box(x,y,w,h,t,sub='',c='#fff',s='#1d1d1f',tc='#1d1d1f'):
    lines=t.split('\n')
    s='#b3261e' if c==RD else '#1a1a1a';c='#f0f0f0' if c==GR else '#fff'
    out='<rect x="%d" y="%d" width="%d" height="%d" rx="2" fill="%s" stroke="%s" stroke-width="1.1"/>'%(x,y,w,h,c,s)
    n=len(lines)+(1 if sub else 0)
    y0=y+h/2-(n-1)*8+4
    for i,l in enumerate(lines):
        out+='<text x="%d" y="%d" text-anchor="middle" font-size="11.5" font-weight="600" fill="%s">%s</text>'%(x+w/2,y0+i*16,tc,l)
    if sub: out+='<text x="%d" y="%d" text-anchor="middle" font-size="10.5" fill="%s" opacity=".75">%s</text>'%(x+w/2,y0+len(lines)*16,tc,sub)
    return out
def arr(x1,y1,x2,y2,lbl='',col='#1d1d1f',dash=False,lx=0,ly=-6):
    d=' stroke-dasharray="5 4"' if dash else ''
    o='<line x1="%d" y1="%d" x2="%d" y2="%d" stroke="%s" stroke-width="1.1"%s marker-end="url(#a%s)"/>'%(x1,y1,x2,y2,col,d,'r' if col!='#1d1d1f' else 'k')
    if lbl:o+='<text x="%d" y="%d" text-anchor="middle" font-size="10.5" fill="%s">%s</text>'%((x1+x2)/2+lx,(y1+y2)/2+ly,col,lbl)
    return o
def poly(pts,col,lbl='',lp=None):
    p=' '.join('%d,%d'%q for q in pts)
    o='<polyline points="%s" fill="none" stroke="%s" stroke-width="1.1" stroke-dasharray="5 4" marker-end="url(#ar)"/>'%(p,col)
    if lbl:o+='<text x="%d" y="%d" text-anchor="middle" font-size="10.5" fill="%s">%s</text>'%(lp[0],lp[1],col,lbl)
    return o
DEFS='<defs><marker id="ak" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#1d1d1f"/></marker><marker id="ar" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#b3261e"/></marker></defs>'
BL='#e8f0fc';OR='#fdeede';GR='#e6f5ea';RD='#fbe7e6'
def wrap(w,h,body):
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" style="width:100%%;font-family:-apple-system,Segoe UI,system-ui,sans-serif">%s%s</svg>'%(w,h,DEFS,body)
def pr():
    b=''
    X=[10,170,330,490,650];W=100
    b+=box(X[0],40,W,56,'Pengaju','buat PR',BL,'#3b78d0')
    b+=box(X[1],40,W,56,'Menunggu\natasan','',OR,'#d9822b')
    b+=box(X[2],40,W,56,'Menunggu\nFinance','',OR,'#d9822b')
    b+=box(X[3],40,W,56,'Disetujui','siap dibayar',OR,'#d9822b')
    b+=box(X[4],40,W,56,'Telah dibayar','PR selesai',GR,'#2a9a55')
    for k,l in enumerate(['Ajukan','Setuju','Setuju','Bayar']):
        b+=arr(X[k]+W,68,X[k+1]-2,68,l,ly=-8)
    b+=box(X[1],150,W,44,'Ditolak','alasan wajib',RD,'#b3261e')
    b+=box(X[2],150,W,44,'Ditolak','alasan wajib',RD,'#b3261e')
    b+=poly([(X[1]+50,96),(X[1]+50,150)],'#b3261e','Tolak',(X[1]+28,128))
    b+=poly([(X[2]+50,96),(X[2]+50,150)],'#b3261e','Tolak',(X[2]+28,128))
    b+='<text x="560" y="165" font-size="10.5" fill="#b3261e">Pengaju memperbaiki,</text><text x="560" y="179" font-size="10.5" fill="#b3261e">lalu mengajukan ulang.</text>'
    b+='<text x="10" y="224" font-size="10.5" fill="#555">Jenjang approval kosong: langsung ke Menunggu Finance. Beberapa atasan: disetujui berurutan, satu per satu.</text>'
    return wrap(760,240,b)
def ca():
    b=''
    X=[10,150,290,430,570];W=100
    b+=box(X[0],30,W,54,'Pengaju','buat CA',BL,'#3b78d0')
    b+=box(X[1],30,W,54,'Menunggu\natasan','',OR,'#d9822b')
    b+=box(X[2],30,W,54,'Menunggu\nFinance','',OR,'#d9822b')
    b+=box(X[3],30,W,54,'Disetujui','siap dibayar',OR,'#d9822b')
    b+=box(X[4],30,140,54,'Telah dibayar','batas settlement 7 hari',GR,'#2a9a55')
    for k,l in enumerate(['Ajukan','Setuju','Setuju','Bayar']):
        b+=arr(X[k]+W,57,X[k+1]-2,57,l,ly=-8)
    # row 2 (right to left)
    Y=170
    b+=box(570,Y,140,54,'Pengaju isi\nsettlement','realisasi + nota',BL,'#3b78d0')
    b+=arr(640,84,640,Y-2,'Isi settlement',lx=-50,ly=0)
    b+=box(430,Y,W,54,'Settlement\nmenunggu\natasan','',OR,'#d9822b')
    b+=box(290,Y,W,54,'Settlement\nmenunggu\nFinance','',OR,'#d9822b')
    b+=box(150,Y,W,54,'Reimburse /\npengembalian\ndana','',OR,'#d9822b')
    b+=box(10,Y,W,54,'Selesai','',GR,'#2a9a55')
    b+=arr(570,Y+27,532,Y+27)+arr(430,Y+27,392,Y+27,'Setuju',ly=-8)
    b+=arr(290,Y+27,252,Y+27,'Selisih',ly=-8)
    b+=arr(150,Y+27,112,Y+27,'Beres',ly=-8)
    b+=poly([(340,Y),(340,130),(60,130),(60,Y)],'#8a8a90','Realisasi pas dengan dana CA: langsung selesai',(200,124))
    b+='<text x="200" y="246" text-anchor="middle" font-size="10.5" fill="#444">Pemakaian lebih besar: Finance reimburse</text><text x="200" y="262" text-anchor="middle" font-size="10.5" fill="#444">Ada sisa dana: pengaju mengembalikan</text>'
    b+=box(430,278,180,46,'Dikembalikan','ke pengaju, dengan alasan',RD,'#b3261e')
    b+=poly([(480,Y+54),(480,278)],'#b3261e','Tolak',(458,256))
    b+=poly([(340,Y+54),(340,301),(428,301)],'#b3261e','Bukti perlu revisi',(382,318))
    b+='<text x="430" y="342" font-size="10.5" fill="#b3261e">Pengaju memperbaiki lalu mengajukan ulang.</text>'
    return wrap(720,355,b)
