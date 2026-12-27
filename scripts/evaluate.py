"""Check the published tracks, regenerate window lists and evaluate the paper metrics."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
T = np.arange(36, dtype=float)
FW = 1315.
REC = [f"S{i}" for i in range(1,11)]
MANUAL = [f"{c}-1" for c in "abcdefghij"] + ["44","45","46"]


def read(name):
    with (ROOT / name).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write(name, header, rows):
    if OUT is None:
        return
    with (OUT / name).open("w", encoding="utf8", newline="") as f:
        wr = csv.writer(f, lineterminator="\n")
        wr.writerow(header)
        wr.writerows(rows)


def index(rows):
    m = {int(r['frame']):r for r in rows}
    assert len(m) == len(rows) and list(m) == sorted(m)
    return m


def width(r):
    return float(r['x2']) - float(r['x1'])


def expected(got, target, places):
    if not np.allclose(np.round(got, places), target, rtol=0, atol=1e-8):
        raise ValueError(f"Got {got}, expected {target}")


def windows(d):
    count = 0
    for i in sorted(d):
        count = count + 1 if i-1 in d else 1
        if count >= 96:
            yield i-95


def fit(w):
    u = 1/w
    b, a = np.polyfit(T,u,1)
    r2 = np.corrcoef(T,u)[0,1]**2 if np.ptp(u) else 0.
    noise = 100*np.std((u-(a+b*T))*w**2)/w.mean()
    return (1/(a+95*b) if a+95*b>0 else np.nan), noise, r2


def signed_checks():
    rows = read("metadata/sequence_summary.csv")
    assert len(rows) == 26
    print("Video frames / analysis samples:", *(sum(int(r[k]) for r in rows)
          for k in ["video_frames","analysis_samples"]))
    assert sum(int(r['video_frames']) for r in rows)==10242
    assert sum(int(r['analysis_samples']) for r in rows)==7013
    assert sum(int(r['verified_rows']) for r in rows if r['sequence_id'] in REC)==2102
    if (ROOT/"MANIFEST.csv").is_file():
        for entry in read("MANIFEST.csv"):
            b = (ROOT/entry['path']).read_bytes()
            if hashlib.sha256(b).hexdigest() != entry['sha256']:
                raise ValueError("File changed: "+entry['path'])
    if VIDEOS:
        for r in read("videos/VIDEO_MANIFEST.csv"):
            h = hashlib.sha256()
            with (VIDEOS/r["release_video"]).open("rb") as f:
                for block in iter(lambda:f.read(2**20),b""):
                    h.update(block)
            assert h.hexdigest() == r["sha256"], r
        print("Verified all 26 MP4 files")


def gate():
    d = index(read("detections/S2.csv"))
    ann = index(read("annotations/detector/S2.csv"))
    assert all(abs(float(r['w_manual'])-width(ann[i]))<1e-6 for i,r in d.items())
    out = []
    for s in windows(d):
        assert all(d[j]['ok']=='1' for j in range(s,s+36))
        w = np.array([float(d[j]['w']) for j in range(s,s+36)])
        g = abs(w[-1]/w[0]-1)
        pred,_,r2 = fit(w)
        branch = "constant" if g<.08 else ("reciprocal" if r2>=.90 else "mlp")
        out.append([s,s+35,s+95,g,r2,branch,int(d[s+95]['ok'])])
        if s==56:
            target = width(ann[s+95])
            expected([100*g,pred,target],[24.9,191.2,175.2],1)
            expected(r2,.919,3)
            expected(FW/pred,6.88,2)
            print("Fig. 3: %.1f px, %.2f m, annotated %.1f px"%(pred,FW/pred,target))
    counts = [sum(row[5]==k for row in out) for k in ['constant','reciprocal','mlp']]
    assert counts == [4,10,71]
    print("Fig. 4 gate counts:",counts)
    write("s2_gate.csv",["start","last","target","abs_change","r2","branch","target_ok"],out)


def paired():
    out, n, points, counts = [], 0, [], {}
    for name in MANUAL:
        ann = index(read(f"annotations/manual/{name}.csv"))
        d = index(read(f"detections/{name}.csv"))
        assert all(abs(float(r['w_manual'])-width(ann[i]))<1e-6 for i,r in d.items())
        valid = {i:r for i,r in d.items() if r['ok']=='1'}
        starts = list(windows(valid))
        if starts:
            counts[name] = len(starts)
        for s in starts:
            row = [name,s,s+35,s+95]
            for key in ["w","w_manual"]:
                w = np.array([float(d[i][key]) for i in range(s,s+36)])
                pred,noise,r2 = fit(w)
                target = float(d[s+95][key])
                assert min(w)>2 and target>2 and pred>0
                row.extend([100*abs(pred-target)/target,noise,r2])
                if key=="w":
                    det_pred = pred
            row.append(100*abs(det_pred-target)/target)
            out.append(row)
        a = {i:width(r) for i,r in ann.items() if r['verified']=='1' and width(r)>2}
        n += len(a)
        if name=="g-1":
            assert next(i for i in range(175,211) if a[i]>117)==205
        for s in windows(a):
            w = np.array([a[i] for i in range(s,s+36)])
            pred,_,_ = fit(w)
            if np.isfinite(pred):
                gt = a[s+95]
                points.append([name,s,s+35,s+95,FW/w[-1],abs(pred-gt)/gt,abs(w[-1]-gt)/gt])
    assert n==3883 and len(out)==511 and len(points)==2532
    expected_counts = json.loads((ROOT/"splits/paired7.json").read_text(encoding="utf-8-sig"))
    assert counts=={r["sequence"]:r["windows"] for r in expected_counts["sequences"]}
    med = np.median([row[4:] for row in out],axis=0)
    expected(med[[0,3]],[10.5,3.6],1)
    expected(med[[1,2,4,5]],[2.74,.62,1.52,.84],2)
    print("Table 4: detector and manual [error %, noise %, R2]",np.round(med[:6],4))
    print("Additional check, both compared to manual targets:",np.round(med[[6,3]],2))
    write("paired_windows.csv",["sequence","start","last","target","det_err_pct","det_noise_pct",
          "det_r2","manual_err_pct","manual_noise_pct","manual_r2","det_vs_manual_err_pct"],out)
    write("manual_windows.csv",["sequence","start","last","target","z_m","reciprocal_err","constant_err"],points)
    z, phy, hold = np.array([r[4:] for r in points]).T
    bins = [14,20,25,30,40,50,60,90]
    lines = []
    for lo,hi in zip(bins,bins[1:]):
        sel = (z>=lo)&(z<hi)
        lines.append([lo,hi,int(sel.sum()),np.median(z[sel]),100*np.median(phy[sel]),100*np.median(hold[sel])])
    xx,yy = np.array(lines).T[3:5]
    cross = np.interp(10,yy,xx)
    write("range_bins.csv",["lo_m","hi_m","windows","median_z","reciprocal_pct","constant_pct"],lines)
    cdf = [[t,100*(phy<=t/100).mean(),100*(hold<=t/100).mean()] for t in range(0,61,2)]
    expected([cdf[5][1:],cdf[10][1:]],[[55.2,14.9],[77.9,57.9]],1)
    write("tolerance.csv",["threshold_pct","reciprocal_pct","constant_pct"],cdf)
    plot = round(float(np.interp(10, np.round(yy,1), np.round(xx,1))),1)
    print("Fig. 6: %d windows, crossing %.4f m; plotted bins %.1f m"%(len(z),cross,plot))


def loo():
    scores = {r['fold']:r for r in read("results/loo.csv")}
    rows = []
    for name in scores:
        if name in REC:
            w = [float(r['w']) for r in read(f"tracks/{name}.csv")]
            if name=="S3":
                w.append(float(read("extras/S3_archived_endpoint.csv")[0]["w_px"]))
        else:
            w = [float(r["w_px"]) for r in read(f"controls/{name}.csv")]
        x = np.lib.stride_tricks.sliding_window_view(np.array(w),96)
        obs = (x[:,:36]/x[:,35:36]).astype(np.float32).astype(float)
        gt = (x[:,95]/x[:,35]).astype(np.float32)
        k,b = np.polyfit(T,(1/obs).T,1)
        u = k*95+b
        pred = np.divide(1.,u,out=np.ones_like(u),where=u>1e-6)
        med = [100*np.median(np.abs(m-gt)/gt) for m in (np.ones(len(x)),pred)]
        expected(med,np.round([float(scores[name][k]) for k in ['constant','reciprocal']],1),1)
        rows.append([*med,*[float(scores[name][k]) for k in ['mlp','gate2','gate3']]])
    expected(np.median(rows,axis=0),[30.5,14.6,14.4,15.4,16.1],1)
    print("Fig. 2c: recalculated baselines + saved model results",np.round(np.median(rows,axis=0),1))
    if (ROOT/"results/noise.csv").exists():
        noisy = read("results/noise.csv")
        vals = []
        for level in (0,10,20):
            folds = [np.median([[float(r[m]) for m in ("reciprocal","linear","mlp","gru")]
                     for r in noisy if r['fold']==name and int(r['test_noise_pct'])==level],axis=0)
                     for name in scores]
            vals.append(np.median(folds,axis=0))
        expected(vals,[[14.6,15.6,13.6,11.6],[18.7,17.4,13.9,13.1],[29.9,19.4,15.2,15.9]],1)
        print("Table 3, saved experiment:",np.round(vals,1))


def spatial():
    def load(name, pad):
        a = read(f"tracks/{name}.csv")
        fr = [int(r['frame']) for r in a]
        for key in ("w","cx","cy"):
            v = np.interp(np.arange(0 if pad else fr[0],fr[-1]+1),fr,[float(r[key]) for r in a])
            yield np.median(np.lib.stride_tricks.sliding_window_view(np.pad(v,3,mode='edge'),7),axis=1)
    def metrics(name,step,h):
        w,x,y = [v[::step] for v in load(name,True)]
        win = lambda a: np.lib.stride_tricks.sliding_window_view(a,96)
        def delta(a):
            v = win(a)
            return np.polyfit(T,v[:,:36].T,1)[0]*h - (v[:,35+h]-v[:,35])
        k,b = np.polyfit(T,1/win(w)[:,:36].T,1)
        radial = FW*np.abs(k*(35+h)+b-1/win(w)[:,35+h])
        lat = .19*np.hypot(delta(x),delta(y))/win(w)[:,35]
        return [np.median(radial),np.median(lat)]
    # Spatial estimate in the text. This uses the guarded span, unlike Fig. 5.
    lateral, radial = [], []
    mlp = {r["fold"]:float(r["mlp"]) for r in read("results/loo.csv")}
    for name in REC:
        w,x,y = load(name,False)
        def delta(v):
            m = np.lib.stride_tricks.sliding_window_view(v,96)
            return np.polyfit(T,m[:,:36].T,1)[0]*60-(m[:,95]-m[:,35])
        lateral.append(np.median(.28*np.hypot(delta(x),delta(y))/w[35:-60]))
        widths = np.array([float(r["w"]) for r in read(f"tracks/{name}.csv")])
        radial.append(np.median(FW/widths)*round(mlp[name],1)/100)
    r,l = round(float(np.median(radial)),2),round(float(np.median(lateral)),2)
    expected([r,l,np.hypot(r,l)],[1.42,1.05,1.77],2)
    print("Spatial estimates, m:",r,l,round(float(np.hypot(r,l)),2))
    sel = [n for n in REC if len(next(load(n,True))[::3])>=101]
    assert sel==["S5","S6","S7","S8"]
    rows = []
    for step in (1,2,3):
        for h in (12,30,60):
            vals = np.median([metrics(n,step,h) for n in sel],axis=0)
            rows.append([step*5,h/60,*vals])
    write("speed.csv",["effective_mps","lead_s","radial_m","lateral_m"],rows)
    expected(np.array(rows)[2::3,2:],[[.99,.58],[2.29,2.86],[5.24,4.79]],2)
    print("Fig. 5, radial and lateral at 1 s:",np.round(np.array(rows)[2::3,2:],2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--out",type=Path,help="write regenerated CSVs outside the release")
    parser.add_argument("--videos",type=Path,help="directory containing the 26 MP4 files")
    args = parser.parse_args()
    OUT,VIDEOS = args.out,args.videos
    if OUT:
        OUT.mkdir(exist_ok=True,parents=True)
    signed_checks()
    gate()
    paired()
    loo()
    spatial()
    print("OK")
