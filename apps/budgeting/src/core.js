/* Pure CSV and finance functions; no DOM, network, or external libraries. */
(function (root) {
  "use strict";
  const HEADERS = ["transaction description","transaction date","transaction type","transaction amount","balance"];
  const normalize = s => String(s ?? "").replace(/^\uFEFF/, "").trim().toLowerCase().replace(/[\s_]+/g, " ");
  function csvRows(text, delimiter) {
    const rows = []; let row = [], field = "", quoted = false, line = 1, start = 1;
    const push = () => { row.push(field); field = ""; if (row.some(x => x.trim())) rows.push({line:start, values:row}); row = []; };
    text = text.replace(/^\uFEFF/, "");
    for (let i = 0; i < text.length; i++) {
      const c = text[i];
      if (quoted) {
        if (c === '"' && text[i+1] === '"') { field += '"'; i++; }
        else if (c === '"') quoted = false;
        else { field += c; if (c === "\n") line++; }
      } else if (c === '"' && !field.trim()) { field = ""; quoted = true; }
      else if (c === delimiter) { row.push(field); field = ""; }
      else if (c === "\r" || c === "\n") {
        if (c === "\r" && text[i+1] === "\n") i++;
        push(); line++; start = line;
      } else field += c;
    }
    if (quoted) throw Error("Unclosed quoted field at line " + start);
    if (field.length || row.length) push();
    return rows;
  }
  function dateISO(raw, format = "mdy") {
    const s = String(raw ?? "").trim();
    let y,m,d, match;
    if ((match = s.match(/^(\d{4})-(\d{2})-(\d{2})$/))) {
      [,y,m,d] = match.map(Number);
    } else if ((match = s.match(/^(\d{1,4})[/-](\d{1,2})[/-](\d{1,4})$/))) {
      const a = Number(match[1]), b = Number(match[2]), c = Number(match[3]);
      if (format === "ymd") [y,m,d] = [a,b,c];
      else [m,d,y] = [a,b,c];
      if (y < 100) y += 2000;
    } else return null;
    if (!(y >= 1900 && y <= 2199 && m >= 1 && m <= 12 && d >= 1 && d <= 31)) return null;
    const dt = new Date(Date.UTC(y,m-1,d));
    if (dt.getUTCFullYear() !== y || dt.getUTCMonth() !== m-1 || dt.getUTCDate() !== d) return null;
    return [y,String(m).padStart(2,"0"),String(d).padStart(2,"0")].join("-");
  }
  function cents(raw) {
    let s = String(raw ?? "").trim().replace(/^\((.*)\)$/, "-$1").replace(/\$/g,"").replace(/,/g,"");
    if (!/^[+-]?\d+(?:\.\d{1,2})?$/.test(s)) return null;
    const negative = s.startsWith("-");
    s = s.replace(/^[+-]/,"");
    const [a,b=""] = s.split(".");
    const n = Number(a)*100 + Number(b.padEnd(2,"0"));
    return Number.isSafeInteger(n) ? (negative ? -n : n) : null;
  }
  const RULES = [
    ["Housing & Rent", /\b(rent|apartment|mortgage|property management|pike run)\b/i],
    ["Groceries", /whole foods|trader joe|aldi|shoprite|shop rite|wegmans|grocery|groceries|stop.?shop|lidl|kroger|costco|acme|food market|supermarket/i],
    ["Restaurants & Dining", /starbucks|dunkin|restaurant|pizza|cafe|coffee|mcdonald|chipotle|doordash|uber eats|grubhub|wendy|burger|dining|taco|panera/i],
    ["Utilities", /pse.?g|pseg|xfinity|comcast|verizon|electric|utility|utilities|water bill|internet|tmobile|t-mobile/i],
    ["Transportation & Fuel", /shell|exxon|mobil|sunoco|chevron|bp gas|gas station|fuel|uber\b|lyft|ez.pass|toll|parking|nj transit/i],
    ["Automotive", /autozone|advance auto|oreilly|o'reilly|mechanic|auto repair|tire|jiffy lube|bmw service/i],
    ["Health & Fitness", /la fitness|planet fitness|gym|boxing|fitness|sporting goods/i],
    ["Healthcare", /pharmacy|cvs|walgreens|doctor|hospital|dental|medical|healthcare/i],
    ["Subscriptions", /netflix|spotify|apple\.com\/bill|hulu|openai|chatgpt|youtube premium|membership|subscription/i],
    ["Travel", /airline|hotel|airbnb|booking\.com|delta air|united air|expedia/i],
    ["Insurance", /insurance|geico|progressive|allstate|state farm/i],
    ["Education & Student Loans", /nelnet|mohela|student loan|tuition|university/i],
    ["Entertainment", /cinema|movie|ticketmaster|theater|steam games|playstation|xbox/i],
    ["Personal Care", /barber|salon|spa|haircut|nail salon/i],
    ["Shopping", /amazon|amzn|target|walmart|wayfair|ikea|best buy|ebay|etsy|macy|shopping|clothing/i],
  ];
  const CATEGORIES = [...new Set([...RULES.map(x=>x[0]), "Uncategorized","Other","Income","Transfers","Refunds"])];
  function typeDirection(t, description) {
    const type = normalize(t), desc = normalize(description);
    if (/\b(refund|reversal|rebate)\b/.test(type)) return "refund";
    if (/\btransfer\b|credit card payment|card payment/.test(type) || /\b(account transfer|online transfer|transfer to|transfer from|credit card payment|card payment)\b/.test(desc)) return "transfer";
    if (/\b(debit|withdrawal|purchase|withdraw|expense|check|cheque|pos|payment|outflow)\b/.test(type) || type === "dr" || type === "d") return "expense";
    if (/\b(credit|deposit|income|payroll|inflow)\b/.test(type) || type === "cr" || type === "c") return "income";
    return "unknown";
  }
  function categoryFor(description, direction) {
    if (direction === "income") return "Income";
    if (direction === "transfer") return "Transfers";
    if (direction === "refund") return "Refunds";
    return RULES.find(([,p])=>p.test(description))?.[0] || "Uncategorized";
  }
  function parseImport(text, format="mdy") {
    let source = null, indexes = null;
    for (const delimiter of [",","\t",";"]) {
      try {
        const r = csvRows(text,delimiter); if (!r.length) continue;
        const headers = r[0].values.map(normalize);
        const ix = HEADERS.map(h=>headers.indexOf(h));
        if (ix.every(i=>i>=0)) { source=r; indexes=ix; break; }
      } catch(e) { if (delimiter === "," && /Unclosed/.test(e.message)) throw e; }
    }
    if (!source) throw Error("CSV headers not recognized. Expected: " + HEADERS.join(", ") + ". Check the delimiter and header row.");
    const transactions=[], rejected=[];
    for (const r of source.slice(1)) {
      const [description,date,type,amount,balance]=indexes.map(i=>String(r.values[i]??"").trim());
      const iso = dateISO(date,format), a = cents(amount), b = balance ? cents(balance) : null;
      let why = [];
      if (!description) why.push("missing transaction description");
      if (!iso) why.push("invalid date: "+date);
      if (a === null) why.push("invalid amount: "+amount);
      if (balance && b === null) why.push("invalid balance: "+balance);
      if (why.length) { rejected.push({line:r.line, reason:why.join("; ")}); continue; }
      const direction=typeDirection(type,description);
      transactions.push({id:r.line, date:iso, description, type:type||"(blank)", cents:Math.abs(a), balance:b, direction, category:categoryFor(description,direction)});
    }
    return {transactions,rejected,rows:source.length-1};
  }
  function summarize(rows) {
    let spending=0,income=0,unknown=0,transfers=0,refunds=0, expenses=0; const cats = new Map();
    for (const row of rows) {
      if (row.direction==="expense") {
        spending+=row.cents; expenses++;
        const c=cats.get(row.category)||{name:row.category,count:0,cents:0};
        c.count++; c.cents+=row.cents; cats.set(row.category,c);
      } else if(row.direction==="income") income+=row.cents;
      else if(row.direction==="transfer") transfers++;
      else if(row.direction==="refund") refunds+=row.cents;
      else unknown++;
    }
    return {spending,income,unknown,transfers,refunds,expenses,categories:[...cats.values()].sort((a,b)=>b.cents-a.cents)};
  }
  const api={HEADERS,CATEGORIES,dateISO,cents,csvRows,typeDirection,categoryFor,parseImport,summarize};
  if (typeof module!=="undefined" && module.exports) module.exports=api;
  else root.BudgetCore=api;
})(typeof globalThis!=="undefined"?globalThis:this);
