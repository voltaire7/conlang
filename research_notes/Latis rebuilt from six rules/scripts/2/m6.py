import re
src=open("m2.py").read().replace("rng.choice(N,600","rng.choice(N,800").replace("(600,","(800,").replace("zeros((600","zeros((800")
src=src.replace("out[k]=round(float(np.mean(M.argmax(1)==c[idx])),2)","t=M[np.arange(800),c[idx]]; out[k]=(round(H(v),2), round(H(v)+float(np.mean(np.log2(np.maximum(t,1e-12)))),2))")
src=re.sub(r"for sig,noise in .*:","for sig,noise in ((0,2.0),(2,.8),(4,.25),(4,.4)):",src)
src=src.replace('    print(f"blur {sig}','    w=p.argmax(1)!=idx; same=[ch["points"][a]==ch["points"][b] for a,b in zip(p.argmax(1)[w],idx[w])]; print("wrong readings that keep the points",round(float(np.mean(same)),2),"share wrong",round(float(w.mean()),2))\n    print(f"blur {sig}')
exec(src)
