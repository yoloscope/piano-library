"""Optional, user-started, single-page handoff from a Windows PC to the owner's tablet."""
from pathlib import Path
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from ipaddress import IPv4Interface, IPv4Network, IPv4Address
from secrets import token_urlsafe, compare_digest
from threading import Thread,Event
import socket, time
PAGE=Path(__file__).resolve().parents[1]/'巴拉莱卡-跟弹练习.html'
LIMIT=600
PRIVATE=tuple(map(IPv4Network,['192.168.0.0/16','10.0.0.0/8','172.16.0.0/12']))

def private_network(addr,mask=None):
    ip=IPv4Address(addr)
    block=next((net for net in PRIVATE if ip in net),None)
    if not block:return None
    try:
        network=IPv4Interface(f'{ip}/{mask or 24}').network
    except ValueError:network=IPv4Interface(f'{ip}/24').network
    return network if network.subnet_of(block) else IPv4Interface(f'{ip}/24').network

def interfaces():
    """Only read this PC's assigned addresses. Do not contact any remote host."""
    result=[]
    try:
        import psutil
        status=psutil.net_if_stats()
        for name,items in psutil.net_if_addrs().items():
            if name in status and not status[name].isup:continue
            for item in items:
                if item.family!=socket.AF_INET:continue
                net=private_network(item.address,item.netmask)
                if net is not None:result.append((name,item.address,net))
    except (ImportError,OSError):pass
    if not result:
        try:
            for addr in sorted({s[4][0] for s in socket.getaddrinfo(socket.gethostname(),None,socket.AF_INET)}):
                net=private_network(addr)
                if net is not None:result.append(('本机网络',addr,net))
        except OSError:pass
    def preference(row):
        n=row[0].lower()
        return (any(v in n for v in ['virtual','vpn','wsl','vethernet','vmware','tailscale','docker']),
                not any(v in n for v in ['wifi','wi-fi','wlan','无线']),not row[1].startswith('192.168.'))
    return sorted(result,key=preference)

def qr_matrix(url):
    try:from reportlab.graphics.barcode import qrencoder as qr
    except ImportError:return None
    code=qr.QRCode(None,qr.QRErrorCorrectLevel.M)
    code.addData(url);code.make()
    n=code.getModuleCount()
    return [[bool(code.isDark(y,x)) for x in range(n)] for y in range(n)]

class PracticeHandler(BaseHTTPRequestHandler):
    server_version='Practice'
    sys_version=''
    def log_message(self,*a):pass
    def do_HEAD(self):self.deliver(False)
    def do_GET(self):self.deliver(True)
    def deliver(self,body):
        srv=self.server
        if (time.monotonic()>=srv.deadline or not srv.allowed.is_set() or
            not compare_digest(self.path.encode('utf-8'),srv.route.encode('ascii'))):
            self.send_error(404);return
        self.send_response(200)
        self.send_header('Content-Type','text/html; charset=utf-8')
        self.send_header('Cache-Control','no-store, max-age=0')
        self.send_header('Referrer-Policy','no-referrer')
        self.send_header('X-Content-Type-Options','nosniff')
        self.send_header('Content-Security-Policy',"frame-ancestors 'none'; base-uri 'none'; object-src 'none'")
        self.send_header('Content-Length',str(len(srv.page)));self.end_headers()
        if body:
            try:
                self.wfile.write(srv.page);self.wfile.flush();srv.sent.set()
            except OSError:pass

class Transfer(ThreadingHTTPServer):
    allow_reuse_address=False
    daemon_threads=True
    def __init__(self,addr,network):
        if not (addr=='127.0.0.1' and network==IPv4Network('127.0.0.0/8')):
            if private_network(addr) is None or IPv4Address(addr) not in network or not any(network.subnet_of(n) for n in PRIVATE):
                raise ValueError('请选择当前 Wi-Fi 或家庭网络的本地地址。')
        self.page=PAGE.read_bytes()
        self.network=network;self.allowed=Event();self.sent=Event()
        self.route='/'+token_urlsafe(18)
        self.deadline=time.monotonic()+LIMIT
        super().__init__((addr,0),PracticeHandler)
        self.url=f'http://{addr}:{self.server_port}{self.route}'
        self.allowed.set()
        self.worker=Thread(target=self.serve_forever,args=(.15,),daemon=True)
        self.worker.start()
    def verify_request(self,sock,peer):
        sock.settimeout(12)
        return self.allowed.is_set() and IPv4Address(peer[0]) in self.network and time.monotonic()<self.deadline
    def handle_error(self,*args):pass
    def end(self):
        self.allowed.clear();self.shutdown();self.server_close()
        self.worker.join(timeout=1)

