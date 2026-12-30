"""Keeps the filming window open and runs small steps sent on a private socket."""
import socket,os,io,contextlib,traceback,time,base64,json,random,sys
from playwright.sync_api import sync_playwright
S=os.path.dirname(os.path.abspath(__file__)); P=S+"/sock/d"; os.makedirs(S+"/sock",mode=0o700,exist_ok=True)
if os.path.exists(P): os.unlink(P)
srv=socket.socket(socket.AF_UNIX); srv.bind(P); os.chmod(P,0o600); srv.listen(1); srv.settimeout(.05)
pw=sync_playwright().start()
ctx=pw.chromium.launch_persistent_context(S+"/profile",channel="chrome",headless=False,no_viewport=True,color_scheme="light",args=["--class=tutorial-film","--force-device-scale-factor=2","--disable-backgrounding-occluded-windows","--disable-renderer-backgrounding","--disable-background-timer-throttling","--disable-features=CalculateNativeWinOcclusion"],ignore_default_args=["--enable-automation"])
ctx.add_init_script(path=S+"/mask.js"); g=ctx.pages[0]
class Rec:
    on=False
    def start(s,name):
        s.d=f"{S}/takes/{name}"; os.makedirs(s.d,exist_ok=True); [os.unlink(s.d+"/"+f) for f in os.listdir(s.d)]
        s.n=0; s.t=[]; s.c=ctx.new_cdp_session(g); s.on=True
        def fr(e):
            open(f"{s.d}/{s.n:05d}.jpg","wb").write(base64.b64decode(e["data"])); s.t.append(e["metadata"]["timestamp"]); s.n+=1
            try: s.c.send("Page.screencastFrameAck",{"sessionId":e["sessionId"]})
            except Exception: pass
        s.c.on("Page.screencastFrame",fr); s.c.send("Page.startScreencast",{"format":"jpeg","quality":92,"maxWidth":2560,"maxHeight":1440}); s.t0=time.time()
    def stop(s):
        s.c.send("Page.stopScreencast"); s.on=False; json.dump(dict(t0=s.t0,t1=time.time(),t=s.t),open(s.d+"/times.json","w")); return s.n
g.set_default_timeout(6000); rec=Rec(); pos=[640,400]
def glide(l,dx=0,dy=0):
    l.scroll_into_view_if_needed(); b=l.bounding_box(); x,y=b["x"]+b["width"]/2+dx,b["y"]+b["height"]/2+dy; x0,y0=pos; k=max(12,int(((x-x0)**2+(y-y0)**2)**.5/22))
    for i in range(1,k+1):
        u=i/k; u=u*u*(3-2*u); g.mouse.move(x0+(x-x0)*u,y0+(y-y0)*u); g.wait_for_timeout(16)
    pos[:]=[x,y]
def click(l,**k): glide(l,**k); g.wait_for_timeout(250); g.mouse.down(); g.wait_for_timeout(70); g.mouse.up(); g.wait_for_timeout(500)
def typ(t): 
    for ch in t: g.keyboard.type(ch); g.wait_for_timeout(random.randint(45,110))
def shot(n="see",**k): g.screenshot(path=f"{S}/{n}.png",scale="css",**k)
def serve(srv,sys,io,contextlib,traceback,socket):
    # Steps run in the module's names; everything the loop itself needs is local.
    E=globals()
    while True:
        try: conn,_=srv.accept()
        except socket.timeout:
            try: E["g"].wait_for_timeout(30)
            except Exception:
                if not E["ctx"].pages: return
                E["g"]=E["ctx"].pages[-1]
            continue
        conn.settimeout(5); data=b""
        while True:
            part=conn.recv(65536)
            if not part: break
            data+=part
        buf=io.StringIO()
        with contextlib.redirect_stdout(buf):
            try: exec(data.decode(),E)
            except SystemExit: conn.sendall(b"bye"); E["ctx"].close(); return
            except BaseException: buf.write(traceback.format_exc()[-900:])
        try: conn.settimeout(None); conn.sendall(buf.getvalue().encode() or b"ok"); conn.close()
        except OSError: pass
serve(srv,sys,io,contextlib,traceback,socket)
