import { WebR } from "../r_runtime/node_modules/webr/dist/webr.mjs";
import fs from "node:fs/promises";
const r = new WebR();
await r.init();
await r.FS.mkdir("/home/web_user/repo");
await r.FS.mkdir("/home/web_user/repo/data");
await r.FS.mkdir("/home/web_user/repo/reports");
await r.FS.mkdir("/home/web_user/repo/analysis");
await r.FS.mkdir("/home/web_user/repo/analysis/r-onboarding");
for(const f of ["data/employment.csv","reports/onboarding_cohorts.csv"]){
  await r.FS.writeFile("/home/web_user/repo/"+f,new Uint8Array(await fs.readFile("../../"+f)));
}
await r.FS.writeFile("/home/web_user/repo/analysis/r-onboarding/analyze.R",new Uint8Array(await fs.readFile("analyze.R")));
await r.evalRVoid('setwd("/home/web_user/repo/analysis/r-onboarding"); source("analyze.R")');
for(const f of ["group_rates.csv","test_metrics.csv","r_execution.txt","onboarding_rates.pdf"]){
  await fs.writeFile(f,await r.FS.readFile("/home/web_user/repo/analysis/r-onboarding/"+f));
}
await r.close();
