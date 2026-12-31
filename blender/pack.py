import json,struct,gzip,numpy as np
A='./makehuman-data/assets/'
def pack(f):
    b=gzip.decompress(open(A+f,'rb').read());assert b[:4]==b'MHP1';n=struct.unpack('<I',b[4:8])[0];h=json.loads(b[8:8+n]);base=8+n;base+=(-base)%4
    T={'Float32Array':'<f4','Uint16Array':'<u2','Uint8Array':'u1','Int16Array':'<i2','Uint32Array':'<u4','Int32Array':'<i4','Int8Array':'i1'}
    return h['meta'],{a['name']:np.frombuffer(b,T[a['type']],a['length'],base+a['offset'])for a in h['arrays']},len(b)-base
