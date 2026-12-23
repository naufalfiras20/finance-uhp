S.users.push({id:'u9',name:'Rani Pratama',role:'Staff',user:'rani'},{id:'u8',name:'Dewi Anggraini',role:'Staff',user:'dewi'});
S.people={u9:{div:'mkt',title:'Staff',chain:['u8']},u8:{div:'mkt',title:'Manager',chain:[]}};
const t=iso(TODAY),dd=n=>iso(addDays(TODAY,n));
const v1=S.invoices.find(v=>v.id==='v1'),v2=S.invoices.find(v=>v.id==='v2'),v3=S.invoices.find(v=>v.id==='v3');
[v1,v2,v3].forEach((v,i)=>v.lines.forEach((l,j)=>{if(!(+l.cost>0)&&!(i===2&&j===0)){l.cost=Math.round((+l.price||1000000)*0.45)}}));
const mk=(n,kind,st,o)=>Object.assign({id:'b'+n,uid:'b'+n,no:(kind==='CA'?'CA':'PR')+'-2026-'+String(n).padStart(4,'0'),kind,by:'u9',byName:'Rani Pratama',div:'mkt',status:st,date:dd(-n),need:dd(5),desc:'',amount:0,items:[],files:[{name:'invoice-vendor.pdf'}],payee:{name:'PT Vendor Kreatif',bank:'BCA',acc:'1234567890'},chain:['u8'],appr1:'u8',hist:[{at:new Date(Date.now()-n*86400000).toISOString(),who:'Rani Pratama',uid:'u9',a:'Diajukan',note:'jenjang: Dewi Anggraini → Finance'}]},o);
const it=(d,inv,ln,q,p)=>({d,cust:(S.invoices.find(v=>v.id===inv)||{}).cust,inv,ln,qty:q,price:p});
S.budgets=[
 mk(1,'PR','appr1',{desc:'Fee host live untuk Rivano',items:[it('Fee host live','v1',0,1,3500000)],amount:3500000}),
 mk(2,'PR','fin',{desc:'Sewa studio untuk Kopi Kita',items:[it('Sewa studio','v2',0,2,1500000)],amount:3000000,appr1:'u8'}),
 mk(3,'PR','approved',{desc:'Jasa editor video Aurelia',items:[it('Editor video','v3',1,1,2000000)],amount:2000000}),
 mk(4,'PR','done',{desc:'Fee talent Rivano',items:[it('Fee talent','v1',1,1,1800000)],amount:1800000,pay:{date:dd(-9),bank:'BCA',ref:'TRF-0912'}}),
 mk(5,'CA','ca_open',{desc:'Uang muka produksi konten Aurelia',items:[it('Properti produksi','v3',1,1,2500000)],amount:2500000,pay:{date:dd(-10),bank:'BCA',ref:'TRF-0901'}}),
 mk(6,'CA','ca_open',{desc:'Uang muka shooting Kopi Kita',items:[it('Transport & konsumsi','v2',0,1,1200000)],amount:1200000,pay:{date:dd(-3),bank:'BCA',ref:'TRF-0950'}}),
 mk(7,'CA','st_fin',{desc:'Uang muka event Rivano',items:[it('Booth event','v1',0,1,4000000)],amount:4000000,pay:{date:dd(-6),bank:'BCA',ref:'TRF-0922'},settle:{items:[{d:'Booth event',inv:'v1',ln:0,amt:3800000}]}}),
 mk(8,'CA','done',{desc:'Uang muka properti Mirama',items:[it('Properti','v3',1,1,900000)],amount:900000,pay:{date:dd(-25),bank:'BCA',ref:'TRF-0801'},settle:{items:[{d:'Properti',inv:'v3',ln:1,amt:900000}]}}),
 mk(9,'PR','appr1',{desc:'Langganan software desain',items:[{d:'Langganan Canva tim',np:true,cat:'sw',qty:1,price:1500000}],amount:1500000})
];
S.nfbud={};[['mkt','op',6000000],['mkt','tr',2500000],['mkt','mk',10000000],['mkt','sw',3000000],['bd','tr',2000000],['bd','op',1500000],['am','op',2500000],['cc','mk',4000000]].forEach(a=>{S.nfbud[nfKey(a[0],ym(t),a[1])]=a[2]});
