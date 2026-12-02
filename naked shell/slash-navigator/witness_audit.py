"""Independent test oracle: read-only witness reconstruction, no app imports."""
import hashlib, json, sqlite3
from pathlib import Path


def inspect_rows(rows):
    last='GENESIS'; head=''; state={}; active={}; count=0; commits=0
    def require(ok):
        if not ok: raise ValueError('invalid witness sequence or binding')
    for seq,body,checksum in rows:
        count+=1
        require(seq==count and hashlib.sha256(body.encode('ascii')).hexdigest()==checksum)
        ev=json.loads(body); require(ev['prev']==last)
        kind,tx,d=ev['kind'],ev['tx'],ev['data']
        if count==1:
            require(kind=='GENESIS' and tx=='GENESIS'); state=d['state']; head=checksum
        elif kind=='INTENT':
            require(not active and d['predecessor']==head and tx==f'tx-{seq}')
            active={'tx':tx,'intent':d['intent'],'phase':kind}
        else:
            require(bool(active) and active['tx']==tx)
            if kind=='VALIDATED':
                require(active['phase']=='INTENT')
                payload=d['candidate']; seal=hashlib.sha256(payload.encode('ascii')).hexdigest(); require(seal==d['digest'])
                c=json.loads(payload); i=active['intent']
                require(c['generation']==i['generation'] and c['stamp']==i['expected'] and c['state']['identity']==c['stamp'][:2])
                require(c['listing']['base_stamp']==c['stamp'] and c['listing']['base_identity']==c['state']['identity'])
                active.update(phase=kind,seal=seal,state=c['state'])
            elif kind=='SYNC':
                require(active['phase']=='VALIDATED' and d=={'digest':active['seal'],'predecessor':head})
                active.update(phase=kind,ack=checksum)
            elif kind=='COMMIT':
                require(active['phase']=='SYNC' and d=={'ack':active['ack'],'digest':active['seal'],'predecessor':head})
                state=active['state']; head=checksum; commits+=1; active={}
            elif kind=='ABORT':
                require(active['phase'] in ('INTENT','VALIDATED','SYNC')); active={}
            else: require(False)
        last=checksum
    require(count>0)
    return {'state':state,'head':head,'pending':bool(active),'commits':commits,'events':count}


def inspect_file(path):
    db=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)
    try: return inspect_rows(db.execute('SELECT seq,body,hash FROM events ORDER BY seq'))
    finally: db.close()
