import os, subprocess, urllib.parse, shutil, sys, json
ROOT=os.path.dirname(os.path.abspath(__file__))
APP=os.path.join(ROOT,'..','index.html')
SC='/private/tmp/claude-501/s/162281519600/scratchpad/mh'
CHROME='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
INJECT='''
<script>
(function(){
 var q=new URLSearchParams(location.search);
 window.addEventListener('load',function(){setTimeout(async function(){await new Promise(r=>setTimeout(r,400));
  try{
   var role=q.get('role')||'Master';if(typeof S==='undefined'||!S){S=defaultState()}S.users=S.users||[];
   var ids={Master:['t','Admin Master'],Finance:['f1','Finance'],Accounting:['a1','Accounting'],Staff:['u9','Rani Pratama'],Approver:['u8','Dewi Anggraini']};if(role==='Approver')role='Staff';var who=ids[q.get('role')||'Master'];me={id:who[0],name:who[1],role:role,user:'t'};loggedIn=true;S.prefs=S.prefs||{};S.prefs.theme='light';
   if(q.get('dark')){document.documentElement.setAttribute('data-theme','dark')}else{document.documentElement.setAttribute('data-theme','light')}
   location.hash='#'+(q.get('hash')||'dashboard');
   if(typeof nav==='function')nav();
   await new Promise(r=>setTimeout(r,500));
   var js=q.get('js');if(js){await (new Function('return (async()=>{'+decodeURIComponent(escape(atob(js)))+'})()'))();}
   await new Promise(r=>setTimeout(r,500));
   var m=q.get('marks');if(m){JSON.parse(decodeURIComponent(escape(atob(m)))).forEach(function(k,i){mark(k,i+1)})}
  }catch(e){document.title='ERR '+e.message}
 },900)});
 window.mark=function(sel,n){
  var el=null;
  if(typeof sel==='string'&&sel.indexOf('text:')===0){var t=sel.slice(5).toLowerCase();var c=[].slice.call(document.querySelectorAll('button,a,th,td,label,h1,h2,h3,summary,span,input,select')).filter(function(e){return (e.innerText||e.value||e.placeholder||'').trim().toLowerCase().indexOf(t)===0&&e.offsetParent!==null});el=c.sort(function(a,b){return (a.innerText||'').length-(b.innerText||'').length})[0]}
  else if(typeof sel==='string'){el=document.querySelector(sel)}
  if(!el){console.log('mark miss',sel);return}
  var r=el.getBoundingClientRect();
  var o=document.createElement('div');o.style.cssText='position:fixed;left:'+(r.left-3)+'px;top:'+(r.top-3)+'px;width:'+(r.width+6)+'px;height:'+(r.height+6)+'px;border:2px solid #E5322D;border-radius:8px;z-index:99998;pointer-events:none';
  var b=document.createElement('div');b.textContent=n;b.style.cssText='position:fixed;left:'+(r.left-13)+'px;top:'+(r.top-13)+'px;width:24px;height:24px;border-radius:50%;background:#E5322D;color:#fff;font:700 13px/24px system-ui;text-align:center;z-index:99999;pointer-events:none;box-shadow:0 1px 4px rgba(0,0,0,.4)';
  document.body.appendChild(o);document.body.appendChild(b)};
})();
</script>
'''
def prep():
    os.makedirs(SC,exist_ok=True)
    s=open(APP,encoding='utf-8').read()
    assert '\nboot();' in s
    s=s.replace('\nboot();','\nif(!new URLSearchParams(location.search).get("hash"))boot();',1)
    s=s.replace('</body>',INJECT+'</body>',1)
    open(os.path.join(SC,'app.html'),'w',encoding='utf-8').write(s)
def b64(x):
    import base64
    return base64.b64encode(x.encode('utf-8')).decode()
def shot(name,hash='dashboard',role='Master',js=None,marks=None,w=1360,h=860,port=8766):
    q={'role':role}
    if hash!='login':q['hash']=hash
    if js:q['js']=b64(js)
    if marks:q['marks']=b64(json.dumps(marks))
    url='http://localhost:%d/app.html?%s'%(port,urllib.parse.urlencode(q))
    out=os.path.join(ROOT,'shots',name+'.png')
    subprocess.run([CHROME,'--headless=new','--disable-gpu','--hide-scrollbars','--force-device-scale-factor=1','--window-size=%d,%d'%(w,h),'--virtual-time-budget=6000','--screenshot='+out,url],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=90)
    return out
if __name__=='__main__':
    prep()
