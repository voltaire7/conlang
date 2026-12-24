from worked import *
names=list(G); w=110; out=[]
for i,n in enumerate(names):
    ox,oy=(i%7)*w+25,(i//7)*w+15
    for y in range(3):
        for x in range(3): out.append(f'<circle cx="{ox+30*x}" cy="{oy+30*y}" r="1.5" fill="#666"/>')
    for a,b in G[n]: out.append(f'<line x1="{ox+30*a[0]}" y1="{oy+30*a[1]}" x2="{ox+30*b[0]}" y2="{oy+30*b[1]}" stroke="black" stroke-width="5" stroke-linecap="round"/>')
    out.append(f'<text x="{ox+30}" y="{oy+82}" font-size="12" text-anchor="middle" font-family="sans-serif">{n}</text>')
open("worked.svg","w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{7*w}" height="{3*w}"><rect width="100%" height="100%" fill="white"/>{"".join(out)}</svg>')
