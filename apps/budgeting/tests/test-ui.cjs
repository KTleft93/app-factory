// Small DOM/event harness exercising the exact source of the packaged app.
// This is a DOM integration simulation, not a real browser test.
const assert=require('node:assert/strict');
const fs=require('node:fs'),vm=require('node:vm');
const path=require('node:path');
const source=path.resolve(process.argv[2] || path.join(__dirname,'../src'));
const html=fs.readFileSync(path.join(source,'index.html'),'utf8');
class Element {
 constructor(tag='div'){this.tag=tag;this.children=[];this._text='';this._value='';this.attrs={};this.style={};this.hidden=false;this.handlers={};this.classList={toggle(){}}}
 get firstChild(){return this.children[0]}
 get textContent(){return this._text+this.children.map(c=>c.textContent??String(c)).join('')}
 set textContent(v){this._text=String(v);this.children=[]}
 get value(){return this._value}
 set value(v){this._value=String(v)}
 append(...children){this.children.push(...children)}
 replaceChildren(...children){this._text='';this.children=[...children];if(this.tag==='select')this._value=children[0]?.value||''}
 setAttribute(key,value){this.attrs[key]=String(value)}
 addEventListener(name,fn){this.handlers[name]=fn}
 focus(){}
}
const elements={};
for(const m of html.matchAll(/<(\w+)\b[^>]*\bid="([^"]+)"/g)) elements[m[2]]=new Element(m[1]);
elements['date-format'].value='mdy';
const doc={body:new Element('body'),getElementById:id=>elements[id]||null,createElement:tag=>new Element(tag),createTextNode:t=>({textContent:t})};
doc.body.dataset={};
const ctx=vm.createContext({document:doc,console,Intl,Date,Map,Set,Number,String,Math,Error,RegExp});ctx.window=ctx;
const scripts=[...html.matchAll(/<script\s+src="([^"]+)"\s*><\/script>/g)];assert.equal(scripts.length,2);
for(const [,src] of scripts)vm.runInContext(fs.readFileSync(path.join(source,src),'utf8'),ctx);
assert.equal(doc.body.dataset.appReady,'true');
const csv='Transaction Description,Transaction Date,Transaction Type,Transaction Amount,Balance\nWHOLE FOODS MARKET,10/05/26,DEBIT,60.25,1939.75\nWHOLE FOODS MARKET,11/23/26,DEBIT,24.75,1915.00\nSTARBUCKS,12/22/26,DEBIT,15.00,1900.00\nSHELL GAS,12/23/26,DEBIT,40.00,1860.00\nPAYROLL,12/28/26,CREDIT,1500.00,3360.00\nACCOUNT TRANSFER,12/28/26,TRANSFER,100.00,3260.00';
(async()=>{
 await elements.file.handlers.change({target:{files:[{name:'test.csv',text:async()=>csv}]}});
 assert.equal(elements.dashboard.hidden,false);
 assert.equal(elements['parsed-count'].textContent,'6');
 assert.equal(elements['rejected-count'].textContent,'0');
 assert.equal(elements.spending.textContent,'$140.00');
 assert.equal(elements.income.textContent,'$1,500.00');
 assert.equal(elements.rows.children.length,6);
 assert.equal(elements.chart.children.length,4);
 assert(elements.chart.textContent.includes('Groceries'));
 assert(elements.chart.textContent.includes('$85.00'));
 elements.search.value='SHELL';elements.search.handlers.input();
 assert.equal(elements.spending.textContent,'$40.00');
 assert.equal(elements.rows.children.length,1);
 elements.reset.handlers.click();assert.equal(elements.dashboard.hidden,true);
 console.log('PASS: source scripts initialized, uploaded CSV, rendered six rows and three category bars, updated search totals, cleared data (DOM simulation).');
})().catch(e=>{console.error(e);process.exitCode=1})
