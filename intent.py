"""Train a small offline preview helper using synthetic English instructions."""
from collections import Counter
import json
from math import log
from pathlib import Path
import re
from flight import LABELS, parse

FILE = Path(__file__).with_name('intent.json')
VERBS = {'point': ['show me', 'locate', 'highlight', 'find', 'point at', 'move to'],
         'read screen': ['read', 'describe', 'scan', 'inspect', 'tell me about', 'check']}
FILLER = set('can could you please kindly the my button label now for me this'.split())


def train():
    data = {}
    for action, phrases in VERBS.items():
        counts = Counter()
        for phrase in phrases:
            for intro in ('', 'please ', 'can you ', 'could you kindly '):
                for suffix in ('', ' now', ' for me'):
                    counts.update((intro + phrase + suffix).split())
        data[action] = counts
    FILE.write_text(json.dumps(data, indent=2, sort_keys=True)+'\n', encoding='utf8')


def preview(text):
    try:
        return parse(text)
    except ValueError:
        if not isinstance(text,str) or not re.fullmatch(r'[a-zA-Z ]{1,90}[?.!]?', text):
            raise
        tokens = text.rstrip('?.!').lower().split()
        targets = [t for t in tokens if t in (*LABELS, 'screen', 'window')]
        if len(targets)!=1:
            raise
        data = json.loads(FILE.read_text(encoding='utf8'))
        vocab = set().union(*data.values())
        features = [t for t in tokens if t not in FILLER and t not in targets]
        if not features or any(t not in vocab for t in features):
            raise
        scores = {}
        for action, counts in data.items():
            total = sum(counts.values())+len(vocab)
            scores[action] = sum(log((counts.get(t,0)+1)/total) for t in features)
        best = max(scores,key=scores.get)
        if abs(scores['point']-scores['read screen'])<log(5) or any(t not in data[best] for t in features):
            raise
        if best=='point' and targets[0] in LABELS:
            return parse('point '+targets[0])
        if best=='read screen' and targets[0] in ('window','screen'):
            return parse('read screen')
        raise


if __name__=='__main__':
    train()
