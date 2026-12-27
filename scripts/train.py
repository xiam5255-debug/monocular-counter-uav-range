"""Re-train the two experiments separately. Run from any working directory."""
import argparse
import csv
from pathlib import Path

import numpy as np
import torch
from torch import nn

ROOT = Path(__file__).resolve().parents[1]
HS = [12, 30, 60]
OBS = 36


def read(path):
    with (ROOT / path).open(encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def data(corrected=False):
    # Fold order matters because the original training stream is sequential.
    d = {}
    for j in (11,12,13,1,2,3,4,5,6,7,8,9,10):
        name = f"S{j}"
        part = "tracks" if j <= 10 else "controls"
        key = "w" if j <= 10 else "w_px"
        w = [float(r[key]) for r in read(f"{part}/{name}.csv")]
        if j == 3 and not corrected:
            w.append(float(read("extras/S3_archived_endpoint.csv")[0]["w_px"]))
        d[name] = np.asarray(w)
    return d


def windows(w, noise=0., rng=None):
    x, y = [], []
    for i in range(OBS-1, len(w)-max(HS)):
        seg = w[i-OBS+1:i+1].copy()
        if seg[-1] <= 1:
            continue
        if noise:
            seg *= 1 + rng.normal(0, noise, len(seg))
        x.append((seg/seg[-1]).astype(np.float32))
        y.append((w[i+np.array(HS)]/seg[-1]).astype(np.float32))
    return np.stack(x), np.stack(y)


class MLP(nn.Module):
    def __init__(self):
        super().__init__()
        self.f = nn.Sequential(nn.Linear(OBS,32), nn.ReLU(), nn.Linear(32,32),
                               nn.ReLU(), nn.Linear(32,len(HS)))

    def forward(self, x):
        return self.f(x)


class GRU(nn.Module):
    def __init__(self):
        super().__init__()
        self.g = nn.GRU(1,16,batch_first=True)
        self.f = nn.Linear(16,len(HS))

    def forward(self, x):
        out, _ = self.g(x.unsqueeze(-1))
        return self.f(out[:,-1])


def train(net, x, y):
    opt = torch.optim.Adam(net.parameters(), lr=2e-3)
    loss = nn.SmoothL1Loss()
    x, y = torch.from_numpy(x), torch.from_numpy(y)
    for _ in range(200):
        net.train()
        perm = torch.randperm(len(x))
        for i in range(0,len(x),256):
            idx = perm[i:i+256]
            opt.zero_grad()
            loss(net(x[idx]), y[idx]).backward()
            opt.step()
    return net.eval()


def predictors(x):
    t = np.arange(36, dtype=float)
    u = 1./np.maximum(x.astype(float),1e-6)
    k, b = np.polyfit(t,u.T,1)
    fut = k*95 + b
    inv = np.divide(1.,fut,out=np.ones_like(fut),where=fut>1e-6)
    slope, intercept = np.polyfit(t,x.T,1)
    lin = np.maximum(1e-3, slope*95+intercept)
    r2 = np.array([np.corrcoef(row,t)[0,1]**2 for row in u])
    return inv, lin, r2


def run(args):
    torch.set_num_threads(args.threads)
    torch.manual_seed(0)
    rng = np.random.default_rng(0)
    seq = data(args.corrected)
    noise = args.experiment == 'noise'
    header = ['fold','test_noise_pct','seed','constant','reciprocal','linear','mlp']
    header += ['gru'] if noise else ['gate2','gate3']
    rows = []
    for name in seq:
        if noise:
            rng = np.random.default_rng(0)
        parts = [windows(a,0.04,rng) for n,a in seq.items() if n != name]
        xtr, ytr = [np.concatenate(col) for col in zip(*parts)]
        mlp = train(MLP(),xtr,ytr)
        if noise:
            gru = train(GRU(),xtr,ytr)
        for level in ([0,10,20] if noise else [0]):
            for seed in ([500,501,502] if noise else [0]):
                x, y = windows(seq[name],level/100,np.random.default_rng(seed))
                w = torch.from_numpy(x)
                with torch.no_grad():
                    pred = mlp(w).numpy()[:,2]
                    inv, lin, r2 = predictors(x)
                    methods = [np.ones(len(x)), inv, lin, pred]
                    if noise:
                        methods += [gru(w).numpy()[:,2]]
                    else:
                        hold = np.abs(1/x[:,0]-1)<.08
                        methods += [np.where(hold,1.,pred),
                                    np.where(hold,1.,np.where(r2>=.90,inv,pred))]
                gt = y[:,2]
                row = [float(np.median(np.abs(m-gt)/gt)*100) for m in methods]
                rows.append([name,level,seed,*row])
        print(name,np.round(row,1),flush=True)
    if args.out:
        with args.out.open('w',newline='',encoding='utf8') as f:
            wr = csv.writer(f,lineterminator='\n')
            wr.writerow(header)
            wr.writerows(rows)
    print(header[3:])
    for level in ([0,10,20] if noise else [0]):
        med = [np.median([r[3:] for r in rows if r[:2]==[n,level]],axis=0) for n in seq]
        print(level,np.round(np.median(med,axis=0),1))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('experiment',choices=['loo','noise'])
    ap.add_argument('--out',type=Path)
    ap.add_argument('--threads',type=int,default=14)
    ap.add_argument('--corrected',action='store_true',help='omit the S3 historical endpoint')
    run(ap.parse_args())
