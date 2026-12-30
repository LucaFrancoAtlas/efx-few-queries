"""Reproduce a single reservation and matching from a class word and two categories."""
import argparse
import json
from reserve import members, Plan, Profile

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('rows',help='0 short, 1 long bit 0, 2 long bit 1')
    parser.add_argument('categories',help='two digits from 0, 1, 2')
    args=parser.parse_args()
    h=len(args.rows)
    if h<6 or len(args.categories)!=2 or set(args.rows+args.categories)-set('012'):
        parser.error('expected at least six ternary digits and two ternary categories')
    a,b=map(int,args.categories)
    p=Profile(Plan(h),tuple(map(int,args.rows)),h<=11)
    result={'h':h,'n':h+2,'classes':args.rows,'categories':args.categories,
            'F':list(members(p.f)),'indices':'zero-based'}
    for method in (p.submitted,p.paper):
        reserve=method(a,b)
        owners,triples=p.verify(reserve,a,b,{})
        pairs=[[] for _ in range(h)]
        for one_bit,i in sorted(owners.items()):
            pairs[i].append(one_bit.bit_length()-1)
        result[method.__name__]={'R':list(members(reserve[0])),'template':reserve[1],
                                 'pairs':pairs,'triples':[list(members(t)) for t in triples]}
    print(json.dumps(result,ensure_ascii=False))

if __name__=='__main__':
    main()
