"""Reproducible synthetic workflow data. No user files, microphones or desktop."""
import argparse
import json
import random
from pathlib import Path


LABELS = 'practice next back previous help home view about search refresh'.split()
TE = 'ప్రాక్టీస్ తదుపరి వెనుక మునుపటి సహాయం హోమ్ వీక్షణ గురించి శోధన రిఫ్రెష్'.split()
HI = 'अभ्यास अगला पीछे पिछला मदद होम दृश्य परिचय खोज रीफ्रेश'.split()
STOP = {'stop','cancel','ఆపు','ఆపండి','ఆపేయి','రద్దు','रुको','रुकिए','रोकें','बंद करो'}
UNITS = {'read screen':'read screen','స్క్రీన్ చదువు':'read screen','స్క్రీన్ చదవండి':'read screen',
         'स्क्रीन पढ़ो':'read screen','स्क्रीन पढ़ें':'read screen'}
for en,te,hi in zip(LABELS,TE,HI):
    for key in (en,te,hi):
        for prefix,suffix,op in [('point ','','point'),('show ','','point'),('click ','','click'),
                                  ('',' చూపించు','point'),('',' చూపించండి','point'),('',' క్లిక్ చేయి','click'),
                                  ('',' క్లిక్ చేయండి','click'),('',' दिखाओ','point'),('',' दिखाएं','point'),
                                  ('',' पर क्लिक करो','click'),('',' पर क्लिक करें','click')]:
            if key==te and 'చూపి' not in suffix and 'క్లిక్' not in suffix:continue
            if key==hi and 'दिख' not in suffix and 'क्लिक' not in suffix:continue
            UNITS[prefix+key+suffix]=op+' '+en


def normalize(text):
    import re
    if not isinstance(text,str) or len(text)>320:raise ValueError('Short instructions only.')
    parts=re.split(r'\s+(?:then|తర్వాత|फिर)\s+',text.strip(),flags=re.I)
    return ' then '.join(UNITS.get(p.strip().casefold().rstrip('।.!?'),p) for p in parts)


def render(i):
    # Two choices, randomized order, colors and positions. Evaluation uses a vertical layout.
    from PIL import Image, ImageDraw, ImageFont
    rng=random.Random(i)
    target=rng.choice(LABELS)
    distractor=rng.choice([x for x in LABELS if x!=target])
    correct=rng.randrange(2)
    image=Image.new('RGB',(320,200),rng.choice(['#faf7ef','#e7f4ff','#f0fff9']))
    draw=ImageDraw.Draw(image)
    font=ImageFont.load_default(size=18)
    draw.text((12,10),'Practice   /   '+str(i),fill='#203348',font=font)
    boxes=[]
    for pos in (0,1):
        x,y=(rng.randint(30,140),48+pos*75) if i>=100000 else (rng.randint(5,22)+pos*155,rng.randint(55,136))
        boxes.append([x,y,x+130,y+48])
        draw.rounded_rectangle(boxes[-1],9,fill=rng.choice(['#194e61','#473577','#1b6654']))
        draw.text((x+65,y+24),target if pos==correct else distractor,anchor='mm',fill='white',font=font)
    return image,dict(id=i,target=target,box=boxes[correct],answer=('top bottom' if i>=100000 else 'left right').split()[correct])


def generate(folder):
    folder.mkdir(parents=True,exist_ok=False)
    import itertools
    def output(name,rows):
        with (folder/(name+'.jsonl')).open('w',encoding='utf8') as f:
            for row in rows:f.write(json.dumps(row,ensure_ascii=False)+'\n')
    def screens():
        for i in range(100000):
            img,item=render(i)
            img.save(folder/f'{i}.png')
            yield dict(item,image=f'{i}.png',action={'point':item['box']} if i%2 else {'type':f'example {i}'})
    output('screens',screens())
    def commands():
        for lang,n,forms,join in [('en',30000,LABELS,' then '),('hi',10000,HI,' फिर '),('te',10000,TE,' తర్వాత ')]:
            options=[k for k,v in UNITS.items() if any(w in k.split() for w in forms)
                     and (lang!='en' or k.isascii()) and (lang!='hi' or 'क्लिक' in k or 'दिख' in k)
                     and (lang!='te' or 'క్లిక్' in k or 'చూపి' in k)]
            seq=itertools.chain.from_iterable(itertools.product(options,repeat=r) for r in range(1,5))
            for combo in itertools.islice(seq,n):
                text=join.join(combo)
                yield dict(language=lang,text=text,command=normalize(text))
    output('instructions',commands())
    output('workflows',({'steps':[f'type test {i}',f'click {LABELS[i%10]}',f'wait for result {i}']} for i in range(10000)))
    output('recovery',({'case':i,'reason':['window moved','focus changed','ambiguous label','text not visible'][i%4],
                         'action':'retry observation' if i%4==3 else 'stop','repeat_input':False} for i in range(20000)))


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('new_directory',type=Path)
    generate(parser.parse_args().new_directory)
