# Tampilan web buku panduan: menu bab di samping, satu bab per layar, tombol "Tampilkan semua"
CSS='''<style>
#side,#bar,#pn,#lb{display:none}
@media screen{
.js body{overflow-x:hidden}
.js #side{display:block;position:fixed;left:0;top:0;bottom:0;width:290px;overflow:auto;background:#fff;border-right:1px solid #e2e2e7;padding:18px 12px 40px;box-sizing:border-box;font-size:14px;line-height:1.35;z-index:20}
#side .hd{font-weight:700;font-size:15px;margin:0 8px 10px;display:block;color:#1d1d1f;text-decoration:none}
#side .all{width:100%;padding:8px;border:1px solid #cfcfd6;border-radius:6px;background:#fff;font:600 13px system-ui;cursor:pointer;margin-bottom:10px;color:#1d1d1f}
#side .all.on{background:#1d1d1f;color:#fff}
#side a.c{display:block;padding:7px 8px;border-radius:6px;color:#1d1d1f;text-decoration:none;font-weight:600}
#side a.c small{display:block;color:#e0734a;font-size:11px;font-weight:700}
#side a.s{display:none;padding:5px 8px 5px 18px;color:#555;text-decoration:none;border-radius:6px}
#side a:hover{background:#f3f3f6}#side a.c.on{background:#fdf0e6}#side a.s.show{display:block}
.js .page{margin-left:max(290px,calc((100vw - 900px + 290px)/2));margin-right:auto}
.js:not(.all) .hid{display:none!important}
.js [id]{scroll-margin-top:16px}
.js #pn{display:flex;justify-content:space-between;gap:12px;margin-top:40px;border-top:1px solid #ddd;padding-top:18px}
.js.all #pn{display:none}
#pn a{padding:10px 14px;border:1px solid #cfcfd6;border-radius:6px;text-decoration:none;color:#1d1d1f;font-size:14px;font-weight:600}
#lb.on{display:flex;position:fixed;inset:0;background:rgba(0,0,0,.82);z-index:50;align-items:center;justify-content:center;padding:20px;cursor:zoom-out;box-sizing:border-box}
#lb img{max-width:100%;max-height:100%;border-radius:6px}
}
@media screen and (max-width:900px){
.js #bar{display:flex;position:sticky;top:0;z-index:15;background:#1d1d1f;color:#fff;padding:10px 14px;font:600 14px system-ui;align-items:center;gap:10px}
#bar button{background:#fff;color:#1d1d1f;border:0;border-radius:6px;padding:7px 12px;font:600 13px system-ui}
.js #side{transform:translateX(-100%);transition:transform .15s;box-shadow:0 0 30px rgba(0,0,0,.3)}.js #side.open{transform:none}
.js .page{margin:0;padding:0 16px 50px}.js .cover{margin:0 -16px}.js [id]{scroll-margin-top:60px}
.js .page table.tb{display:block;overflow-x:auto}}
</style><script>document.documentElement.classList.add('js')</script>'''
HTML='<div id="bar"><button type="button" id="menu">☰ Daftar isi</button><span id="ttl"></span></div><nav id="side"></nav><div id="lb"></div>'
JS='''<script>
(function(){
var H=document.documentElement,page=document.querySelector('.page'),side=document.getElementById('side'),lb=document.getElementById('lb'),$=function(i){return document.getElementById(i)};
var pn=document.createElement('div');pn.id='pn';page.appendChild(pn);
var kids=[].slice.call(page.children).filter(function(e){return e!==pn&&e.tagName!=='SCRIPT'});
var ch=[],cur=-1;
document.querySelectorAll('.toc a.row').forEach(function(a){var id=a.getAttribute('href').slice(1),n=a.querySelector('.n').textContent,t=a.querySelector('.n').parentNode.textContent.slice(n.length);
 if(a.parentNode.className==='l1')ch.push({id:id,n:n,t:t,subs:[]});else ch[ch.length-1].subs.push({id:id,n:n,t:t})});
var grp=-1;kids.forEach(function(k){for(var i=0;i<ch.length;i++){var e=$(ch[i].id);if(e&&(k===e||k.contains(e)))grp=i}k._g=grp});
var h='<a class="hd" href="#">Buku Panduan Finance Monitoring</a><button type="button" class="all"></button>';
ch.forEach(function(c,i){h+='<a class="c" data-i="'+i+'" href="#'+c.id+'"><small>'+c.n+'</small>'+c.t+'</a>';c.subs.forEach(function(s){h+='<a class="s" data-i="'+i+'" href="#'+s.id+'">'+s.n+' '+s.t+'</a>'})});
side.innerHTML=h;var all=side.querySelector('.all');
function draw(){var A=H.classList.contains('all');all.textContent=A?'Tampilkan per bab':'Tampilkan semua bab';all.classList.toggle('on',A);
 kids.forEach(function(k){k.classList.toggle('hid',k._g!==cur)});
 side.querySelectorAll('a[data-i]').forEach(function(a){var m=+a.dataset.i===cur;if(a.className.indexOf('c')===0)a.classList.toggle('on',m);else a.classList.toggle('show',m)});
 $('ttl').textContent=cur<0?'':ch[cur].t;
 pn.innerHTML=(cur>=0?'<a href="#'+(cur?ch[cur-1].id:'')+'">← '+(cur?ch[cur-1].t:'Daftar isi')+'</a>':'<span></span>')+(cur<ch.length-1?'<a href="#'+ch[cur+1].id+'">'+ch[cur+1].t+' →</a>':'<span></span>')}
function go(){var id=decodeURIComponent(location.hash.slice(1)),e=id&&$(id);cur=-1;ch.forEach(function(c,i){if(c.id===id||c.subs.some(function(s){return s.id===id}))cur=i});draw();side.classList.remove('open');
 if(e&&!(cur>=0&&ch[cur].id===id&&!H.classList.contains('all')))e.scrollIntoView();else if(!(H.classList.contains('all')&&id))window.scrollTo(0,0)}
all.onclick=function(){H.classList.toggle('all');go()};
$('menu').onclick=function(ev){ev.stopPropagation();side.classList.toggle('open')};
page.addEventListener('click',function(){side.classList.remove('open')});
window.addEventListener('hashchange',go);
document.querySelectorAll('.shot img').forEach(function(i){i.onclick=function(){lb.innerHTML='<img alt="">';lb.firstChild.src=i.src;lb.className='on'}});
lb.onclick=function(){lb.className=''};document.addEventListener('keydown',function(e){if(e.key==='Escape'){lb.className='';side.classList.remove('open')}});
go();window.addEventListener('load',function(){if(location.hash)go()});
})();
</script>'''
