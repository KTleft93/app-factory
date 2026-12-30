(function(){
"use strict";
const C=window.BudgetCore, $=id=>document.getElementById(id);
const colors=["#37795b","#6b9981","#d2a45a","#7896a4","#9c7890","#b78870","#8f9c69","#617d90"];
const money=n=>new Intl.NumberFormat("en-US",{style:"currency",currency:"USD"}).format(n/100);
const number=n=>n.toLocaleString("en-US");
const demo="Transaction Description,Transaction Date,Transaction Type,Transaction Amount,Balance\nWHOLE FOODS MARKET,10/05/26,DEBIT,60.25,1939.75\nWHOLE FOODS MARKET,11/23/26,DEBIT,24.75,1915.00\nSTARBUCKS,12/22/26,DEBIT,15.00,1900.00\nSHELL GAS,12/23/26,DEBIT,40.00,1860.00\nPAYROLL,12/28/26,CREDIT,1500.00,3360.00\nACCOUNT TRANSFER,12/28/26,TRANSFER,100.00,3260.00";
let data=[],rejected=[],total=0,lastText="",label="",page=0,importSeq=0;
const SIZE=50;
function el(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e}
function status(msg,error=false){$("status").textContent=msg;$("status").classList.toggle("error",error)}
function selected(){
 const from=$("from").value,to=$("to").value,search=$("search").value.trim().toLowerCase(),cat=$("category").value;
 return data.filter(r=>(!from||r.date>=from)&&(!to||r.date<=to)&&(!search||r.description.toLowerCase().includes(search))&&(!cat||r.category===cat));
}
function formatDate(iso){const [y,m,d]=iso.split("-");return m+"/"+d+"/"+y}
function categoryOptions(){
 const select=$("category"),old=select.value;select.replaceChildren(el("option","All categories"));select.firstChild.value="";
 const names=[...new Set(data.map(r=>r.category))].sort();
 for(const name of names){const option=el("option",name);option.value=name;select.append(option)}
 if(names.includes(old))select.value=old;
}
function typeMappings(){
 const unknowns=[...new Set(data.filter(r=>r.direction==="unknown").map(r=>r.type))];
 const box=$("unknown-types");box.replaceChildren();box.hidden=!unknowns.length;
 if(!unknowns.length)return;
 box.append(el("strong","Review unrecognized transaction types"));
 box.append(el("p","These transactions remain visible, but are excluded from spending and income until you classify their type."));
 for(const type of unknowns){
  const row=el("label",type),sel=el("select");
  for(const [value,name] of [["","Choose direction"],["expense","Expense"],["income","Income"],["transfer","Transfer"],["refund","Refund"]]){const o=el("option",name);o.value=value;sel.append(o)}
  sel.addEventListener("change",()=>{if(!sel.value)return;for(const r of data){if(r.type===type && r.direction==="unknown"){r.direction=sel.value;r.category=C.categoryFor(r.description,r.direction)}}categoryOptions();typeMappings();render()});
  row.append(sel);box.append(row)
 }
}
function render(){
 const visible=selected(), summary=C.summarize(visible), all=C.summarize(data);
 $("unknown-count").textContent=number(all.unknown);
 $("spending").textContent=money(summary.spending);$("income").textContent=money(summary.income);
 $("net").textContent=money(summary.income-summary.spending);$("txn-count").textContent=number(visible.length);
 $("expense-count").textContent=number(summary.expenses)+" expense transactions";
 const dates=visible.map(r=>r.date).sort();$("period").textContent=dates.length?formatDate(dates[0])+" – "+formatDate(dates[dates.length-1]):"No matching dates";
 $("chart-subtitle").textContent=summary.categories.length+" spending categories · "+money(summary.spending)+" total";
 $("clear-filter").hidden=!$("category").value;
 const chart=$("chart");chart.replaceChildren();
 if(!summary.categories.length){chart.append(el("div",summary.unknown?"No classified expenses. Review unknown transaction types above.":"No expenses in the selected view.","empty"))}
 else{
  const header=el("div",undefined,"category-head");
  for(const [t,cl] of [["Category",""],["Share of spending",""],["Count","num"],["Amount","num"]])header.append(el("span",t,cl));
  chart.append(header);const max=Math.max(summary.spending,1);
  summary.categories.forEach((cat,i)=>{
   const item=el("button",undefined,"category-row");item.type="button";item.setAttribute("data-testid","category-row");
   const name=el("span",undefined,"category-name"),dot=el("span",undefined,"cat-dot");dot.style.backgroundColor=colors[i%colors.length];name.append(dot,document.createTextNode(cat.name));
   const track=el("div",undefined,"track"),bar=el("div",undefined,"bar");bar.style.width=(cat.cents/max*100)+"%";bar.style.backgroundColor=colors[i%colors.length];
   const share=summary.spending?100*cat.cents/summary.spending:0;track.title=share.toFixed(1)+"% of spending";track.setAttribute("aria-label",share.toFixed(1)+" percent of total spending");track.append(bar);
   const count=el("span",number(cat.count),"num");count.setAttribute("data-testid","category-count");
   item.append(name,track,count,el("span",money(cat.cents),"num category-amount"));
   item.addEventListener("click",()=>{$("category").value=cat.name;page=0;render();$("search").focus()});chart.append(item);
  })
 }
 const rows=$("rows");rows.replaceChildren();
 const ordered=[...visible].sort((a,b)=>b.date.localeCompare(a.date)||a.id-b.id),pages=Math.max(1,Math.ceil(ordered.length/SIZE));
 page=Math.min(page,pages-1);$("table-summary").textContent=number(ordered.length)+" matching transactions";
 for(const r of ordered.slice(page*SIZE,page*SIZE+SIZE)){
  const tr=el("tr");tr.setAttribute("data-testid","transaction-row");
  const date=el("td"),time=el("time",formatDate(r.date));time.dateTime=r.date;time.setAttribute("data-testid","transaction-date");date.append(time);
  const description=el("td",r.description,"description");description.title=r.description;
  const cat=el("td"),select=el("select");select.setAttribute("aria-label","Category for "+r.description);
  for(const name of C.CATEGORIES){const o=el("option",name);o.value=name;select.append(o)}select.value=r.category;
  select.addEventListener("change",()=>{r.category=select.value;categoryOptions();render()});cat.append(select);
  const type=el("td",r.direction==="unknown"?r.type+" (?)":r.direction==="expense"?"Expense":r.direction[0].toUpperCase()+r.direction.slice(1),r.direction==="unknown"?"unknown":"");
  type.title="Bank type: "+r.type;
  tr.append(date,description,cat,type,el("td",money(r.cents),"num "+(r.direction==="income"?"income":"")),el("td",r.balance===null?"—":money(r.balance),"num"));rows.append(tr)
 }
 if(!ordered.length){const row=el("tr"),cell=el("td","No matching transactions.");cell.colSpan=6;row.append(cell);rows.append(row)}
 $("page-label").textContent="Page "+(page+1)+" of "+pages;
 $("prev").disabled=page===0;$("next").disabled=page>=pages-1;
}
function importText(text,name){
 lastText=text;label=name;
 try{
  const result=C.parseImport(text,$("date-format").value);data=result.transactions;rejected=result.rejected;total=result.rows;page=0;
  $("diagnostics").hidden=false;$("row-count").textContent=number(total);$("parsed-count").textContent=number(data.length);$("rejected-count").textContent=number(rejected.length);
  $("rejection-list").replaceChildren(...rejected.map(r=>el("li","Line "+r.line+": "+r.reason)));$("rejections").hidden=!rejected.length;
  const dates=data.map(r=>r.date).sort();$("from").value=dates[0]||"";$("to").value=dates[dates.length-1]||"";$("category").value="";$("search").value="";
  categoryOptions();typeMappings();$("dashboard").hidden=false;render();
  status(name+" — "+number(data.length)+" transactions imported"+(rejected.length?", "+number(rejected.length)+" rejected. Open the rejected rows below.":".")+(data.length===0?" Check date format and rejected rows.":""),!data.length||rejected.length>0)
 }catch(e){
  data=[];rejected=[];total=0;$("diagnostics").hidden=true;$("rejections").hidden=true;$("unknown-types").hidden=true;$("dashboard").hidden=true;
  status("Import failed: "+e.message,true);
 }
}
$("file").addEventListener("change",async e=>{
 const file=e.target.files[0];if(!file)return;const current=++importSeq;
 status("Reading "+file.name+"…");
 try{const text=await file.text();if(current===importSeq)importText(text,file.name)}
 catch(err){if(current===importSeq)status("Could not read the file: "+err.message,true)}
});
$("demo").addEventListener("click",()=>{importSeq++;$("date-format").value="mdy";$("file").value="";importText(demo,"Synthetic example")});
$("date-format").addEventListener("change",()=>{if(lastText)importText(lastText,label)});
for(const id of ["from","to","search","category"]){$(id).addEventListener(id==="search"?"input":"change",()=>{page=0;render()})}
$("clear-filter").addEventListener("click",()=>{$("category").value="";page=0;render()});
$("prev").addEventListener("click",()=>{page=Math.max(0,page-1);render()});
$("next").addEventListener("click",()=>{page++;render()});
$("reset").addEventListener("click",()=>{importSeq++;data=[];lastText="";label="";rejected=[];total=0;$("file").value="";$("diagnostics").hidden=true;$("rejections").hidden=true;$("unknown-types").hidden=true;$("dashboard").hidden=true;status("Cleared. Choose a CSV to begin.")});
document.body.dataset.appReady="true";
})();
