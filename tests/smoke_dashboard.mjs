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
elements.dept.value="Customer Operations";elements.dept.handlers.change();
assert.equal(elements.hc.textContent,"198");
assert.equal(elements.annual.textContent,"47.5%");
assert.equal(elements["cohort-rate"].textContent,"16.1%");
elements.month.value="2024-01-01";elements.month.handlers.change();
assert.equal(elements.annual.textContent,"—");
assert.equal(elements["cohort-rate"].textContent,"—");
assert.match(elements["annual-note"].textContent,/12 full months/);
for(const period of elements.month.children){
  elements.month.value=period.value;
  for(const department of elements.dept.children){
    elements.dept.value=department.value;
    elements.dept.handlers.change();
    assert.match(elements.trend.innerHTML,/<svg/);
    assert.ok(elements.hc.textContent.length>0);
  }
}
console.log("Dashboard smoke test: 144 filter combinations rendered; default metrics and key edge cases verified.");
