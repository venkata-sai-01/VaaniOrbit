"""Optional, user-triggered activity category export and local semantic search."""
import argparse
import getpass
import http.client
import json
import os
import re
from pathlib import Path
import assistant_core

def counts(rows):
    allowed = set(assistant_core.ACTIONS + ['note','point','click','scroll','type','analysis','search'])
    return {key:sum(kind==key for _,kind in rows) for key in sorted(allowed)
            if any(kind==key for _,kind in rows)}

def publish(summary):
    from supabase import create_client
    url = os.environ['VAANI_SUPABASE_URL']
    if not re.fullmatch(r'https://[a-z0-9-]+\.supabase\.co',url):
        raise ValueError('Use a Supabase project URL')
    print('Destination',url,'Last 20 category counts',summary)
    if input('Type SHARE to replace your saved counts: ')!='SHARE':
        return
    client = create_client(url,os.environ['VAANI_SUPABASE_PUBLISHABLE'])
    auth = client.auth.sign_in_with_password({'email':input('Email: '),'password':getpass.getpass()})
    try:
        client.table('orbit_counts').upsert({'owner':str(auth.user.id),'counts':summary}).execute()
        print('Saved counts')
    finally:
        client.auth.sign_out({'scope':'local'})

def find(summary,query):
    from qdrant_client import QdrantClient,models
    conn=http.client.HTTPConnection('127.0.0.1',11434,timeout=90)
    try:
        conn.request('POST','/api/embed',json.dumps({'model':'bge-m3','input':list(summary)+[query]}),
                     {'Content-Type':'application/json'})
        response=conn.getresponse()
        if response.status!=200:raise RuntimeError('Check Ollama and bge-m3')
        vectors=json.loads(response.read(2000000))['embeddings']
    finally:conn.close()
    db=QdrantClient(':memory:')
    try:
        db.create_collection('orbit',vectors_config=models.VectorParams(size=len(vectors[-1]),distance=models.Distance.COSINE))
        db.upsert('orbit',points=[models.PointStruct(id=i,vector=vectors[i],payload={'action':k,'count':v})
                                  for i,(k,v) in enumerate(summary.items())])
        for hit in db.query_points('orbit',query=vectors[-1],limit=3).points:print(hit.payload)
    finally:db.close()

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    choice=parser.add_mutually_exclusive_group(required=True)
    choice.add_argument('--find')
    choice.add_argument('--sync',action='store_true')
    args=parser.parse_args()
    summary=counts(assistant_core.history())
    if not summary:print('No recent activity to process.')
    elif args.sync:publish(summary)
    else:find(summary,args.find)
