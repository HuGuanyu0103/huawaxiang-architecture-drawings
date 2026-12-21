from pathlib import Path
import base64,re
root=Path(__file__).parent
def embed(m):
 f=root/m[0].decode()
 mime={'.svg':'svg+xml','.jpg':'jpeg','.png':'png'}[f.suffix]
 return b'data:image/'+mime.encode()+b';base64,'+base64.b64encode(f.read_bytes())
data=re.sub('图件/[^"<>]+[.](?:svg|jpg|png)'.encode(),embed,(root/'index.html').read_bytes())
(root/'层坊叠巷-01至04-A1图板.html').write_bytes(data)
