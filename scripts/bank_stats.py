# bank_stats.py -- builds the 1024-code table, DNL/INL and measurements.txt from simulated_delays.txt
import sys
d=sys.argv[1]
c={};f={};x=[];fall=[]
for l in open(d+'/simulated_delays.txt'):
    p=l.split()
    if p[0]=='COARSE': c[int(p[1])]=float(p[2])
    elif p[0]=='FINE': f[int(p[1])]=float(p[2])
    elif p[0]=='CROSS': x.append((int(p[1]),int(p[2]),float(p[3])))
    elif p[0]=='FALL': fall.append((int(p[1]),int(p[2]),float(p[3])))
T=[c[k>>6]+f[k&63]-f[0] for k in range(1024)]
lsb=(T[1023]-T[0])/1023
dnl=[(T[i+1]-T[i])/lsb-1 for i in range(1023)]
inl=[(T[i]-T[0])/lsb-i for i in range(1024)]
cs=[c[i+1]-c[i] for i in range(15)]; fs=[f[i+1]-f[i] for i in range(63)]
xe=max(abs(v-(c[n]+f[k]-f[0])) for n,k,v in x)
with open(d+'/dnl_inl_table.txt','w') as o:
    o.write('code  delay_ps  DNL_lsb  INL_lsb   (delay = coarse(D[9:6]) + fine(D[5:0]) from simulated_delays.txt)\n')
    for i in range(1024):
        o.write('%4d  %10.3f  %7.3f  %7.3f\n'%(i,T[i],dnl[i] if i<1023 else 0,inl[i]))
m='''Delay banks DTC_CORE (tb_CORE) -- gpdk090 NN, VDD 1.0 V, 27 C, 5 fF load, nominal devices (no mismatch)
Sizes: coarse load capacitor width WCC = 336.7 nm, fine unit varactor width WF = 164.5 nm
Simulated: all 16 coarse settings (fine = 0) and all 64 fine codes (coarse = 0), plus 5 mixed codes.

Delay at code 0 (offset)        : %.1f ps
Delay at code 1023              : %.1f ps
Average step (LSB)              : %.4f ps
Coarse unit cell, cells 1..14   : %.2f to %.2f ps
Coarse unit cell, cell 0        : %.2f ps
Fine step                       : %.2f to %.2f ps, average %.4f ps
DNL (endpoint)                  : %+.3f / %+.3f LSB
INL (endpoint)                  : %+.3f / %+.3f LSB
Non-monotonic steps             : %d
Mixed-code check (5 codes)      : simulated delay within %.2f ps of coarse + fine sum
Falling-edge delay (reset)      : %s
'''%(T[0],T[1023],lsb,min(cs[1:]),max(cs[1:]),cs[0],min(fs),max(fs),(f[63]-f[0])/63,min(dnl),max(dnl),min(inl),max(inl),sum(1 for v in dnl if v<=-1),xe,
     ', '.join('%.1f ps at code %d'%(v,n*64+k if n<15 else 1023) for n,k,v in fall))
open(d+'/measurements.txt','w').write(m); print(m)
