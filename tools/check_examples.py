"""离线抽检若干跨册结论与边界条件，仅读取标准库。"""
from fractions import Fraction as F
from math import sqrt, log, atan, ceil
from itertools import combinations
from statistics import mean, pvariance
# X.01 残差与两个基向量正交
x=[0,1,2]
y=[0,1,4]
e=[b-(2*a-F(1,3)) for a,b in zip(x,y)]
assert sum(e)==sum(a*b for a,b in zip(e,x))==0
assert sum(v*v for v in e)==F(2,3)
assert sum(v*v/5 for v in e)==F(2,15)
# X.02 平均值与二阶矩一致
assert F(1,12)/F(1,2)==2*(F(1,3)-F(1,4))
# X.03 在整数网格校验旋转系数
for a in range(-5,6):
    for b in range(-5,6):
        assert 2*(2*a*a+2*a*b+2*b*b)==3*(a+b)**2+(a-b)**2
# 统计 04.03 穷举超几何分布
vals=[sum(v%2==0 for v in sample) for sample in combinations(range(1,11),3)]
assert mean(vals)==1.5 and abs(pvariance(vals)-7/12)<1e-12
assert ceil((2*(1.645+1.282))**2)==35
# 高数 04B.04 检验原函数的数值导数
def primitive(t):
    a=sqrt(2)
    return log((t*t+a*t+1)/(t*t-a*t+1))/(4*a)+(atan(a*t+1)+atan(a*t-1))/(2*a)
for i in range(-80,81):
    t=i/10
    h=1e-5
    assert abs((primitive(t+h)-primitive(t-h))/(2*h)-1/(1+t**4))<1e-8
print('Cross-volume, probability, and antiderivative checks passed.')
