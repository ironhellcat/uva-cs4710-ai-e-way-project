import route
n,g,m=route.load(); bad=count=0
for mode,c in route.COSTS.items():
    for s in n:
        for t in n:
            a,_=route.best_first(g,s,t,c); b,_=route.best_first(g,s,t,c,route.heuristic(m,t,mode))
            count+=1
            if bool(a)!=bool(b) or (a and abs(route.totals(g,a,c)[2]-route.totals(g,b,c)[2])>1e-6): bad+=1
    print(mode,"unreachable from Rice_442:",[t for t in n if not route.best_first(g,"Rice_442",t,c)[0]])
print(count,"cases; A* differs from UCS in",bad)
