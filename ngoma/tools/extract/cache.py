import pymupdf as fitz,pickle,sys
from multiprocessing import Pool
from music import load
def f(r):
    d=fitz.open('h.pdf');return [(i,load(d[i])) for i in r]
if __name__=='__main__':
    with Pool(4) as p: R=p.map(f,[range(k,min(k+20,414)) for k in range(14,414,20)])
    def conv(P):
        P['slurs']=[[tuple((q.x,q.y) for q in i[1:]) for i in s] for s in P['slurs']];return P
    pickle.dump({i:P for r in R for i,P in r},open('pages.pkl','wb'))
