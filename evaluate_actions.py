"""Replay generated plans in a simulated controller, never on a user desktop."""
from collections import Counter
import json
from pathlib import Path
import sys
from flight import Halt, Runner, parse
from action_lab import normalize


class Clock:
    def wait(self,seconds):return False
    def is_set(self):return False


class Practice:
    def __init__(self,button,result):
        self.button=button
        self.result=result
        self.value=''
        self.clicks=0
        self.pointer=(0,0)
    def position(self):return self.pointer
    def move(self,p):
        self.pointer=p
        return p
    def click(self,p):
        assert p==(24,32)
        self.clicks+=1
    def check(self):pass
    def focus(self):return 1
    def write(self,c):self.value+=c
    def frame(self):
        return [(self.value,4,4),(self.result if self.clicks else self.button,24,32)]


def replay(folder):
    def rows(key):
        with (folder/(key+'.jsonl')).open(encoding='utf8') as f:
            for row in f:yield json.loads(row)
    languages=Counter()
    unique=set()
    for item in rows('instructions'):
        text=item['text']
        assert parse(normalize(text))==parse(item['command'])
        unique.add(text)
        languages[item['language']]+=1
    print('Templates expanded',languages,'unique strings',len(unique))
    ok=0
    for item in rows('workflows'):
        steps=parse(' then '.join(item['steps']))
        d=Practice(steps[1].value,steps[2].value)
        Runner(d,lambda *_:None,Clock(),lambda rows:rows).run(steps)
        assert d.clicks==1 and d.value==steps[0].value
        ok+=1
    print('Simulated routines',ok)
    passed=0
    for item in rows('recovery'):
        d=Practice('next','complete')
        reason=item['reason']
        def observe(rows):
            if reason=='ambiguous label':return rows+[('next',240,220)]
            if reason=='text not visible':return []
            raise Halt(reason)
        try:Runner(d,lambda *_:None,Clock(),observe).run(parse('click next'))
        except Halt:
            assert not d.clicks
            passed+=1
        else:raise AssertionError('Expected halt')
    print('Simulated stops',passed)


if __name__=='__main__':replay(Path(sys.argv[1]))
