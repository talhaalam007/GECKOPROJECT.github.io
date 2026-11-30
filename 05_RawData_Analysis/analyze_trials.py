"""Analyse actual exported trial summaries; never fill empty planned runs.
Usage: python analyze_trials.py path/to/trials_summary.csv
Requires scipy. Outputs JSON beside the input file. Summary metrics remain
uncalibrated unless sensor calibration and a valid slip reference accompany them.
"""
import csv,json,math,sys,statistics
from pathlib import Path
from collections import defaultdict
from scipy.stats import t
METRICS=['speed_mm_s','mean_slip','energy_per_m_J','mean_pitch_deg']
KEYS=['pad','peel','auto_traction','tail','gait_manual']
def summary(values):
    vals=[x for x in values if x is not None and math.isfinite(x)]
    n=len(vals)
    if not n:return {'n':0,'mean':None,'sd':None,'ci95_halfwidth':None}
    sd=statistics.stdev(vals) if n>1 else None
    return {'n':n,'mean':statistics.mean(vals),'sd':sd,'ci95_halfwidth':float(t.ppf(.975,n-1)*sd/math.sqrt(n)) if n>1 else None}
def analyse(path):
    groups=defaultdict(list);skipped=0
    with open(path,newline='',encoding='utf-8-sig') as f:
        reader=csv.DictReader(f)
        required=KEYS+METRICS+['trial','reached_0p5m','distance_mm','time_s']
        if not reader.fieldnames or not set(required)<=set(reader.fieldnames):
            raise ValueError('Expected an actual firmware trials-summary CSV, not a run-order plan.')
        for r in reader:
            # A planned row with no elapsed time or distance is not an observation.
            if not r.get('time_s') or not r.get('distance_mm'):skipped+=1;continue
            try:
                rec={k:float(r[k]) if r.get(k) not in ('',None) else None for k in METRICS}
                rec.update(distance_mm=float(r['distance_mm']),time_s=float(r['time_s']))
                if not math.isfinite(rec['time_s']) or rec['time_s']<=0:raise ValueError('non-positive time')
                if not math.isfinite(rec['distance_mm']):raise ValueError('invalid distance')
                if r['reached_0p5m'].lower() not in ('0','1','true','false'):raise ValueError('success flag')
            except (ValueError,TypeError) as e:raise ValueError(f"Invalid completed trial {r.get('trial')}: {e}") from e
            rec['success']=r['reached_0p5m'].lower() in ('1','true')
            # Firmware encodes undefined J/m as zero; do not treat it as a valid value.
            if rec['distance_mm']<=10:rec['energy_per_m_J']=None
            groups[' | '.join(f'{k}={r[k]}' for k in KEYS)].append(rec)
    return {'input':str(path),'skipped_empty_rows':skipped,'groups':{label:{'attempts':len(rs),'successes':sum(r['success'] for r in rs),'success_fraction':sum(r['success'] for r in rs)/len(rs),'metrics':{k:summary([r[k] for r in rs]) for k in METRICS}} for label,rs in groups.items()},'note':'Rows are independent only if runs were independently restarted. Invalid/uncalibrated sensor values require review before inference.'}
if __name__=='__main__':
    if len(sys.argv)!=2:raise SystemExit(__doc__)
    src=Path(sys.argv[1]);result=analyse(src);dest=src.with_name(src.stem+'_analysis.json');dest.write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps(result,indent=2,allow_nan=False))
