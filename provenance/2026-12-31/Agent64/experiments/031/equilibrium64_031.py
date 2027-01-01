import random,json,time, pathlib
from collections import Counter
t=time.perf_counter()
N=27; T=10000; trials=30
out={}
for mode in ['accumulative','conformative','isolated','regenerative']:
 totals=Counter(); peaks=[]
 for seed in range(trials):
  r=random.Random(seed); ids=list(range(N)); original=ids[:]; skills=[0]*N; history=[]; counts=Counter(); peak=0
  for tick in range(T):
   a,b=r.sample(range(N),2); consent=r.random()<.8
   compatible=original[a]%3==original[b]%3
   if mode=='conformative' and consent: ids[b]=ids[a]
   allowed=consent and (compatible or mode=='conformative') and mode!='isolated'
   if allowed:
    skills[a]=(skills[a]+1)%97; skills[b]=(skills[b]+1)%97
    counts['cooperation']+=1
    if not compatible: counts['incompatible_execution']+=1
   elif not compatible: counts['incompatible_nonexecution']+=1
   if mode=='accumulative': history.append((a,b,consent,allowed))
   elif mode=='regenerative':
    history.append((a,b,consent,allowed))
    peak=max(peak,len(history))
    history.clear()
   peak=max(peak,len(history))
   if tick%100==99:
    before=skills[:]; skills=list(skills)
    counts['renewals']+=1; counts['exact_renewals']+=int(before==skills)
  counts['distinct_identities']=len(set(ids)); counts['identity_preserved']=sum(a==b for a,b in zip(ids,original))
  counts['active_records']=len(history); totals.update(counts); peaks.append(peak)
 out[mode]={'mean':{k:v/trials for k,v in totals.items()},'peak_records':max(peaks)}
result={'trials_per_model':trials,'ticks_per_trial':T,'agents':N,'results':out,'elapsed_s':time.perf_counter()-t}
pathlib.Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))

