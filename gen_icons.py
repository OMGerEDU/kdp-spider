import struct, zlib

def create_png(size, path):
    pixels = []
    for y in range(size):
        row = []
        for x in range(size):
            r, g, b, a = 15, 23, 42, 255
            cx, cy = size//2, size//2
            radius = size * 0.4
            dist = ((x - cx)**2 + (y - cy)**2) ** 0.5
            if dist < radius:
                r, g, b = 245, 158, 11
                bx1, by1 = int(size*0.35), int(size*0.28)
                bx2, by2 = int(size*0.65), int(size*0.72)
                if bx1 <= x <= bx2 and by1 <= y <= by2:
                    r, g, b = 15, 23, 42
            row.extend([r, g, b, a])
        pixels.append(bytes([0] + row))
    
    raw = b''.join(pixels)
    
    def chunk(ctype, data):
        c = ctype + data
        return struct.pack('>I', len(data)) + c + struct.pack('>I', zlib.crc32(c) & 0xffffffff)
    
    sig = b'\x89PNG\r\n\x1a\n'
    ihdr = struct.pack('>IIBBBBB', size, size, 8, 6, 0, 0, 0)
    idat = zlib.compress(raw)
    
    with open(path, 'wb') as f:
        f.write(sig)
        f.write(chunk(b'IHDR', ihdr))
        f.write(chunk(b'IDAT', idat))
        f.write(chunk(b'IEND', b''))
    print(f'Created {path}')

for s in [16, 48, 128]:
    create_png(s, f'd:/KDP/kdp-extension/icons/icon{s}.png')
print('All icons done!')
