import itertools,json
from pathlib import Path
cells=[(i,j,3**i*(j+1)) for i in range(3) for j in range(3)]
orders=list(itertools.permutations(range(9)))
# affine rolling transformation, order-sensitive
def fold(o,typed):
 x=0
 for k in o:
  i,j,v=cells[k]; x=(31*x+(1+3*i+j if typed else v))%65521
 return x
scalar={tuple(cells[k][2] for k in o) for o in orders}
typed={tuple(cells[k] for k in o) for o in orders}
r=dict(cells=cells,orders=len(orders),scalar_sequences=len(scalar),typed_sequences=len(typed),scalar_digest_count=len({fold(o,False) for o in orders}),typed_digest_count=len({fold(o,True) for o in orders}),scope="exhaustive permutations, not native gate geometry")
Path(__file__).with_suffix('.json').write_text(json.dumps(r,indent=2));print(json.dumps(r))

