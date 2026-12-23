import sys,zlib,struct
d=open(sys.argv[1],'rb').read();h,_,b=d.partition(b'255\n');w,ht=map(int,h.split()[1:3])
raw=b''.join(b'\0'+b[y*w*3:(y+1)*w*3] for y in range(ht));c=lambda t,x:struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x))
open(sys.argv[2],'wb').write(b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',w,ht,8,2,0,0,0))+c(b'IDAT',zlib.compress(raw,6))+c(b'IEND',b''))
