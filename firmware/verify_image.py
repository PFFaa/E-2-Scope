"""Validate Intel HEX checksums, image range, initial stack, reset vector and optional digest."""
from hashlib import sha256
from pathlib import Path
import argparse, struct

def checked(data_bytes, expected=None):
    image = {}
    upper = 0
    ended = False
    for n, line in enumerate(data_bytes.decode("ascii").splitlines(), 1):
        if ended or not line.startswith(":"):
            raise ValueError(f"invalid Intel HEX record at line {n}")
        if len(line)>521 or any(c not in "0123456789ABCDEFabcdef" for c in line[1:]):
            raise ValueError(f"invalid hexadecimal data at line {n}")
        block=bytes.fromhex(line[1:])
        if len(block)<5 or len(block)!=block[0]+5 or sum(block)%256:
            raise ValueError(f"length or checksum mismatch at line {n}")
        count=block[0]
        addr=int.from_bytes(block[1:3],"big")
        kind=block[3]
        data=block[4:-1]
        if kind==0:
            for i,b in enumerate(data):
                p=upper+addr+i
                if not 0x08000000<=p<0x08100000 or p in image:
                    raise ValueError(f"unexpected address 0x{p:08x}")
                image[p]=b
        elif kind==4 and count==2 and not addr:
            upper=int.from_bytes(data,"big")<<16
        elif kind==5 and count==4 and not addr:
            pass
        elif kind==1 and not count and not addr:
            ended=True
        else:
            raise ValueError(f"unsupported record at line {n}")
    if not ended:
        raise ValueError("missing EOF")
    if not all(k in image for k in range(0x08000000,0x08000008)):
        raise ValueError("missing H753 vector table")
    stack,entry=struct.unpack("<II",bytes(image[k] for k in range(0x08000000,0x08000008)))
    if stack!=0x24080000 or not (entry&1) or (entry&~1) not in image:
        raise ValueError("invalid H753 vector table")
    digest=sha256(data_bytes).hexdigest()
    if expected and digest.lower()!=expected.lower():
        raise ValueError("image SHA-256 differs")
    return digest, image, stack, entry

def inspect(path, expected=None):
    digest, image, stack, entry=checked(path.read_bytes(),expected)
    print(f"HEX validated: {len(image)} bytes; SP=0x{stack:08x}; reset=0x{entry:08x}; SHA256={digest}")
    return digest

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image",nargs="?",type=Path,default=Path(__file__).parent/"images/e2scope.hex")
    parser.add_argument("--sha256")
    args=parser.parse_args()
    inspect(args.image,args.sha256)
