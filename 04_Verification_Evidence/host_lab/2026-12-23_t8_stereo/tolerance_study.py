# OUTSIDE WPMS. Can a recording chain hold |rho_rec - rho_replay| <= 0.15 (LAB_B2_ADDENDUM_T8_STEREO §3.5)?
# 32 random moments of step 5, 3 ... 12 s after step 4; host renders only. License: MIT.
#   python3 tolerance_study.py synthetic_t1_t8.json
# lpNN: largest rho difference through a chain cut at NN kHz (-0.7 dB from 3 kHz); E3: largest |rho| in 2 s windows;
# mut18, mut_delay400: the same difference for two mutants; envLvsR: correlation of the L and R envelopes after step 5
# (what an exchange of the channels would show); env_lpNN, envR_lpNN: the left, right envelope through the cut
# chain against the replay's; envR_mut18: the right envelope of the +18 LSB mutant against the replay's.
import os, sys; sys.dont_write_bytecode=True
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../03_Sample_Implementations/hw/tools/host/lab'))
import numpy as np, lab_render as R, json, copy
from multiprocessing import Pool
FS=48000
tl=R.Timeline.from_log(json.load(open(sys.argv[1])))
n4=[L.n for L in tl.landings if L.sweep is not None and R.sweep_list(L.sweep)==[0,1]][0]
n5=[L.n for L in tl.landings if 1 in L.blocks and L.n>n4][0]
def mk(off,lsb=9):
    out=[]
    for L in tl.landings:
        if L.n>n5: break
        L=copy.copy(L)
        if L.n==n5:
            L.n=n4+off; m,v,r=L.blocks[1]; v=list(v); v[12]=R.s32(0x0AAAAAAB+lsb); L.blocks={1:(m,v,r)}
        out.append(L)
    return R.Timeline(out,tl.masters,g_dip=tl.g_dip,mg0=tl.mg0,mg_target0=tl.mg_target0,mg_rate0=tl.mg_rate0,g_ctrl0=tl.g_ctrl0)
def curve(l,r): 
    s=lambda x:np.lib.stride_tricks.sliding_window_view(x,9600)[::4800]
    a,b=s(l),s(r); return (a*b).sum(1)/np.sqrt((a*a).sum(1)*(b*b).sum(1))
def lp(x,fc,tilt=True):
    X=np.fft.rfft(x); f=np.fft.rfftfreq(len(x),1/FS); X[f>fc]=0
    if tilt: X*=10**(-0.7/20*np.clip((f-1000)/2000,0,1))
    return np.fft.irfft(X,len(x))
def one(off):
    n=off+20*FS; l,r=R.render_float(mk(off),n4,1.0,n); c=curve(l,r)
    _,r2=R.render_float(mk(off,18),n4,1.0,n)
    e3=max(abs(np.sum(l[k:k+2*FS]*r[k:k+2*FS])/np.sqrt(np.sum(l[k:k+2*FS]**2)*np.sum(r[k:k+2*FS]**2))) for k in range(off+2*FS,n-2*FS,FS//2))
    f=lambda x:np.sqrt(np.mean(x[off:][:20*FS].reshape(-1,480)**2,1))
    l22,r22=lp(l,22000),lp(r,22000)
    d=np.r_[np.zeros(400),r[:-400]]
    return [np.abs(curve(l22,r22)-c).max(),np.abs(curve(lp(l,20000),lp(r,20000))-c).max(),np.abs(curve(lp(l,16000),lp(r,16000))-c).max(),e3,
      np.abs(curve(l,r2)-c).max(),np.abs(curve(l,d)-c).max(),np.corrcoef(f(l),f(r))[0,1],np.corrcoef(f(l22),f(l))[0,1], np.corrcoef(f(lp(l,20000)),f(l))[0,1],
      np.corrcoef(f(r22),f(r))[0,1],np.corrcoef(f(lp(r,20000)),f(r))[0,1],np.corrcoef(f(lp(r,16000)),f(r))[0,1],np.corrcoef(f(r2),f(r))[0,1]]
if __name__=='__main__':
    rng=np.random.default_rng(3); offs=[int(x) for x in rng.uniform(3*FS,12*FS,32)]
    with Pool(4) as p: A=np.array(p.map(one,offs))
    for nme,c in zip("lp22 lp20 lp16 E3 mut18 mut_delay400 envLvsR env_lp22 env_lp20 envR_lp22 envR_lp20 envR_lp16 envR_mut18".split(),A.T): print(f"{nme:13s} min {c.min():.4f} med {np.median(c):.4f} max {c.max():.4f}")
