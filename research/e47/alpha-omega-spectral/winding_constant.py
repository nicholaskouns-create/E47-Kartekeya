from fractions import Fraction as F
import mpmath as m
m.mp.dps=40
for n in range(1,7):
    a=n*n*sum((F(1,j) for j in range(n+1,2*n+1)),F(0))+F(n,8)
    v=m.quad(lambda x:(n*x-m.sin(4*n*x)/4)**2/m.sin(x)**2,[0,m.pi/2])/m.pi
    err=abs(v-m.mpf(a.numerator)/a.denominator)
    assert err < m.mpf('1e-38')
    print(n,a,F(78,125)*a,m.nstr(err,8))
