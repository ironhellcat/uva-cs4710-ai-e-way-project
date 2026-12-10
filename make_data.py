import csv
T=lambda x,y:(round(x/3),round(80+y/3))   # points read from enlarged map crops
B=lambda x,y:(round(x/3),round(380+y/3))
N={}
def node(i,b,fl,typ,p): N[i]=(i,b,fl,typ,*p)
E=[]
def edge(a,b,kind,indoor,acc,src="map estimate"): E.append((a,b,kind,indoor,acc,src,""))
# building hubs (floor 1)
hubs={"rice":T(640,440),"olsson":T(560,770),"small":T(1060,615),"mec":B(1070,150),
"th_e":B(390,110),"th_d":B(730,120),"th_c":B(290,620),"th_b":B(730,620),"th_a":B(500,930),
"jesser":B(1110,550),"cheme":B(1100,800),"wils":B(1390,650)}
for k,p in hubs.items(): node(k+"_1",k,1,"hall",p)
def entrance(i,b,p,acc):
    node(i,b,1,"entrance",p); edge(i,b+"_1","hall",1,int(acc),"assumed indoor layout")
entrance("rice_east","rice",T(840,437),1); entrance("rice_west","rice",T(365,553),1)
entrance("olsson_east","olsson",T(835,735),0); entrance("olsson_south","olsson",T(563,860),1)
entrance("small_west","small",T(850,613),1); entrance("mec_north","mec",T(1052,808),0)
entrance("mec_south","mec",B(1090,400),1); entrance("the_north","th_e",B(310,50),0)
entrance("the_east","th_e",B(510,122),0); entrance("thd_east","th_d",B(825,190),1)
entrance("thd_west","th_d",B(635,190),0); entrance("thc_north","th_c",B(380,525),1)
entrance("thc_east","th_c",B(350,788),0); entrance("thb_west","th_b",B(655,746),0)
entrance("tha_south","th_a",B(505,1018),1); entrance("jesser_north","jesser",B(1075,450),1)
entrance("cheme_north","cheme",B(1075,728),1); entrance("wils_west","wils",B(1295,680),1)
entrance("wils_north","wils",B(1405,320),1)
# walkway junctions
for i,p in {"j_rice_plaza":T(860,545),"j_way_olsson":T(855,735),"j_way_mec":T(855,835),
"j_stair_top":T(1110,825),"j_olsson_sw":B(560,60),"j_way_the":B(860,125),"j_way_mid":B(880,430),
"j_way_s":B(880,862),"j_court":B(600,505),"j_mec_plaza":B(1030,430),"j_wils_path":B(1295,860),
"j_wils_n":B(1320,420),"j_the_path":B(600,300),"j_mccormick":B(800,1100)}.items():
    node(i,"outdoor",1,"junction",p)
def walk(a,b,acc=1): edge(a,b,"path",0,acc)
def stairs(a,b): edge(a,b,"outdoor_stairs",0,0)
walk("rice_east","j_rice_plaza"); walk("j_rice_plaza","small_west"); walk("j_rice_plaza","j_way_olsson")
walk("j_way_olsson","olsson_east"); walk("j_way_olsson","j_way_mec")
stairs("j_way_mec","j_stair_top"); walk("j_stair_top","mec_north")
walk("rice_west","the_north",0); walk("olsson_south","j_olsson_sw"); walk("j_olsson_sw","j_way_the")
walk("j_way_mec","j_way_the"); stairs("the_east","j_olsson_sw"); walk("j_way_the","thd_east")
walk("j_olsson_sw","thd_west"); walk("j_olsson_sw","j_the_path"); walk("j_the_path","thd_west")
stairs("j_the_path","j_court"); walk("j_court","thc_north"); walk("j_court","thc_east"); walk("j_court","thb_west")
walk("j_way_the","j_way_mid"); stairs("j_way_mid","j_mec_plaza"); walk("j_mec_plaza","mec_south")
walk("j_mec_plaza","jesser_north"); walk("j_way_mid","j_way_s"); stairs("j_way_s","cheme_north")
walk("j_way_s","j_mccormick"); walk("j_mccormick","tha_south"); walk("j_mec_plaza","j_wils_n")
walk("j_wils_n","wils_north"); walk("j_wils_n","wils_west"); walk("wils_west","j_wils_path")
walk("j_wils_path","j_mccormick"); stairs("j_way_s","thb_west")
node("j_ramp","outdoor",1,"junction",B(920,640))
walk("j_way_mid","j_ramp")
edge("j_ramp","j_mec_plaza","ramp",0,1,"ramp shown on map; endpoints assumed")
node("canopy_n","outdoor",1,"junction",T(420,852))
node("canopy_s","outdoor",1,"junction",B(420,70))
edge("canopy_n","canopy_s","covered_path",0,0,"confirmed by team: outdoor with canopy; step-free not checked")
edge("canopy_n","olsson_1","hall",1,0,"assumed door")
edge("canopy_s","th_e_1","hall",1,0,"assumed door")
# floors and rooms
def floors(b,levels,elevator=True,rooms={}):
    p=hubs[b]
    for fl in levels:
        if fl!=1: node(f"{b}_{fl}",b,fl,"hall",p)
    order=sorted(levels,key=lambda f:0 if f=="B" else int(f))
    for lo,hi in zip(order,order[1:]): edge(f"{b}_{lo}",f"{b}_{hi}","stairs",1,0,"assumed")
    if elevator:
        for i,lo in enumerate(order):
            for hi in order[i+1:]: edge(f"{b}_{lo}",f"{b}_{hi}","elevator",1,1,"elevator shown on map; floors assumed")
    for room,fl in rooms.items():
        node(room,b,fl,"room",(p[0]+15,p[1])); edge(f"{b}_{fl}",room,"hall",1,1,"assumed")
floors("rice",["B",1,2,3,4],rooms={"Rice_442":4})
floors("olsson",["B",1,2],rooms={"Olsson_271":2})
floors("mec",[1,2],rooms={"MEC_205":2})
chain=["rice_B","tunnel_1","tunnel_2","tunnel_3","olsson_B"]
for i,p in enumerate([T(480,500),T(430,545),T(410,620)],1): node(f"tunnel_{i}","outdoor" if False else "tunnel","B","junction",p)
for a,b in zip(chain,chain[1:]): edge(a,b,"tunnel",1,0,"confirmed by team: basement to basement; shape from map")
with open("nodes.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow("id building floor type x y".split()); w.writerows(N.values())
with open("edges.csv","w",newline="") as f:
    w=csv.writer(f); w.writerow("from to kind indoor accessible source measured_seconds".split()); w.writerows(E)
