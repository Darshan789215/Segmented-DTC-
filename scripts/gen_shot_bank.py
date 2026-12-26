# gen_shot_bank.py -- writes the OCEAN script that makes the bank plots (waveform families, delay, DNL, INL)
import sys
d=sys.argv[1]; out=sys.argv[2]
c={};f={}
for l in open(d+'/simulated_delays.txt'):
    p=l.split()
    if p[0]=='COARSE': c[int(p[1])]=float(p[2])
    elif p[0]=='FINE': f[int(p[1])]=float(p[2])
T=[c[k>>6]+f[k&63]-f[0] for k in range(1024)]
lsb=(T[1023]-T[0])/1023
dnl=[(T[i+1]-T[i])/lsb-1 for i in range(1023)]+[0]
inl=[(T[i]-T[0])/lsb-i for i in range(1024)]
R='/home/buet/cds_work/claude/results/bank'
s='load("/home/buet/cds_work/claude/sim_bank_lib.ocn")\n'
s+='for( i 0 15  meas(i 0)  putprop(quote(wv) v("/out") + 0.0  concat("c" i)))\n'
s+='win = v("/in") + 0.0\n'
s+='foreach( j list(0 9 18 27 36 45 54 63)  meas(0 j)  putprop(quote(wv) v("/out") + 0.0  concat("f" j)))\n'
s+='foreach( p list(list(0 0) list(15 63))\n  meas(car(p) cadr(p))\n  printf("FALL %d %d %.3f\n" car(p) cadr(p) (cross(v("/out") 0.5 1 "falling") - cross(v("/in") 0.5 1 "falling")) * 1e12))\n'
def shot(name,plotcmd,extra=''):
    return '''w = newWindow()
%s
%s
hiResizeWindow(w list(0:0 1400:800))
hiFlush()
printf("SAVE %s %%L\n" errset(awvSaveWindowImage(w "%s" "%s" nil) t))
'''%(plotcmd,extra,name,R,name)
s+=shot('coarse_waveforms','plot(win '+' '.join('get(quote(wv) concat("c" %d))'%i for i in range(16))+' ?expr list("in" '+' '.join('"out, %d coarse cells"'%i for i in range(16))+'))')
fl=(0,9,18,27,36,45,54,63)
lo=(1.0+f[0]/1000-0.3); hi=(1.0+f[63]/1000+0.3)
s+=shot('fine_waveforms','plot('+' '.join('get(quote(wv) concat("f" %d))'%i for i in fl)+' ?expr list('+' '.join('"out, fine code %d"'%i for i in fl)+'))','xLimit(list(%.2fn %.2fn))'%(lo,hi))
def vec(name,vals,fmt):
    o='%s = nil\n'%name
    for k in range(0,len(vals),128):
        o+='%s = append(%s list(%s))\n'%(name,name,' '.join(fmt%x for x in vals[k:k+128]))
    return o
s+=vec('xl',list(range(1024)),'%d.0')+'xc = drCreateVec(quote(double) xl)\n'
for nm,label,vals,fmt in (('delay_vs_code','Delay (ps) vs code',T,'%.2f'),('dnl','DNL (LSB) vs code',dnl,'%.4f'),('inl','INL (LSB) vs code',inl,'%.4f')):
    s+=vec('yl',vals,fmt)
    s+=shot(nm,'plot(drCreateWaveform(xc drCreateVec(quote(double) yl)) ?expr list("%s"))'%label)
s+='exit()\n'
open(out,'w',newline='\n').write(s)
