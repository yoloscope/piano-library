"""Integration check over the loopback interface. Never binds a LAN adapter."""
from pathlib import Path
import sys,socket,http.client,hashlib,time,urllib.parse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tablet.connect import Transfer,PAGE,qr_matrix,private_network,IPv4Network
import cv2,numpy as np
def decode(url):
    m=qr_matrix(url)
    assert m is not None
    cell=266//(len(m)+8);origin=(266-cell*len(m))//2
    image=np.zeros((266,266,3),np.uint8)+255
    for i,row in enumerate(m):
        for j,black in enumerate(row):
            if black:image[origin+i*cell:origin+(i+1)*cell,origin+j*cell:origin+(j+1)*cell]=[33,20,9]
    decoded,quad,qr=cv2.QRCodeDetector().detectAndDecode(image)
    assert decoded==url,(len(url),len(m),decoded)
def get(server,path,method='GET'):
    conn=http.client.HTTPConnection('127.0.0.1',server.server_port,timeout=5)
    conn.request(method,path)
    resp=conn.getresponse();data=resp.read()
    res=resp.status,resp.headers,data;conn.close()
    return res
def sample():
    for addr in ['8.8.8.8','127.0.0.1','172.15.50.10','169.254.0.1','224.0.0.1','192.0.2.1','100.64.1.1']:
        assert private_network(addr) is None
    for addr in ['192.168.100.228','172.22.1.9','10.0.0.1','10.234.185.254']:
        assert private_network(addr,'255.255.255.0').prefixlen==24
        decode('http://'+addr+':65495/AbCDef_hi-0987654321xYz_')
    previous=''
    for i in range(3):
        srv=Transfer('127.0.0.1',IPv4Network('127.0.0.0/8'))
        try:
            assert srv.server_address[0]=='127.0.0.1'
            decode(srv.url)
            assert srv.route!=previous
            for u in ['/', '/favicon.ico', '/unknown', '/../', '/..%2F', '/tablet/connect.py',srv.route+'?x=1', previous or '/blocked']:
                status,headers,content=get(srv,u)
                assert status==404 and len(content)<4096
            status,headers,data=get(srv,srv.route,'HEAD')
            assert status==200 and len(data)==0 and int(headers.get('Content-Length'))==PAGE.stat().st_size
            assert not srv.sent.is_set()
            status,headers,data=get(srv,srv.route)
            assert status==200 and data==PAGE.read_bytes()
            assert headers.get('Content-Type')=='text/html; charset=utf-8'
            assert srv.sent.wait(1)
            assert b'no-referrer' in data and len(data)>3700000
            previous=srv.route
            srv.deadline=time.monotonic()-5
            try:
                status,_,_=get(srv,srv.route)
                assert status!=200
            except (http.client.RemoteDisconnected,OSError):pass
        finally:srv.end()
        try:
            get(srv,srv.route)
            raise AssertionError('port was not closed')
        except OSError:pass
    print('Handoff OK: 7 QR scans, authorized page bytes',len(data),'sha256',hashlib.sha256(data).hexdigest()[:12])
    print('Only 127.0.0.1 used. Directory, wrong, reused and expired URLs blocked. Stop released each port.')
if __name__=='__main__':sample()

