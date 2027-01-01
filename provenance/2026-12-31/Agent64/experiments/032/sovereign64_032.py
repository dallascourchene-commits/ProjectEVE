import itertools as it, collections as c, json, pathlib,time
t=time.perf_counter()
ids=list(it.product(range(3),repeat=6))
contexts=list(it.product(range(3),repeat=4))
counts=c.Counter(); expressions=set(); outcomes=c.Counter(); by_context=c.defaultdict(set)
for d,i,e,k in contexts:
 for x in ids:
  # three possible actions; constraint forbids one, domain shifts suitability
  allowed=[a for a in range(3) if a!=k]
  scores={a:sum((x[j]+a*(j+1)+d)%3==i for j in range(3))+sum((x[j]+a+d)%3==e for j in range(3,6)) for a in allowed}
  a=max(allowed,key=lambda a:(scores[a],-a))
  expr=tuple((v+a*(j+1)+d)%3 for j,v in enumerate(x))
  recovered=tuple((v-a*(j+1)-d)%3 for j,v in enumerate(expr))
  counts['valid']+=a!=k
  counts['exact_inverse']+=recovered==x
  counts['optimal_local']+=scores[a]==max(scores.values())
  outcomes[a]+=1
  by_context[d,i,e,k].add((a,expr))
  expressions.add((a,expr))
result={'identities':len(ids),'contexts':len(contexts),'encounters':len(ids)*len(contexts),'counts':dict(counts),'actions':dict(outcomes),'min_distinct_per_context':min(map(len,by_context.values())),'max_distinct_per_context':max(map(len,by_context.values())),'global_distinct_action_expression':len(expressions),'elapsed_s':time.perf_counter()-t}
pathlib.Path(__file__).with_suffix('.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result))

