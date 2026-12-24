import sys; sys.path.insert(0,'.')
from core import *
from math import comb
b=lambda k,n:min(1,2*sum(comb(n,i) for i in range(max(k,n-k),n+1))/2**n)
print('30 v 12 p %.4f; 13 v 6 p %.3f; 17 v 6 p %.3f; 39 v 20 p %.3f'%(b(30,42),b(13,19),b(17,23),b(39,59)))
from math import exp
def pois(k,m):
    t=0;p=exp(-m)
    for i in range(k): t+=p; p*=m/(i+1)
    return 1-t
print('13 starts in one slot of 288 when 267/288 expected: %.1e; 6 ends %.1e'%(pois(13,267/288),pois(6,267/288)))
# is the shortfall of UTC-day mixing in every deployment? change rate at midnight, pooled deployments with zero
