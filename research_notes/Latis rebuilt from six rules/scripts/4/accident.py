"""Marks tell words apart AND claim something. How often do two unrelated glyphs then contradict each other?"""
from math import comb
def clash(K,m,pin=1.0,modes=1):
    # each mark is pinned to one of the modes with chance pin, else it's open between them; only two pinned marks in the same mode can clash
    c=.5*pin*pin/modes
    return sum(comb(m,j)*comb(K-m,m-j)/comb(K,m)*(1-(1-c)**j) for j in range(m+1) if m-j<=K-m)
print('K opposites, m marks: different glyphs, chance that two unrelated ones exclude each other')
for K in (4,8,9,12,20):
    print(' | '.join(f'K={K} m={m}: {comb(K,m)*2**m} {clash(K,m):.0%}' for m in (1,2,3,4,6,8) if m<=K))
print('the same, if a mark is open between 4 modes and only a quarter of the glyphs says which')
for K in (4,8,9): print(' | '.join(f'K={K} m={m}: {clash(K,m,.25,4):.1%}' for m in (1,2,3,4,6,8) if m<=K))
print('pinned always, 4 modes'); 
for K in (4,8,9): print(' | '.join(f'K={K} m={m}: {clash(K,m,1,4):.0%}' for m in (1,2,3,4,6,8) if m<=K))
