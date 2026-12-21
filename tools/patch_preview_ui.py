from pathlib import Path
import sys
p=Path(sys.argv[1] if len(sys.argv)>1 else 'index.html')
s=p.read_text(encoding='utf-8')
def replace(old,new):
 global s
 if s.count(old)!=1: raise SystemExit('Unexpected source match count: '+old[:120]+' '+str(s.count(old)))
 s=s.replace(old,new,1)
# Keep the existing voice selection and all educational data. Change only playback.
replace("const player=new Audio();player.preload='none';", "let player=new Audio();player.preload='none';let lineVoiceBadge=null;")
replace("function msg(s){voiceStatus.textContent=s}", """function msg(s){voiceStatus.textContent=s}
function voiceName(){return manifest[chosen]?.label||'设备系统音色'}
function naturalRequested(){return !chosen.startsWith('sys_')&&!lessons[idx]?.blob}
function clearVoiceBadge(){if(lineVoiceBadge){lineVoiceBadge.remove();lineVoiceBadge=null}}
function markVoiceLine(i,text,isError=false){
 clearVoiceBadge();const bar=document.querySelector('.sentence[data-index="'+i+'"] .sentenceTools');
 if(bar){lineVoiceBadge=document.createElement('span');lineVoiceBadge.textContent=text;lineVoiceBadge.style.cssText='font-size:11px;white-space:normal;padding:3px 6px;border-radius:4px;color:'+(isError?'#9f2626':'#17695e')+';background:'+(isError?'#fdeaea':'#daf0e8');bar.append(lineVoiceBadge)}
}
function reportVoiceError(i,reason){
 halt();single=false;lineOnce=false;updateSentence();
 const text=voiceName()+' · '+reason+'；未切换系统音色。请检查完整 audio 文件夹或重新选择音色。';
 msg(text);markVoiceLine(i,reason,true);
}""")
replace("else msg('本篇没有配套音频，将使用设备英语语音。')","else msg(voiceName()+' · 本篇配套音频暂不可用，不会自动改用其他音色。')")
replace("function stopPlayer(){playSerial++;clearInterval(clipTimer);","function stopPlayer(){clearVoiceBadge();playSerial++;clearInterval(clipTimer);")
# No automatic system voice on built-in articles.
replace("function fallback(i,repeat,once){if(!selectedVoice()){nativeHalt();msg('音频无法播放，设备也没有可用的本地英语语音。');return}msg('配套音频无法播放，已改用本地系统音色。');if(once)nativeLine(i,repeat);else{reading=true;nativeRead()}}","function fallback(i,repeat,once){reportVoiceError(i,'配套音频无法播放')}")
replace("const url=audioURL(t),start=t.cues[i]||0;let seekPending=true;","const url=audioURL(t),start=t.cues[i]||0;let seekPending=true;\n  if(player.src!==url){player=new Audio();player.preload='auto';player.src=url;}\n  if(kind!=='sample'){msg(voiceName()+' · 正在播放第 '+(i+1)+' 句');markVoiceLine(i,voiceName())}else msg(voiceName()+' · 正在试听');")
replace("  if(player.src!==url)player.src=url;\n","")
replace("if(j!==trackIndex){trackIndex=j;currentSentence=j;updateSentence()}","if(j!==trackIndex){trackIndex=j;currentSentence=j;updateSentence();msg(voiceName()+' · 正在播放第 '+(j+1)+' 句');markVoiceLine(j,voiceName())}")
replace("let t=selectedTrack();if(!t)return nativeRead();updateSentence();","let t=selectedTrack();if(!t){if(naturalRequested())return reportVoiceError(currentSentence,'没有匹配的正文音频');return nativeRead()}updateSentence();")
replace("let t=selectedTrack();if(!t)return nativeLine(i,repeat);let same=","let t=selectedTrack();if(!t){if(naturalRequested())return reportVoiceError(i,'没有匹配的正文音频');return nativeLine(i,repeat)}let same=")
replace("if(t){halt();audio.pause();loadTrack(t,0,'sample');return}}chooseSystem(chosen);return nativeSpeak(w)","if(t){halt();audio.pause();loadTrack(t,0,'sample');return}msg(voiceName()+' · 试听文件缺失');return}chooseSystem(chosen);return nativeSpeak(w)")
replace("menu.onchange=()=>{halt();chosen=menu.value;failedTracks.clear();settings.staticVoiceV65=chosen;save();description()};description();","""menu.onchange=()=>{
  const oldMode=mode,wasPlaying=mode&&!player.paused,wasReading=reading&&!paused,wasOnce=lineOnce&&!paused,wasSingle=single,oldIndex=currentSentence;
  halt();chosen=menu.value;failedTracks.clear();settings.staticVoiceV65=chosen;cfg.staticVoiceV65=chosen;save();description();currentSentence=oldIndex;
  if(oldMode==='sample'&&wasPlaying){speak('Good morning. How are you today?');return}
  if((oldMode==='once'&&wasPlaying)||(!oldMode&&wasOnce)){playLine(oldIndex,false);return}
  if((oldMode==='repeat'&&wasPlaying)||(!oldMode&&wasReading&&wasSingle)){playLine(oldIndex,true);return}
  if((oldMode==='full'&&wasPlaying)||(!oldMode&&wasReading)){single=false;reading=true;readSentence()}
 };description();""")
