"""Original 16 px sprites. Indices 1 to 6 run from outline to highlight."""
import struct
import zlib

palettes = {
    'tin': '243843 48606a 7397a0 a6cad0 d8f1ed f6fffb',
    'bronze': '41212c 783c2a b6602f db8646 f7ba66 ffe7a0',
    'mithril': '1c254c 2a527b 358fab 4bcac6 96f6e9 f0ffff',
    'lapis': '191949 2e3778 4653bb 607ee0 86b6ff d2efff',
    'ruby': '421939 84244d c5385a f96578 ff9da1 fff4d7',
    'rock': '4a4848 5f5b59 747170 878583 999794 a8a5a0',
    'deep': '202029 303038 393a40 494a4c 56565a 69686e',
    'gold': '4c3024 91562d c4872d eeb746 ffdc68 fff3ae',
}
def png(pixels):
    """Encode 16x16 pixel indices as an RGBA PNG with stored (level-0) deflate data."""
    def u(n):
        """Pack a 32-bit big-endian unsigned integer."""
        return struct.pack('>I',n)
    def chunk(header,body):
        """Wrap PNG chunk body with length and CRC32 checksum."""
        return u(len(body))+header+body+u(zlib.crc32(header+body))
    # Each non-empty palette code becomes an opaque RGB color; empty codes are transparent.
    content=b''.join(b'\0'+b''.join(bytes.fromhex(c+'ff') if c else bytes(4) for c in row) for row in pixels)
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',u(16)+u(16)+bytes([8,6,0,0,0]))+
            chunk(b'IDAT',zlib.compress(content,0))+chunk(b'IEND',b''))

def draw(k):
    """Draw a named 16x16 item/block sprite and return its PNG bytes."""
    p=[['']*16 for _ in range(16)]
    def dot(x,y,shade,metal):
        """Set one pixel to the given palette shade, or clear it when shade is 0."""
        p[y][x]=palettes[metal].split()[shade-1] if shade else ''
    def tile(x,y,shape,metal):
        """Stamp a multi-row ASCII art shape whose digits select palette shades."""
        for b,row in enumerate(shape.split()):
            for a,ch in enumerate(row):
                if ch!='.':dot(x+a,y+b,int(ch),metal)
    # The item prefix selects the default metal palette for ingots and sheets.
    m=k.split('_')[0]
    if k.endswith('_ingot'):
        tile(1,3,'........11111. ......11565431 ....1156654431 ..115666544321 .1555544443221 1565433332211. 15443122211... 143321211..... .111111.......',m)
    elif k.endswith('_sheet'):
        tile(1,2,'......11...... .....15611.... ...115665411.. .115654544441. 15655443555441 15544435554431 11344454544321 .112344444321. ...11234421... .....11221.... .......11.....',m)
    elif k=='raw_tin':
        tile(1,2,'....1111...... ...165541.11.. ..15544311541. ..154231164431 .1143221453321 1551211322211. 1543215411331. 14321554315541 .1121443214321 ..11132212111. .....1111.....','tin')
    elif k=='tin_nugget':
        tile(4,4,'..1111.. .155541. 15654431 15543321 14433221 .132221. ..1111..','tin')
    elif k=='lapis_alloy':
        tile(2,2,'....1111.... ..11556511.. .1556455441. 155544344431 154443443321 144333433221 .1433323221. ..11223211.. ....1111....','lapis')
        tile(4,7,'..54..54 .43..53. 32..43.. ...32...','tin')
    elif k=='spectral_ruby':
        tile(2,1,'.....11..... ....1651.... ...165541... ..1554341... ..15434331.. .154434331.. .1543243321. 15432144321. 14432133221. 13321222211. .12222211... ..11111.....','ruby')
    elif k=='polished_spectral_ruby':
        tile(2,1,'....1111.... ...155451... ..16543451.. .1654333451. 154433344431 145555555431 125443334321 .1244334321. ..12433221.. ...123321... ....1221.... .....11.....','ruby')
    elif k=='chromatic_compound':
        for x,y,a in [(5,1,'ruby'),(1,5,'lapis'),(8,6,'mithril'),(4,9,'gold')]:
            tile(x,y,'..111.. .16541. 1544331 1433221 .12221. ..111..',a)
    elif 'circuit' in k or 'mechanism' in k:
        incomplete=k.startswith('incomplete')
        circuit='circuit' in k
        m='lapis' if circuit else 'bronze' if 'inductive' in k else 'gold'
        tile(1,1,'...11....11... ..1541111541.. .155544444431. 11543333333311 15432222222341 .1432111112321 .1432111112321 .1432111112321 .1432111112321 15432222222341 11433333333311 .143222222221. ..1321111321.. ...11....11...',m)
        tile(4,4,'...55... .553344. .513313. 53111133 43111132 .413312. .333322. ...22...','tin' if not circuit else 'gold')
        if circuit:tile(6,6,'6554 5334 4333 4322','ruby')
        elif m=='bronze':tile(6,6,'1551 5443 4332 1221','mithril')
        else:tile(6,6,'1551 5443 4332 1221','lapis')
        if incomplete:tile(8,1,'0000000 0000000 0000000 .000000 ..00000 ...0000 ....000','tin')
    elif k.endswith('ore'):
        # Deterministic noise picks rock/deepslate shades, then tin flecks are stamped on top.
        for y in range(16):
            for x in range(16):
                n=(x//3*79+y//2*211+x*y//8+7*y)%11
                dot(x,y,2+(n%4),'deep' if k.startswith('deep') else 'rock')
        for x,y in [(1,2),(9,0),(6,6),(12,9),(2,11)]:
            tile(x,y,'.54. 5653 4432 .22.','tin')
    elif k.endswith('casing') or k.endswith('motor'):
        # Casings/motors use a shaded metal border and a subtle two-tone checker interior.
        m={'kinetic':'tin','accelerator':'gold'}.get(m,m)
        for y in range(16):
            for x in range(16):
                d=min(x,y,15-x,15-y)
                dot(x,y,1 if d==0 else 5 if d==1 and (x==1 or y==1) else 2 if d==1 else 3 if d==2 else 2+(x//4+y//4)%2,'rock' if d>=3 else m)
        for x in [2,12]:
            for y in [2,12]:tile(x,y,'53 31',m)
        if k.endswith('motor'):
            tile(4,4,'..1..1.. .151.51. ..15151. ...15151 ...14141 ..14141. .141.41. ..1..1..' if m=='gold' else '..1111.. .155431. 15411341 151..131 141..131 14311321 .143321. ..1111..',m)
        else:
            tile(4,4,'...15... ..1541.. .154431. 15411431 14311421 .143421. ..1421.. ...11...',m)
    else:raise ValueError(k)
    return png(p)
