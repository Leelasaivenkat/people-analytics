"""Independent pure-Python cross-check, no external dependencies."""
import csv, math, datetime
from pathlib import Path
root=Path(__file__).parent
rows=list(csv.DictReader((root/'../../data/employment.csv').open()))
assert len({r['employee_id'] for r in rows})==len(rows)
cutoff=datetime.date(2025,12,31); lower=datetime.date(2025,1,1)
count=[[0,0],[0,0]]
for row in rows:
    hire=datetime.date.fromisoformat(row['hire_date'])
    term=datetime.date.fromisoformat(row['termination_date']) if row['termination_date'] else None
    assert term is None or term>=hire
    if lower<=hire and hire+datetime.timedelta(days=90)<=cutoff:
        early=term is not None and term<=cutoff and (term-hire).days<=90
        count[int(row['department']!='Customer Operations')][int(not early)]+=1
assert count==[[10,52],[9,108]],count
a,b=count[0]; c,d=count[1]; n1=a+b; n2=c+d; n=n1+n2; k=a+c
def pmf(x): return math.comb(n1,x)*math.comb(n2,k-x)/math.comb(n,k)
pobs=pmf(a)
fisher=sum(pmf(i) for i in range(max(0,k-n2),min(n1,k)+1) if pmf(i)<=pobs*(1+1e-12))
def wilson(x,n):
    p=x/n; z=1.959963984540054
    denom=1+z*z/n
    center=(p+z*z/(2*n))/denom
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/denom
    return center-half,center+half
p1=a/n1;p2=c/n2; lo1,hi1=wilson(a,n1);lo2,hi2=wilson(c,n2)
expected={'fisher_p_two_sided':fisher,'risk_difference':p1-p2,
          'risk_difference_ci95_lower':p1-p2-math.hypot(p1-lo1,hi2-p2),
          'risk_difference_ci95_upper':p1-p2+math.hypot(hi1-p1,p2-lo2),
          'risk_ratio':p1/p2}
result={r['metric']:float(r['value']) for r in csv.DictReader((root/'test_metrics.csv').open())}
for key,v in expected.items():
    assert math.isclose(v,result[key],rel_tol=1e-11,abs_tol=1e-11),(key,v,result[key])
rates=list(csv.DictReader((root/'group_rates.csv').open()))
for i,(x,other) in enumerate(count):
    r=rates[i]; n=x+other; l,u=wilson(x,n)
    assert (int(r['eligible']),int(r['early_exits']))==(n,x)
    for key,val in [('rate',x/n),('ci95_lower',l),('ci95_upper',u)]:
        assert math.isclose(float(r[key]),val,rel_tol=1e-11,abs_tol=1e-11)
print('PASS: exact cohort counts, two-sided Fisher hypergeometric p-value, risk difference, risk ratio, Wilson and Newcombe intervals independently reproduced.')
