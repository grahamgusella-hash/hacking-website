#!/usr/bin/env python3
"""Read-only local interface monitor; no packet generation or capture."""
import argparse
import ipaddress
import json
import time
from collections import deque
from pathlib import Path
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading

p = argparse.ArgumentParser()
p.add_argument("--interface", required=True)
p.add_argument("--bind", default="127.0.0.1")
a = p.parse_args()
ip = ipaddress.IPv4Address(a.bind)
if not any(ip in ipaddress.ip_network(n) for n in ("127.0.0.0/8","10.0.0.0/8","172.16.0.0/12","192.168.0.0/16")):
    p.error("Use a private host-only address or loopback.")
if a.interface not in [x.name for x in Path("/sys/class/net").iterdir()]:
    p.error("Unknown network interface")
base = Path("/sys/class/net") / a.interface / "statistics"
history = deque(maxlen=60)
lock = threading.Lock()
def sample():
    return tuple(int((base / key).read_text()) for key in ("rx_packets","rx_bytes","rx_dropped"))
def collect():
    previous = sample()
    last = time.monotonic()
    while True:
        time.sleep(1)
        current = sample()
        now = time.monotonic()
        elapsed = now-last
        rates = [round(max(0,b-a)/elapsed,1) for a,b in zip(previous,current)]
        row = dict(time=time.strftime("%H:%M:%S"), pps=rates[0], kbps=round(rates[1]*8/1000,1), drops=rates[2], total=current[0])
        with lock:
            history.append(row)
        last, previous = now,current
PAGE = """<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>HEX//LAB Private Telemetry</title><style>body{background:#080e18;color:#eef6ff;font:16px system-ui;max-width:950px;margin:30px auto;padding:20px}h1{color:#51f5aa}.card{background:#101b29;border:1px solid #25364a;border-radius:12px;padding:20px;margin:15px 0}strong{font-size:26px}pre{white-space:pre-wrap;color:#51f5aa}input{background:#17293a;color:white;padding:8px}#bars{display:flex;align-items:end;height:120px;gap:3px}#bars i{flex:1;background:#51f5aa}small{color:#9cb1c4}</style><h1>HEX//LAB — Private telemetry</h1><div class=card>Local monitor address: <strong id=addr></strong><p id=iface></p><small>Actual interface-wide counters, including background and dashboard traffic. A spike is not proof of an attack.</small></div><div class=card><p>Receive packets/sec: <strong id=pps>—</strong></p><p>Receive bandwidth: <strong id=kbps>—</strong> kb/s</p><p>Receive drops/sec: <strong id=drops>—</strong></p><p>Total received packets: <strong id=total>—</strong></p><label>Alert threshold (packets/sec) <input id=threshold type=number value=100 min=1 max=1000000></label><p id=state>Waiting for samples</p><div id=bars></div></div><div class=card><pre id=log></pre></div><script>const $=id=>document.getElementById(id);let busy=false;async function poll(){if(busy)return;busy=true;try{const response=await fetch('/metrics',{cache:'no-store'});if(!response.ok)throw Error('HTTP '+response.status);const d=await response.json();$('addr').textContent=location.hostname;$('iface').textContent='Interface: '+d.interface;const x=d.samples.at(-1);if(!x)return;for(const k of ['pps','kbps','drops','total'])$(k).textContent=x[k];const t=Math.max(1,Number($('threshold').value)||100);$('state').textContent=x.pps>=t?'ALERT: elevated receive rate':'NORMAL: below configured threshold';$('state').style.color=x.pps>=t?'#ff7e8b':'#51f5aa';const max=Math.max(1,...d.samples.map(x=>x.pps));$('bars').replaceChildren(...d.samples.map(x=>{const b=document.createElement('i');b.style.height=Math.max(1,x.pps/max*100)+'%';if(x.pps>=t)b.style.background='#ff7e8b';return b}));$('log').textContent=d.samples.slice(-12).reverse().map(x=>x.time+'  RX '+x.pps+' pps  '+x.kbps+' kb/s').join('\\n')}catch(e){$('state').textContent='Monitor disconnected: '+e.message}finally{busy=false}}poll();setInterval(poll,2000)</script>"""
class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            body=PAGE.encode(); kind="text/html; charset=utf-8"
        elif self.path == "/metrics":
            with lock:
                body=json.dumps(dict(interface=a.interface,samples=list(history))).encode()
            kind="application/json"
        else:
            self.send_error(404);return
        self.send_response(200)
        self.send_header("Content-Type",kind)
        self.send_header("Cache-Control","no-store")
        self.send_header("Content-Length",str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self,*args):
        pass
threading.Thread(target=collect,daemon=True).start()
print("Private monitor: http://%s:8765" % a.bind,flush=True)
HTTPServer((a.bind,8765),Handler).serve_forever()
