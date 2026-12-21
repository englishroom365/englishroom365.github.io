from pathlib import Path
import sys
p=Path(sys.argv[1])
s=p.read_text(encoding='utf-8')
old="function selectedTrack(){if(lessons[idx]?.blob||chosen.startsWith('sys_'))return null;let t=manifest[chosen]?.tracks?.[lessons[idx]?.id];return t&&!failedTracks.has(t.src)&&Array.isArray(t.cues)&&t.cues.length===sentences().length?t:null}"
new=r"""// Audio was rendered using the original splitter; the reader preserves abbreviations.
const audioCueMaps=new WeakMap();
function audioCueMap(lesson){
 if(audioCueMaps.has(lesson))return audioCueMaps.get(lesson);
 const original=lesson.p.flatMap(([en])=>(en.match(/[^.!?]+[.!?]+[”"']?|[^.!?]+$/g)||[en]).map(x=>x.trim()).filter(Boolean));
 const displayed=lesson.p.flatMap(([en])=>splitSentence(en));
 const clean=s=>s.replace(/\s/g,''),starts=[];let cursor=0;
 for(const line of displayed){
   const target=clean(line);let actual='';starts.push(cursor);
   while(cursor<original.length&&actual.length<target.length)actual+=clean(original[cursor++]);
   if(actual!==target)return null;
 }
 if(cursor!==original.length)return null;
 const map={starts,sourceCount:original.length};audioCueMaps.set(lesson,map);return map;
}
function selectedTrack(){
 const lesson=lessons[idx];if(!lesson||lesson.blob||chosen.startsWith('sys_'))return null;
 const t=manifest[chosen]?.tracks?.[lesson.id];
 if(!t||!Array.isArray(t.cues))return null;
 const alignment=audioCueMap(lesson);
 if(!alignment||t.cues.length!==alignment.sourceCount||alignment.starts.length!==sentences().length)return null;
 return {...t,cues:alignment.starts.map(i=>t.cues[i])};
}"""
assert s.count(old)==1
p.write_text(s.replace(old,new,1),encoding='utf-8')
print('Aligned audio cue positions to displayed sentence boundaries without changing text, MP3s or study data.')