def launch():
    import tkinter as tk
    from tkinter import ttk
    root=tk.Tk();root.title('巴拉莱卡 · 平板扫码')
    root.configure(bg='#0c1a2b')
    family='Microsoft YaHei UI'
    box=tk.Frame(root,bg='#0c1a2b',padx=26,pady=20)
    box.pack(fill='both',expand=True)
    def label(text,size=10,color='#c4d8ef',bold=False):
        return tk.Label(box,text=text,fg=color,bg='#0c1a2b',font=(family,size,'bold' if bold else 'normal'),justify='center',wraplength=466)
    def button(text,command,emph=False):
        return tk.Button(box,text=text,command=command,font=(family,11,'bold' if emph else 'normal'),
            bg='#ffc267' if emph else '#233b54',fg='#192739' if emph else 'white',
            activebackground='#60e4d7',activeforeground='#0c1a2b',padx=15,pady=5,borderwidth=0,cursor='hand2')
    label('巴拉莱卡  /  平板跟弹',17,'#fff4d9',True).pack(pady=(0,9))
    label('电脑和平板连到同一可信 Wi-Fi，在电脑上选好网络。').pack()
    label('只临时提供这一个练习页，链接 10 分钟后失效。',10,'#90e7df').pack(pady=(3,10))
    choose=ttk.Combobox(box,state='readonly',font=(family,10),width=41)
    choose.pack(fill='x',pady=5,ipady=4)
    pane=tk.Canvas(box,width=266,height=266,bg='white',highlightthickness=0)
    note=label('',10,'#c7ddf3'); address=tk.Entry(box,justify='center',font=('Consolas',10),width=54,readonlybackground='#172d45',fg='white',bd=0)
    info=label('',10,'#9fbedc');notify=label('',10,'#ffdb9c')
    session=None;networks=[]
    def refresh():
        nonlocal networks
        networks=interfaces()
        choose['values']=[f'{name}    {ip}' for name,ip,net in networks]
        if networks:choose.current(0)
        if not PAGE.is_file():notify.config(text='没找到练习页。请先完整解压，再从原文件夹打开。')
        elif not networks:notify.config(text='请先连上家庭 Wi-Fi，再点“刷新网络”。')
        else:notify.config(text='点下方按钮才会开始连接。')
        show.config(state='normal' if networks and PAGE.is_file() else 'disabled')
    def stop(reason='已停止连接。已加载好的练习页仍可使用。'):
        nonlocal session
        old=session;session=None
        if old:old.end()
        for w in [pane,address,copy,note,info,halt]:w.pack_forget()
        choose.config(state='readonly');show.pack(pady=6);reloadNet.pack(pady=4)
        notify.configure(text=reason)
    def close():
        if session:session.end()
        root.destroy()
    def copyLink():
        if not session:return
        root.clipboard_clear();root.clipboard_append(session.url);notify.config(text='临时地址已复制。')
    def tick(active):
        if active is not session:return
        secs=max(0,int(active.deadline-time.monotonic()+.99))
        if not secs:stop('链接已到期。可以重新生成，已加载的练习页仍可用。');return
        prefix='练习页已发送' if active.sent.is_set() else '等待平板扫码'
        info.config(text=f'{prefix}    ·    剩余 {secs//60}:{secs%60:02}')
        root.after(400,lambda:tick(active))
    def begin():
        nonlocal session
        if session or choose.current()<0:return
        name,addr,net=networks[choose.current()]
        try:session=Transfer(addr,net)
        except (OSError,ValueError):
            notify.config(text='连接失败。请检查练习文件，或刷新网络再试。');return
        choose.config(state='disabled')
        show.pack_forget();reloadNet.pack_forget()
        try:mat=qr_matrix(session.url)
        except Exception:mat=None
        if mat:
            n=len(mat);cell=266//(n+8);offset=(266-cell*n)//2
            pane.delete('all')
            for i,row in enumerate(mat):
                for j,filled in enumerate(row):
                    if filled:pane.create_rectangle(offset+j*cell,offset+i*cell,offset+(j+1)*cell,offset+(i+1)*cell,fill='#091421',outline='')
            pane.pack(pady=(9,4))
        else:note.config(text='在平板浏览器里打开下面的临时地址。')
        if mat:note.config(text='用平板相机扫描，在浏览器里打开。')
        note.pack(pady=(4,6));address.config(state='normal');address.delete(0,'end')
        address.insert(0,session.url);address.config(state='readonly');address.pack(fill='x',ipady=5)
        copy.pack(pady=6);info.pack(pady=3);halt.pack(pady=(8,0))
        notify.config(text='页面加载好后就能关闭本窗口。请勿转发临时链接。')
        tick(session)
    show=button('生成临时二维码',begin,True)
    reloadNet=button('刷新网络',refresh)
    copy=button('复制临时链接',copyLink)
    halt=button('停止连接',stop,True)
    notify.pack(pady=6);show.pack(pady=6);reloadNet.pack(pady=4)
    refresh();root.protocol('WM_DELETE_WINDOW',close);root.mainloop()

if __name__=='__main__':launch()

