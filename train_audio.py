"""Train a microphone signal quality classifier. See AUDIO.md for provenance."""
import io
import json
import tarfile
import time
import unicodedata
import urllib.request
from pathlib import Path

import numpy as np
from faster_whisper import WhisperModel
from faster_whisper.audio import decode_audio

ROOT = 'https://huggingface.co/datasets/google/fleurs/resolve/main/data/'
rng = np.random.default_rng(84)


def fetch(url):
    for attempt in range(4):
        try:
            return urllib.request.urlopen(url, timeout=100)
        except OSError:
            if attempt == 3:
                raise
            time.sleep(2**attempt)


def clips(language, split, count):
    base = ROOT + language + '/'
    print('Reading', language, split, flush=True)
    with fetch(base + split + '.tsv') as f:
        rows = (line.split('\t') for line in f.read().decode('utf8').splitlines())
        texts = {r[1]: r[2] for r in rows if len(r) >= 4}
    with fetch(base + 'audio/' + split + '.tar.gz') as f, tarfile.open(fileobj=f, mode='r|*') as archive:
        for entry in archive:
            name = Path(entry.name).name
            if not entry.isfile() or name not in texts or entry.size > 6000000:
                continue
            wave = decode_audio(io.BytesIO(archive.extractfile(entry).read()), sampling_rate=16000)
            if len(wave) < 16000 or np.max(np.abs(wave)) < 0.001:
                continue
            yield wave, texts[name]
            count -= 1
            if not count:
                return
    raise ValueError('Insufficient recordings')


def features(wave):
    frames = wave[:len(wave)//512*512].reshape(-1,512)
    level = np.sqrt(np.mean(frames**2, axis=1))
    low, high = np.percentile(level,[10,90])
    return [1, np.log10(high+1e-6), np.log10((high+1e-6)/(low+1e-6)),
            np.sqrt(np.mean(np.abs(wave) >= .99))]


def variants(wave):
    clean = wave / np.max(np.abs(wave)) * rng.uniform(.38,.85)
    yield features(clean), 1
    yield features(clean*.015), 0
    yield features(np.clip(clean*6,-1,1)), 0
    yield features(np.clip(clean+rng.normal(0,np.std(clean),len(clean)),-1,1)), 0


def words(text):
    return ''.join(c if unicodedata.category(c)[0] in 'LMN' else ' '
                   for c in unicodedata.normalize('NFC',text.lower())).split()


def edits(ref, hyp):
    row = list(range(len(hyp)+1))
    for i,a in enumerate(ref,1):
        new = [i]
        for j,b in enumerate(hyp,1):
            new.append(min(new[-1]+1,row[j]+1,row[j-1]+int(a!=b)))
        row = new
    return row[-1]


def main():
    locales = ['te_in','hi_in','en_us']
    data = [pair for lang in locales for wave,_ in clips(lang,'train',200) for pair in variants(wave)]
    X,y = map(np.array,zip(*data))
    scale = np.std(X,axis=0)
    scale[0] = 1
    X /= scale
    w = np.zeros(4)
    for _ in range(3500):
        pred = 1/(1+np.exp(-X@w))
        w -= .15*(X.T@(pred-y)/len(y)+.0002*w)
    w /= scale
    print('QUALITY_WEIGHTS',json.dumps(w.tolist()),flush=True)
    model = WhisperModel('tiny',device='cpu',compute_type='int8',cpu_threads=3)
    report = {'weights':w.tolist(),'training_examples':len(y)}
    for lang in locales:
        errors = total = 0
        matrix = np.zeros((2,2),dtype=int)
        for i,(wave,text) in enumerate(clips(lang,'test',50)):
            for x,label in variants(wave):
                matrix[label,int(np.dot(w,x)>0)] += 1
            if i < 8:
                chunks,_ = model.transcribe(wave,language=lang[:2],beam_size=3)
                ref = words(text)
                errors += edits(ref,words(' '.join(s.text for s in chunks)))
                total += len(ref)
        report[lang] = dict(confusion=matrix.tolist(),word_errors=errors,words=total,wer=errors/total)
        print('EVALUATION',lang,report[lang],flush=True)
    Path('audio-results.json').write_text(json.dumps(report,indent=2)+'\n')


if __name__ == '__main__':
    main()
