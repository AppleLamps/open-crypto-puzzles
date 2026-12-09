"""Sweep the pinned 12-word shape (subject@1 tower@3 eye@9 black@10 pyramid@11 vote@12, food this real one order plus one open word in slots 2,4-8) under given BIP39 passphrases.

Usage: python3 tools/shape_passphrase.py After,after,AFTER
Witness: plants a random valid candidate from the same space as a second target and reports whether it is re-found.
A match is written only to a local file outside the repository, never printed.
"""
import hashlib,hmac,struct,itertools,sys,time
from multiprocessing import Pool
import coincurve, base58
import os, bip_utils
P=os.path.join(os.path.dirname(bip_utils.__file__),'bip','bip39','wordlist','english.txt')
WL=open(P).read().split(); IDX={w:i for i,w in enumerate(WL)}
N=0xFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFFEBAAEDCE6AF48A03BBFD25E8CD0364141;H=0x80000000
PATHS=[[H+44,H,H,0,0],[H+44,H,H,0,1],[H,0,0],[H,H]]
def h160(b): return hashlib.new('ripemd160',hashlib.sha256(b).digest()).digest()
TARGET=base58.b58decode_check('1KfZGvwZxsvSmemoCmEV75uqcNzYBHjkHZ')[1:]
def ckd(k,c,i):
    d=(b'\0'+k if i>=H else coincurve.PublicKey.from_secret(k).format(True))+struct.pack('>I',i)
    I=hmac.new(c,d,hashlib.sha512).digest()
    return ((int.from_bytes(I[:32],'big')+int.from_bytes(k,'big'))%N).to_bytes(32,'big'),I[32:]
def valid(ws):
    n=0
    for w in ws: n=(n<<11)|IDX[w]
    ent=(n>>4).to_bytes(16,'big')
    return hashlib.sha256(ent).digest()[0]>>4==(n&15)
def hashes(m,pp):
    s=hashlib.pbkdf2_hmac('sha512',m.encode(),('mnemonic'+pp).encode(),2048)
    I=hmac.new(b'Bitcoin seed',s,hashlib.sha512).digest()
    for p in PATHS:
        k,c=I[:32],I[32:]
        for i in p: k,c=ckd(k,c,i)
        pk=coincurve.PublicKey.from_secret(k)
        yield h160(pk.format(True)); yield h160(pk.format(False))
FIXED={0:'subject',2:'tower',8:'eye',9:'black',10:'pyramid',11:'vote'}
FREE=[1,3,4,5,6,7]; REQ=['food','this','real','one','order']
def cands(open_word):
    for perm in itertools.permutations(REQ+[open_word]):
        ws=[None]*12
        for k,v in FIXED.items(): ws[k]=v
        for s,w in zip(FREE,perm): ws[s]=w
        yield ws
def job(a):
    ow,pps,targets=a; hits=[];nv=0
    seen=set()
    for ws in cands(ow):
        t=tuple(ws)
        if t in seen: continue
        seen.add(t)
        if not valid(ws): continue
        nv+=1; m=' '.join(ws)
        for pp in pps:
            for h in hashes(m,pp):
                if h in targets: hits.append((m,pp))
    return nv,hits
if __name__=='__main__':
    pps=sys.argv[1].split(',')
    # witness: plant a target from a random valid candidate in the space
    import random; random.seed(7)
    while True:
        ow=random.choice(WL); ws=list(random.choice(list(cands(ow))))
        if valid(ws): break
    planted=next(hashes(' '.join(ws),pps[-1]))
    targets={TARGET,planted}
    t=time.time(); tot=0; hits=[]
    with Pool(4) as p:
        for nv,h in p.imap_unordered(job,[(w,pps,targets) for w in WL],chunksize=8):
            tot+=nv; hits+=h
    print('valid',tot,'passphrases',len(pps),'secs',round(time.time()-t))
    print('planted re-found:', any(m==' '.join(ws) and pp==pps[-1] for m,pp in hits))
    real=[x for x in hits if not (x[0]==' '.join(ws) and x[1]==pps[-1])]
    print('TARGET MATCHES:',len(real))
    if real: open(os.path.expanduser('~/MATCH_PRIVATE.txt'),'w').write(repr(real))
