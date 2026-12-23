# Tampilan web buku panduan: menu bab di samping, satu bab per layar, tombol "Tampilkan semua"
CSS='''<style>
#side,#bar,#pn,#lb{display:none}
@media screen{
.js body{overflow-x:hidden}
.js #side{display:block;position:fixed;left:0;top:0;bottom:0;width:290px;overflow:auto;background:#fff;border-right:1px solid #ddd;padding:18px 12px 40px;box-sizing:border-box;font-size:14px;line-height:1.35;z-index:20}
#side .hd{font-weight:600;font-size:15px;margin:0 8px 10px;display:block;color:#1d1d1f;text-decoration:none}
#side .all{padding:2px 8px;border:0;background:none;font:13px system-ui;cursor:pointer;margin-bottom:12px;color:#0066cc;text-decoration:underline}
#side a.c{display:block;padding:6px 8px 6px 32px;text-indent:-24px;color:#1a1a1a;text-decoration:none}
#side a.c small{display:inline-block;width:24px;text-indent:0;font-size:inherit}
#side a.s{display:none;padding:4px 8px 4px 32px;color:#444;text-decoration:none}
#side a:hover{text-decoration:underline}#side a.c.on{font-weight:600}#side a.s.show{display:block}
.js .page{margin-left:max(290px,calc((100vw - 900px + 290px)/2));margin-right:auto}
.js:not(.all) .hid{display:none!important}
.js [id]{scroll-margin-top:16px}
.js #pn{display:flex;justify-content:space-between;gap:12px;margin-top:40px;border-top:1px solid #ddd;padding-top:18px}
.js.all #pn{display:none}
#pn a{color:#0066cc;font-size:14px}
#lb.on{display:flex;position:fixed;inset:0;background:rgba(0,0,0,.82);z-index:50;align-items:center;justify-content:center;padding:20px;cursor:zoom-out;box-sizing:border-box}
#lb img{max-width:100%;max-height:100%}
}
@media screen and (max-width:900px){
.js #bar{display:flex;position:sticky;top:0;z-index:15;background:#fff;color:#1a1a1a;border-bottom:1px solid #ddd;padding:10px 14px;font:600 14px system-ui;align-items:center;gap:10px}
#bar button{background:#fff;color:#1a1a1a;border:1px solid #999;border-radius:4px;padding:6px 10px;font:600 13px system-ui}
.js #side{transform:translateX(-100%);transition:transform .15s;visibility:hidden}.js #side.open{transform:none;visibility:visible}
.js .page{margin:0;padding:20px 16px 50px}.js [id]{scroll-margin-top:60px}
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
