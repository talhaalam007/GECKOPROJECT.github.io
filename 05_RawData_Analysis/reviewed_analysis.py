"""Reproduce the report's calculated predictions and recorded bench summaries.
No ramp trials are synthesized. Run: python reviewed_analysis.py
Dependencies: numpy, matplotlib. Inputs and exclusions are saved in reviewed_results.json.
"""
from pathlib import Path
import re,json,math,csv
from collections import Counter
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,FancyArrowPatch,FancyBboxPatch
HERE=Path(__file__).resolve().parent
OUT=HERE.parent/'assets/fig';OUT.mkdir(parents=True,exist_ok=True)
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.titleweight':'bold','savefig.facecolor':'white'})
C='#176b60';O='#bd6740';B='#243c55'
def save(fig,n):
    fig.savefig(OUT/(n+'.png'),dpi=180,bbox_inches='tight');fig.savefig(OUT/(n+'.svg'),bbox_inches='tight');plt.close(fig)
def main():
    m=.712;g=9.81;W=m*g
    result={'mass_kg_estimated':m,'weight_N_calculated':W,'ramp':[]}
    for th in [0,15,20,30]:
        result['ramp'].append({'angle_deg':th,'normal_N':W*math.cos(math.radians(th)),'downslope_N':W*math.sin(math.radians(th)),'mu_min':math.tan(math.radians(th)),'mu_with_30pct_allowance':1.3*math.tan(math.radians(th))})
    R=58+34*math.sin(math.radians(8))
    shoulder=((W*math.sin(math.radians(15))+.15*W)/2)*R/1000
    elbow=(W/4)*.034*math.sin(math.radians(60))
    result['torque']={'r_mm':R,'shoulder_15_Nm':shoulder,'shoulder_15_kgfcm':shoulder/.0980665,'elbow_sit_Nm':elbow,'elbow_sit_kgfcm':elbow/.0980665,'foot_lift_mm':34*(math.cos(math.radians(8))-math.cos(math.radians(48)))}
    rows=[]
    for line in (HERE/'raw/bench_log_2026-11-30.txt').read_text(errors='replace').splitlines():
        q=re.match(r'(\w[\w-]*) pitch (\S+) roll (\S+) dist (\S+) slip (\S+) V (\S+) I (\S+) climb (\d)',line)
        if q: rows.append((q[1],)+tuple(map(float,q.groups()[1:])))
    a=np.array([r[1:] for r in rows]);vol=a[:,4];cur=a[:,5];modes=np.array([r[0] for r in rows])
    valid=np.isfinite(vol)&np.isfinite(cur)&(vol>5)
    rest=valid&(cur<.01)&(vol>7)
    sw=valid&np.isin(modes,['STAND','WALK'])
    fit=np.polyfit(cur[valid],vol[valid],1)
    result['bench']={'records':len(rows),'mode_counts':dict(Counter(modes)), 'rest_n':int(rest.sum()),'rest_voltage_mean_V':float(vol[rest].mean()),'stand_walk_n':int(sw.sum()),'stand_walk_current_mean_A':float(cur[sw].mean()),'stand_walk_voltage_mean_V':float(vol[sw].mean()),'stand_walk_mean_VI_W':float((vol[sw]*cur[sw]).mean()),'maximum_logged_current_A':float(cur.max()),'minimum_voltage_above_5V_V':float(vol[valid].min()),'fit_intercept_V':float(fit[1]),'fit_slope_V_per_A':float(fit[0]),'notes':'Printed serial samples, not independent trials. No reliable elapsed-time column; no time integration or ramp statistics.'}
    with open(HERE/'reviewed_results.json','w') as f:json.dump(result,f,indent=2)
    # Free-body diagram: only actual external forces, not duplicate resolved weight arrows.
    fig,ax=plt.subplots(figsize=(7,3.4));th=math.radians(15);u=np.array([math.cos(th),math.sin(th)]);n=np.array([-u[1],u[0]])
    ax.plot([0,7*u[0]],[0,7*u[1]],color=B,lw=3);p=3.2*u
    ax.add_patch(Polygon([p-u,p+u,p+u+.55*n,p-u+.55*n],fc='#dbece8',ec=C))
    G=p+.28*n
    for st,en,col,txt,off in [(G,G+np.array([0,-1.7]),O,'W = mg',(.12,-.1)),(p+.5*u,p+.5*u+1.4*n,B,'N',(.1,.05)),(p-.9*u,p+.65*u,C,'F traction',(.1,-.4))]:
        ax.add_patch(FancyArrowPatch(st,en,arrowstyle='-|>',mutation_scale=17,lw=2,color=col));ax.text(*(en+off),txt,color=col)
    ax.text(0,-1.05,'Along ramp: F traction = W sin θ     |     Normal: N = W cos θ',fontsize=10)
    ax.text(0,-1.45,'No-slip condition: μs N ≥ W sin θ  →  μs ≥ tan θ',fontsize=10)
    ax.text(5.9,.35,'θ = 15°');ax.set(xlim=(-.2,7.8),ylim=(-1.7,3.2));ax.set_aspect('equal');ax.axis('off');save(fig,'fbd')
    fig,ax=plt.subplots(figsize=(6.9,3));x=np.linspace(0,35,150)
    ax.plot(x,np.tan(np.radians(x)),color=C,lw=2,label='Quasi-static requirement')
    ax.plot(x,1.3*np.tan(np.radians(x)),color=O,ls='--',label='Chosen 30% design allowance')
    ax.scatter([15],[math.tan(th)],color=C);ax.annotate('15°: μ ≥ 0.268',(15,math.tan(th)),xytext=(17,.18));ax.set(xlabel='Ramp angle (degrees)',ylabel='Required friction coefficient');ax.legend(frameon=False,fontsize=9);save(fig,'friction')
    fig,ax=plt.subplots(figsize=(6.8,3.2));ax.scatter(cur[valid],vol[valid],s=9,alpha=.3,color=C);x=np.linspace(0,cur[valid].max(),80);ax.plot(x,np.polyval(fit,x),color=O,lw=1.8,label='Descriptive linear fit')
    ax.set(xlabel='Logged current (A)',ylabel='Logged bus voltage (V)',title='Recorded bench supply behaviour');ax.legend(frameon=False);save(fig,'bench_sag')
    fig,axs=plt.subplots(2,1,figsize=(6.9,3.7),sharex=True)
    for ax,off,duty,title in [(axs[0],[0,.5,.5,0],.55,'Trot · duty factor 0.55'),(axs[1],[.5,0,.75,.25],.75,'Crawl · duty factor 0.75')]:
        for i,o in enumerate(off):
            x=np.linspace(0,1,800,endpoint=False);mask=(x+o)%1<duty
            ax.fill_between(x,i-.27,i+.27,where=mask,color=C,step='post')
        ax.set(yticks=range(4),yticklabels=['FL','FR','RL','RR'],ylim=(3.5,-.5),xlim=(0,1),title=title)
    axs[-1].set_xlabel('Cycle fraction · filled = scheduled stance, not measured contact');fig.tight_layout();save(fig,'gaits')
    fig,ax=plt.subplots(figsize=(6.9,3));p=np.linspace(-5,30,250);t=np.clip((p-5)/20,0,1)
    ax.plot(p,64-28*t,color=C,label='Stride excursion (mm)');ax.plot(p,(.8-.35*t)*100,color=O,label='Frequency × 100 (Hz)');ax.axvline(8,color=B,ls=':',lw=1);ax.axvline(5,color=B,ls=':',lw=1)
    ax.set(xlabel='Filtered nose-up pitch (degrees)',ylabel='Scheduled value');ax.legend(frameon=False,fontsize=9);save(fig,'schedule')
    # Architecture keeps direct feedback routes and separates commanded angle from measured state.
    fig,ax=plt.subplots(figsize=(8,3.5));ax.set(xlim=(0,100),ylim=(0,45));ax.axis('off')
    def box(x,y,w,h,t,col='#edf4f2'):
        ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.4',fc=col,ec=C));ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=9)
    def ar(x,y,xx,yy):ax.add_patch(FancyArrowPatch((x,y),(xx,yy),arrowstyle='-|>',mutation_scale=13,color=B))
    box(1,30,20,10,'Phone commands');box(30,30,30,10,'Gait + IK + joint limits');box(70,30,28,10,'PWM → servos → feet')
    box(1,3,23,12,'MPU6050\nfiltered pitch');box(36,3,25,12,'HC-SR04\nprogress proxy');box(73,3,25,12,'INA219\nV / I monitoring')
    ar(21,35,30,35);ar(60,35,70,35);ar(12,15,35,30);ar(48,15,45,30);ar(85,15,58,30)
    ax.text(50,22,'Feedback adjusts gait and stop decisions',ha='center',fontsize=9,color=B);save(fig,'architecture')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
