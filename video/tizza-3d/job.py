import json,math
c=lambda v:max(0,min(1,v));sm=lambda v:c(v)**2*(3-2*c(v))
def A(t): return 20+19*(1-math.exp(-(t-3.2)/4.5))*(1) +13*sm((t-12.3)/8.7)-9*sm((t-21.3)/6.3)-1.0*max(0,t-27.6)
def EGP(t): return sm((t-12.8)/6),sm((t-21.2)/2.2),sm((t-23)/2.6)
if __name__=='__main__':
    T=[3.2+i/15 for i in range(45)]+[6.2+i/10 for i in range(259)]
    J=[[f'{round(t*1000):05d}',round(A(t),3),*[round(x,4) for x in EGP(t)]] for t in T]
    json.dump(J,open('job.json','w'));print(len(J),J[0],J[100],J[-1],max(j[1] for j in J))
    an=json.load(open('angs.json'));print([round(an[k],1) for k in range(236,270,3)],[round(an[k],1) for k in range(0,60,6)])
