// Smoke-test the actual generated dashboard's script, including filters.
// Minimal DOM shim; execute with Node.js if available. No packages required.
import fs from "node:fs";
import vm from "node:vm";
import assert from "node:assert/strict";
const html=fs.readFileSync(new URL("../reports/dashboard.html",import.meta.url),"utf8");
const payload=html.match(/<script id="data" type="application\/json">([\s\S]*?)<\/script>/)[1];
const code=html.match(/<script>\s*("use strict";[\s\S]*?)<\/script>/)[1];
const elements={};
class Element{
  constructor(){this.textContent="";this.innerHTML="";this.value="";this.children=[];this.handlers={};}
  append(node){this.children.push(node);}
  addEventListener(event,fn){this.handlers[event]=fn;}
}
const document={
  getElementById(id){return elements[id]??(elements[id]=new Element());},
  createElement(){return new Element();}
};
document.getElementById("data").textContent=payload;
vm.runInNewContext(code,{document});
assert.equal(elements.month.children.length,24);
assert.equal(elements.dept.children.length,6);
assert.equal(elements.hc.textContent,"774");
assert.equal(elements.annual.textContent,"24.8%");
assert.equal(elements["cohort-rate"].textContent,"10.6%");
assert.match(elements.bridge.textContent,/773 \+ 18 − 17 = 774/);
assert.match(elements.trend.innerHTML,/<svg/);
assert.match(elements.comparison.innerHTML,/Customer Operations/);
assert.match(elements.insight.textContent,/Customer Operations/);
assert.match(elements.rank.innerHTML,/Customer Operations.*47.5% ↑/);
assert.match(elements["rank-description"].textContent,/24.8%/);
assert.match(elements["cohort-detail"].textContent,/19 early departures among 179 eligible hires/);
assert.match(elements["cohort-trend"].innerHTML,/<svg/);
assert.match(elements["series-table"].innerHTML,/Dec 2025/);
assert.match(elements.comparison.innerHTML,/19<\/td><td>179/);
elements.dept.value="Customer Operations";elements.dept.handlers.change();
assert.equal(elements.hc.textContent,"198");
assert.equal(elements.annual.textContent,"47.5%");
assert.equal(elements["cohort-rate"].textContent,"16.1%");
assert.match(elements["cohort-compare"].innerHTML,/16.1%.*Company.*10.6%/);
assert.match(elements["cohort-detail"].textContent,/10 early departures among 62 eligible hires/);
elements.month.value="2024-01-01";elements.month.handlers.change();
assert.equal(elements.annual.textContent,"—");
assert.equal(elements["cohort-rate"].textContent,"—");
assert.match(elements["annual-note"].textContent,/12 full months/);
assert.match(elements.rank.innerHTML,/12 complete months/);
assert.match(elements["cohort-trend"].innerHTML,/No fully observed cohort/);
for(const period of elements.month.children){
  elements.month.value=period.value;
  for(const department of elements.dept.children){
    elements.dept.value=department.value;
    elements.dept.handlers.change();
    assert.match(elements.trend.innerHTML,/<svg/);
    assert.ok(elements.hc.textContent.length>0);
    assert.ok(elements.rank.innerHTML.length>0);
    assert.ok(elements["series-table"].innerHTML.length>0);
    assert.ok(elements["cohort-trend"].innerHTML.length>0);
    assert.doesNotMatch(elements.rank.innerHTML+elements["cohort-trend"].innerHTML+elements["series-table"].innerHTML,/NaN|undefined/);
  }
}
console.log("Dashboard smoke test: 144 filter combinations rendered; default metrics and key edge cases verified.");
