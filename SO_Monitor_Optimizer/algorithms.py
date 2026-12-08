from collections import deque


def schedule(processes, algorithm, quantum=2):
    # Rows: name, arrival, burst, priority (smaller = higher).
    if not processes or quantum < 1 or len({p[0] for p in processes}) != len(processes) or any(a<0 or b<1 for _,a,b,_ in processes):
        raise ValueError('Procese invalide sau cuantum invalid.')
    pending=sorted(enumerate(processes),key=lambda x:(x[1][1],x[0]))
    remaining={p[0]:p[2] for p in processes}; first={}; finish={}; ready=[]; timeline=[]; t=0; i=0
    def admit():
        nonlocal i
        while i<len(pending) and pending[i][1][1]<=t:
            ready.append(pending[i][1]); i+=1
    while len(finish)<len(processes):
        admit()
        if not ready:
            end=pending[i][1][1]; timeline.append(('IDLE',t,end)); t=end; continue
        if algorithm in ('SJF','SRTF','Priority'):
            ready.sort(key=lambda p: ((p[3] if algorithm=='Priority' else remaining[p[0]]),p[1],p[0]))
        p=ready.pop(0); name=p[0]; first.setdefault(name,t)
        duration=min(remaining[name],quantum) if algorithm=='Round Robin' else min(remaining[name],pending[i][1][1]-t) if algorithm=='SRTF' and i<len(pending) else remaining[name]
        timeline.append((name,t,t+duration)); t+=duration; remaining[name]-=duration; admit()
        if remaining[name]: ready.append(p)
        else: finish[name]=t
    rows=[(n,a,b,pr,finish[n],finish[n]-a,finish[n]-a-b,first[n]-a) for n,a,b,pr in processes]
    return timeline,rows


def allocate(holes, requests, algorithm):
    if not holes or any(x<0 for x in holes) or any(x<=0 for x in requests): raise ValueError('Dimensiuni invalide.')
    holes=list(holes); cursor=0; rows=[]
    for k,size in enumerate(requests,1):
        order=list(range(len(holes)))
        if algorithm=='Next Fit': order=order[cursor:]+order[:cursor]
        candidates=[i for i in order if holes[i]>=size]
        if not candidates: rows.append((k,size,None,holes.copy())); continue
        idx=min(candidates,key=lambda i:holes[i]) if algorithm=='Best Fit' else max(candidates,key=lambda i:holes[i]) if algorithm=='Worst Fit' else candidates[0]
        holes[idx]-=size; cursor=idx; rows.append((k,size,idx+1,holes.copy()))
    return rows,holes


def pages(references, capacity, algorithm, reset=4):
    # Reference: (page, write flag). NRU ties use oldest load time.
    if capacity<1 or reset<1: raise ValueError('Numar cadre/interval invalid.')
    frames={}; queue=deque(); rows=[]; faults=0; writes=0
    for t,(p,w) in enumerate(references):
        if algorithm=='NRU' and t and t%reset==0:
            for x in frames.values(): x['r']=0
        hit=p in frames; victim=None
        if not hit:
            faults+=1
            if len(frames)==capacity:
                if algorithm=='FIFO': victim=queue.popleft()
                elif algorithm=='LRU': victim=min(frames,key=lambda x:frames[x]['last'])
                elif algorithm=='NRU': victim=min(frames,key=lambda x:(2*frames[x]['r']+frames[x]['m'],frames[x]['load']))
                else:
                    while frames[queue[0]]['r']:
                        frames[queue[0]]['r']=0; queue.rotate(-1)
                    victim=queue.popleft()
                writes+=frames[victim]['m']; del frames[victim]
                if victim in queue: queue.remove(victim)
            frames[p]={'load':t,'last':t,'r':0,'m':0}; queue.append(p)
        frames[p]['last']=t; frames[p]['r']=1; frames[p]['m']|=int(w)
        rows.append((p,'W' if w else 'R','HIT' if hit else 'FAULT',victim,list(frames)))
    return rows,faults,writes
