import route, itertools
n,g,m=route.load()
pairs=list(itertools.permutations(n,2))
for mode,c in route.COSTS.items():
    u=a=b=worse=k=0; extra=0
    for s,t in pairs:
        p,eu=route.best_first(g,s,t,c)
        if not p: continue
        _,ea=route.best_first(g,s,t,c,route.heuristic(m,t,mode)); q,eb=route.bfs(g,s,t,c)
        o=route.totals(g,p,c)[2]; x=route.totals(g,q,c)[2]
        k+=1;u+=eu;a+=ea;b+=eb
        if x>o+1e-6: worse+=1; extra+=(x-o)/o
    print(f"{mode}: pairs={k}/{len(pairs)} expanded UCS={u/k:.1f} A*={a/k:.1f} BFS={b/k:.1f}; BFS worse {100*worse/k:.0f}% by avg {100*extra/max(worse,1):.0f}%")
rooms=[x for x in n if n[x]["type"] in("room","entrance")]
rp=list(itertools.permutations(rooms,2))
def paths():
    n,g,m=route.load(); return [route.best_first(g,s,t,route.COSTS[MODE])[0] for s,t in rp]
for MODE,name,vals in [("fastest","METERS_PER_PIXEL",[0.3,0.5]),("fastest","ELEVATOR_WAIT",[10,60]),("fastest","STAIRS_UP",[10,25])]:
    base=getattr(route,name); ref=paths()
    for v in vals:
        setattr(route,name,v); print(f"{name} {base}->{v}: {100*sum(x!=y for x,y in zip(ref,paths()))/len(rp):.1f}% of routes change")
    setattr(route,name,base)
for w in [1.0,0.7,0.5,0.3,0.1]:
    route.INDOOR_WEIGHT=w; n,g,m=route.load(); T=O=0
    for s,t in rp:
        s_,o_,_=route.totals(g,route.best_first(g,s,t,route.COSTS["most_ac"])[0],route.COSTS["most_ac"]); T+=s_;O+=o_
    print(f"indoor weight {w}: avg total {T/len(rp):.0f}s, outside {O/len(rp):.0f}s")
print(len(rp),"room/entrance pairs")