replace("配套音频支持全文、逐句、循环和倍速；单词及自定义文本使用设备语音。录音评测与朗读音频相互独立。","正文逐句、循环、全文均使用选定网站音色，播放时显示实际音色。切换音色会从当前句重新播放；若音频缺失则明确提示。单词及自定义文本仍使用设备实时语音。")
p.write_text(s,encoding='utf-8')
print('Patched voice playback controller; no article content or learner data changed.')
from pathlib import Path
import sys
p=Path(sys.argv[1] if len(sys.argv)>1 else 'index.html')
s=p.read_text(encoding='utf-8')
def replace(old,new):
 global s
 if s.count(old)!=1: raise SystemExit('Unexpected source match count: '+old[:120]+' '+str(s.count(old)))
 s=s.replace(old,new,1)
replace('<button style="float:right" onclick="lookup.hidden=true">关闭</button><h3 id="wordTitle"></h3><p id="meaning"></p><div class="controls"><button onclick="speak(currentWord)">🔊 单词发音</button><button onclick="saveWord()">加入生词本</button></div>', '<div style="display:flex;align-items:center;gap:8px;margin-bottom:8px"><h3 id="wordTitle" style="margin:0;overflow-wrap:anywhere"></h3><button id="wordSpeak" title="播放单词读音" aria-label="播放单词读音" onclick="speak(currentWord)" style="padding:5px 9px;flex:none">🔊</button><button style="margin-left:auto;flex:none" onclick="lookup.hidden=true">关闭</button></div><p id="meaning"></p><div class="controls"><button onclick="saveWord()">加入生词本</button></div>')
start="look=function(w,zh,sentence){currentWord=normWord(w);meaningInput.value='';activeDetails=wordDetails(w);"
new="""// Display one concise, context-matched sense without trimming the saved dictionary.
function compactWordMeaning(raw,zh=''){
 const source=String(raw||'').split(/\\n/).map(l=>l.trim()).filter(l=>l&&!l.startsWith('原形释义：'));
 if(!source.length)return '';
 const ordinary=source.filter(l=>!/^\\[[^\\]]+\\]/.test(l));
 const lines=ordinary.length?ordinary:source;
 const picks=[];
 for(let line of lines){
   let prefix='';const pos=line.match(/^((?:[a-z]+\\.)+)\\s*/i);if(pos){prefix=pos[1]+' ';line=line.slice(pos[0].length)}
   let depth=0,part='';
   for(let ch of line+'；'){
     if('([（【'.includes(ch))depth++;
     if(')]）】'.includes(ch))depth=Math.max(0,depth-1);
     if(depth===0&&'，,；;、'.includes(ch)){let t=part.trim();if(t&&/[\\u3400-\\u9fff]/.test(t))picks.push({prefix,text:t});part=''}else part+=ch
   }
   if(part.trim()&&/[\\u3400-\\u9fff]/.test(part))picks.push({prefix,text:part.trim()});
 }
 if(!picks.length)return lines[0];
 function matchScore(c){let t=c.text.replace(/[（(].*?[）)]/g,'').trim();return t.length>=2&&String(zh).includes(t)?t.length:0}
 let best=picks[0];for(let c of picks)if(matchScore(c)>matchScore(best))best=c;
 return best.prefix+best.text;
}
let compactLookupContext='';
look=function(w,zh,sentence){currentWord=normWord(w);meaningInput.value='';activeDetails=wordDetails(w);compactLookupContext=zh||'';"""
replace(start,new)
# Latest morphology renderer: keep all forms, place them below the concise meaning.
replace("el.textContent=lines.join('\\n');$('meaning').style.whiteSpace='pre-line';$('meaning').textContent=definition||'新导入文章的词汇尚未收录，可手动补充。';","el.textContent=lines.join('\\n');$('meaning').after(el);$('meaning').style.whiteSpace='pre-line';$('meaning').style.fontWeight='600';$('meaning').textContent=compactWordMeaning(definition,compactLookupContext)||'新导入文章的词汇尚未收录，可手动补充。';")
replace("$('meaning').textContent='已收藏 '+base+'（原文：'+d.w+'）\\n'+m;refreshVocab()","$('meaning').textContent=(compactWordMeaning(m,compactLookupContext)||m)+'\\n已收藏 '+base;refreshVocab()")
p.write_text(s,encoding='utf-8')
print('Patched word lookup layout and concise display, full dictionary retained.')
