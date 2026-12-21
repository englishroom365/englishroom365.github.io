#!/usr/bin/env python3
"""Render selected high-quality Kokoro voices. Local and CI builds. No learner data."""
import argparse, hashlib, json, re, subprocess, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
VOICE_IDS=['af_heart','af_bella','af_sarah','af_aoede','af_kore','af_nova']
LABELS={v:'美式女声 · '+v.partition('_')[2].title() for v in VOICE_IDS}
LABELS['af_heart']='美式女声 · Heart（默认）'
SAMPLE='Every morning, thousands of people pass through the city without looking up. But when a small bookshop opened near the station, something changed. Travelers began to slow down, share stories, and rediscover the joy of reading. What made the difference? It was not the books alone, but the sense of belonging.'
def data():
    raw=(ROOT/'index.html').read_text(encoding='utf-8')
    m=re.search(r'\bbuiltin\s*=\s*',raw)
    if not m: raise ValueError('Cannot find the original article data.')
    return json.JSONDecoder().raw_decode(raw[m.end():])[0]
def sentences(article):
    result=[]
    for en,_ in article['p']:
        result.extend(q.strip() for q in (re.findall(r"""[^.!?]+[.!?]+[”"']?|[^.!?]+$""",en) or [en]) if q.strip())
    return result
def load_lessons():
    lessons=[(a['id'],sentences(a)) for a in data()]
    assert len(lessons)==50, 'Expected 50 existing articles.'
    assert sum(len(lines) for _,lines in lessons)==2025, 'Article sentence count has changed; refusing mismatched audio.'
    assert len({i for i,_ in lessons})==50
    return lessons+[('sample',[SAMPLE])]
def atomic_json(path,obj,prefix='',suffix=''):
    path.parent.mkdir(parents=True,exist_ok=True)
    temp=path.with_suffix(path.suffix+'.tmp')
    temp.write_text(prefix+json.dumps(obj,ensure_ascii=False,separators=(',',':'))+suffix,encoding='utf-8')
    temp.replace(path)
def render(track_id,lines,voice,make):
    path=ROOT/'audio'/voice/(track_id+'.mp3')
    tmp=path.with_suffix('.tmp.mp3');path.parent.mkdir(parents=True,exist_ok=True)
    cues=[];frames=0
    p=subprocess.Popen(['ffmpeg','-v','error','-nostdin','-threads','1','-y','-f','s16le','-ar','24000','-ac','1','-i','-','-c:a','libmp3lame','-b:a','48k',str(tmp)],stdin=subprocess.PIPE)
    try:
        for text in lines:
            cues.append(round(frames/24000,5))
            pcm=make(text)
            if not pcm or len(pcm)%2: raise RuntimeError(f'Empty or invalid audio: {track_id} {text[:40]}')
            pcm+=b'\0'*(2*6000)  # 250 ms between sentences
            p.stdin.write(pcm);frames+=len(pcm)//2
        p.stdin.close()
        if p.wait():raise RuntimeError('MP3 encoding failed: '+track_id)
        actual=float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(tmp)]))
        duration=round(frames/24000,5)
        if abs(actual-duration)>.15:raise RuntimeError(f'Unexpected MP3 duration: {track_id}')
        tmp.replace(path)
    except BaseException:
        if p.poll() is None:p.kill()
        p.wait();tmp.unlink(missing_ok=True);raise
    return {'src':path.relative_to(ROOT).as_posix(),'cues':cues,'duration':duration,'text_sha256':hashlib.sha256('\n'.join(lines).encode()).hexdigest()}
def checkpoint_ok(t,lines):
    try:
        return (t['text_sha256']==hashlib.sha256('\n'.join(lines).encode()).hexdigest()
           and len(t['cues'])==len(lines) and (ROOT/t['src']).is_file()
           and (ROOT/t['src']).stat().st_size>1000 and t['duration']>0)
    except (KeyError,TypeError):return False
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--voices',nargs='+',default=VOICE_IDS,choices=VOICE_IDS);ap.add_argument('--jobs',type=int,default=4);ap.add_argument('--check-only',action='store_true');args=ap.parse_args()
    lessons=load_lessons()
    if args.check_only:
        print(json.dumps({'articles':len(lessons)-1,'sentences':sum(len(l) for i,l in lessons if i!='sample'),'voices':args.voices},ensure_ascii=False));return
    import numpy as np,torch
    from kokoro import KPipeline
    torch.set_num_threads(max(1,min(args.jobs,4)))
    pipeline=KPipeline(lang_code='a',repo_id='hexgrad/Kokoro-82M',device='cpu')
    dest=ROOT/'audio-manifest.js';existing={}
    if dest.exists():
        try:existing=json.loads(dest.read_text().split('=',1)[1].strip().rstrip(';'))
        except (IndexError,ValueError):pass
    existing={v:existing[v] for v in VOICE_IDS if v in existing}
    for voice in args.voices:
        ck=ROOT/'audio'/voice/'checkpoint.json'
        try: entries=json.loads(ck.read_text())
        except (FileNotFoundError,ValueError):entries={}
        def neural(text):
            if not any(c.isalnum() for c in text):return b'\0'*4800
            chunks=[]
            for _,_,audio in pipeline(text,voice=voice,speed=1):
                if audio is not None:
                    chunks.append(audio.detach().cpu().numpy() if hasattr(audio,'detach') else np.asarray(audio))
            if not chunks:raise RuntimeError('Kokoro returned no audio: '+text[:70])
            a=np.concatenate(chunks).astype('float32')
            if not np.all(np.isfinite(a)) or float(np.max(np.abs(a)))<.001:raise RuntimeError('Kokoro returned invalid/empty audio')
            return (np.clip(a,-1,1)*32767).astype('<i2').tobytes()
        for n,(i,l) in enumerate(lessons,1):
            if not checkpoint_ok(entries.get(i,{}),l):
                entries[i]=render(i,l,voice,neural)
                atomic_json(ck,entries)
            print(f'{voice}: {n}/{len(lessons)} {i}',flush=True)
        verified={i:entries[i] for i,l in lessons if checkpoint_ok(entries.get(i,{}),l)}
        if len(verified)!=51:raise RuntimeError(f'Incomplete voice {voice}')
        existing[voice]={'label':LABELS[voice],'tracks':verified}
        atomic_json(dest,{v:existing[v] for v in VOICE_IDS if v in existing},'window.ROOM_AUDIO_MANIFEST=',';\n')
    print('Complete:',{v:len(x['tracks']) for v,x in existing.items()},flush=True)
if __name__=='__main__':main()
