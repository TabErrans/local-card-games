"""Capture the test container's virtual screen; standard library + libX11 only."""
import ctypes as c,struct,zlib,sys
from pathlib import Path
class XImage(c.Structure):
    _fields_=[('width',c.c_int),('height',c.c_int),('xoffset',c.c_int),('format',c.c_int),('data',c.c_void_p),('byte_order',c.c_int),('bitmap_unit',c.c_int),('bitmap_bit_order',c.c_int),('bitmap_pad',c.c_int),('depth',c.c_int),('bytes_per_line',c.c_int),('bits_per_pixel',c.c_int),('red_mask',c.c_ulong),('green_mask',c.c_ulong),('blue_mask',c.c_ulong)]
x=c.CDLL('libX11.so.6');x.XOpenDisplay.argtypes=[c.c_char_p];x.XOpenDisplay.restype=c.c_void_p
x.XDefaultRootWindow.argtypes=[c.c_void_p];x.XDefaultRootWindow.restype=c.c_ulong
x.XGetImage.argtypes=[c.c_void_p,c.c_ulong,c.c_int,c.c_int,c.c_uint,c.c_uint,c.c_ulong,c.c_int];x.XGetImage.restype=c.POINTER(XImage)
x.XDestroyImage.argtypes=[c.POINTER(XImage)];x.XCloseDisplay.argtypes=[c.c_void_p]
display=x.XOpenDisplay(None)
if not display:raise SystemExit('No virtual display')
w,h=1280,900;image=x.XGetImage(display,x.XDefaultRootWindow(display),0,0,w,h,0xffffffff,2);im=image.contents
assert im.bits_per_pixel==32 and im.red_mask==0xff0000
raw=c.string_at(im.data,im.bytes_per_line*h);rows=[]
for y in range(h):
    row=raw[y*im.bytes_per_line:y*im.bytes_per_line+w*4];rgb=bytearray(w*3)
    rgb[0::3]=row[2::4];rgb[1::3]=row[1::4];rgb[2::3]=row[0::4];rows.append(b'\0'+rgb)
def chunk(kind,data):return struct.pack('>I',len(data))+kind+data+struct.pack('>I',zlib.crc32(kind+data)&0xffffffff)
Path(sys.argv[1]).write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(rows)))+chunk(b'IEND',b''))
x.XDestroyImage(image);x.XCloseDisplay(display)
