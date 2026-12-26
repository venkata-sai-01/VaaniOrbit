"""Small isolated-word classifier. No hardware access or desktop execution.
Data: Pete Warden, Google Speech Commands (CC BY 4.0), TensorFlow mini subset.
https://www.tensorflow.org/tutorials/audio/simple_audio
https://creativecommons.org/licenses/by/4.0/
"""
import hashlib, io, json, sys, wave, zipfile
from pathlib import Path
import torch
from torch import nn

WORDS = "down go left no right stop up yes".split()
OUT = Path("keyword-model")
torch.set_num_threads(2)
torch.manual_seed(73)

def audio(data):
    with wave.open(io.BytesIO(data)) as f:
        if (f.getframerate(),f.getnchannels(),f.getsampwidth()) != (16000,1,2):
            raise ValueError("Need mono 16 kHz PCM16")
        x=torch.frombuffer(bytearray(f.readframes(16000)),dtype=torch.int16).float()/32768
        return nn.functional.pad(x,(0,16000-x.numel()))

def features(x):
    power=torch.stft(x,512,160,400,torch.hann_window(400),return_complex=True).abs().square()
    hz=torch.linspace(0,8000,257)
    mel=2595*torch.log10(1+hz/700)
    centers=torch.linspace(0,mel[-1],50)
    filters=(1-(centers[1:-1,None]-mel).abs()/centers[1]).clamp_min(0)
    spec=(filters@power+1e-6).log()
    return ((spec-spec.mean((1,2),True))/spec.std((1,2),keepdim=True).clamp_min(.01)).unsqueeze(1)

def network():
    layers=[]
    c=1
    for k in (16,32,48,64):
        layers.extend([nn.Conv2d(c,k,3,padding=1,bias=False),nn.BatchNorm2d(k),nn.ReLU(),nn.MaxPool2d(2)])
        c=k
    return nn.Sequential(*layers,nn.Flatten(),nn.Dropout(.25),nn.Linear(64*3*6,len(WORDS)))

def train(path):
    clips=[]; y=[]; ids=[]; groups=[set(),set()]
    with zipfile.ZipFile(path) as archive:
        for name in sorted(archive.namelist()):
            p=Path(name)
            if p.suffix!='.wav' or p.parent.name not in WORDS or p.name.startswith('.') or '__MACOSX' in name:continue
            speaker=p.stem.split('_nohash_')[0]
            held=int(hashlib.sha256(speaker.encode()).hexdigest(),16)%5==0
            groups[int(held)].add(speaker)
            clips.append(audio(archive.read(name)));y.append(WORDS.index(p.parent.name));ids.append(held)
    assert len(clips)==8000 and not groups[0]&groups[1]
    x=torch.stack(clips); del clips
    X=torch.cat([features(b) for b in x.split(128)])
    del x
    Y=torch.tensor(y); test=torch.tensor(ids); train_ids=(~test).nonzero().flatten()
    model=network()
    opt=torch.optim.AdamW(model.parameters(),lr=.002)
    sched=torch.optim.lr_scheduler.CosineAnnealingLR(opt,16)
    for epoch in range(16):
        for i in train_ids[torch.randperm(len(train_ids))].split(64):
            batch=X[i].roll(int(torch.randint(-7,8,())),dims=3)
            start=int(torch.randint(0,95,()))
            batch[:,:,:,start:start+6]=0
            opt.zero_grad()
            loss=nn.functional.cross_entropy(model(batch),Y[i])
            loss.backward();opt.step()
        sched.step()
        print('Epoch',epoch+1,flush=True)
    model.eval()
    with torch.no_grad():
        pred=torch.cat([model(b).argmax(1) for b in X[test].split(64)])
    gold=Y[test]
    cm=torch.bincount(gold*8+pred,minlength=64).reshape(8,8)
    stop=WORDS.index('stop')
    stats=dict(accuracy=(pred==gold).float().mean().item(),correct=int((pred==gold).sum()),
               test_count=len(gold),train_count=len(train_ids),speakers=list(map(len,groups)),
               stop_recall=float(cm[stop,stop]/cm[stop].sum()),stop_precision=float(cm[stop,stop]/cm[:,stop].sum().clamp_min(1)),
               labels=WORDS,confusion=cm.tolist(),source_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    print("KEYWORD_RESULT",json.dumps(stats))
    OUT.mkdir(exist_ok=True)
    (OUT/'metrics.json').write_text(json.dumps(stats,indent=2))
    torch.save(model.state_dict(),OUT/'weights.pt')
    (OUT/'NOTICE.txt').write_text(__doc__)
    (OUT/'voice_benchmark.py').write_bytes(Path(__file__).read_bytes())

if __name__=='__main__':
    path=Path(sys.argv[1])
    if path.suffix=='.zip':train(path)
    else:
        net=network()
        net.load_state_dict(torch.load(Path(__file__).with_name('weights.pt'),map_location='cpu',weights_only=True))
        net.eval()
        with torch.no_grad():print(WORDS[net(features(audio(path.read_bytes())[None])).argmax().item()])
