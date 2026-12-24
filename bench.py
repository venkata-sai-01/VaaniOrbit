"""Measure local preview latency and, optionally, real transcription and planning."""
import argparse
from statistics import median
from time import perf_counter
from pathlib import Path
from action_lab import normalize
from intent import preview


def timed(name,task,runs):
    values=[]
    for _ in range(runs):
        start=perf_counter()
        task()
        values.append((perf_counter()-start)*1000)
    ordered=sorted(values)
    print(f'{name} ({runs} trials) first {values[0]:.2f} ms, median {median(values):.2f} ms, p95 {ordered[int(.95*(runs-1))]:.2f} ms')


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--audio',type=Path)
    parser.add_argument('--language',choices=['en','hi','te'],default='en')
    parser.add_argument('--qwen',action='store_true')
    args=parser.parse_args()
    for text in ['point help then click next','మునుపటి చూపించు','स्क्रीन पढ़ो']:
        timed('Offline command preview',lambda:preview(normalize(text)),500)
    if args.audio:
        from devices import transcribe
        data=args.audio.read_bytes()
        def recognize():
            if not transcribe(data,args.language):raise ValueError('No speech recognized.')
        timed('Whisper clip transcription',recognize,10)
    if args.qwen:
        from ai_setup import check_planner
        timed('Qwen text plan',check_planner,10)
