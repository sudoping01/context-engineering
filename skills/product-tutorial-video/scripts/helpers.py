# Sent once to the filming window: ./step < helpers.py
import re
def see(l,lo=150,hi=520):
    for _ in range(90):
        b=l.bounding_box(); y=b["y"]+b["height"]/2
        if lo<=y<=hi: break
        d=y-(lo+hi)/2; g.mouse.wheel(0,max(-34,min(34,d))); g.wait_for_timeout(16)
    g.wait_for_timeout(250)
def ck(l,**k): see(l); click(l,**k)
def nxt(t): ck(g.get_by_role("button",name=t)); g.wait_for_timeout(1100)
marks={}
def mk(n): marks[n]=time.time()
def end(name): print(name,"frames",rec.stop()); json.dump(marks,open(S+f"/takes/{name}-marks.json","w")); marks.clear()
# Films the dashboard while the person pastes. Reads only whether a field is filled, never its value.
def filled(i): return g.evaluate("i=>document.getElementById(i).value.length>20",i)
def wait_paste(i,s=600):
    e=time.time()+s
    while time.time()<e:
        if filled(i): return True
        g.wait_for_timeout(120)
    raise RuntimeError("nothing pasted in "+i)
