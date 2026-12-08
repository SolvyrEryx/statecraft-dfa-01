"""Original, deterministic DFA animation. No stock video or downloaded project.

Build: python make_video.py plan
       powershell -File narrate.ps1
       python make_video.py render
"""
from __future__ import annotations

import itertools
import json
import math
from pathlib import Path
import subprocess
import sys
import wave

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'output'
VOICE = ROOT / 'voice'
W, H, FPS = 1920, 1080, 30
BG, INK, MUTED, LINE = '#f6f5f0', '#242c38', '#687281', '#d6dce1'
ACCENT, GREEN, RED, ORANGE = '#326c90', '#17774c', '#b44045', '#bc6c24'
TRANSITIONS = {'q0': {'0': 'q1', '1': 'q0'}, 'q1': {'0': 'q1', '1': 'q2'}, 'q2': {'0': 'q1', '1': 'q0'}}
POS = {'q0': (420, 438), 'q1': (960, 438), 'q2': (1500, 438)}


def trace(word):
    if any(c not in '01' for c in word):
        raise ValueError('Alphabet is {0, 1}.')
    current = 'q0'
    steps = []
    for i, symbol in enumerate(word):
        target = TRANSITIONS[current][symbol]
        steps.append({'index': i, 'symbol': symbol, 'from': current, 'to': target})
        current = target
    return steps, current == 'q2'


def validate():
    tested = 0
    for length in range(12):
        for chars in itertools.product('01', repeat=length):
            word = ''.join(chars)
            steps, accepted = trace(word)
            assert accepted == word.endswith('01'), word
            assert len(steps) == len(word)
            tested += 1
    assert trace('1101')[1] and not trace('010')[1]
    assert len(TRANSITIONS) == 3
    assert all(set(row) == {'0', '1'} for row in TRANSITIONS.values())
    return tested


def build_plan():
    scenes = []
    def add(kind, title, narration, seconds, **extra):
        scenes.append({'kind': kind, 'title': title, 'narration': narration, 'minimum_seconds': seconds, **extra})
    add('intro', 'How does a machine recognise a pattern?',
        'How does a machine recognise a pattern? In this animation, we will build a deterministic finite automaton, or D F A, for binary strings that end with zero one.', 12)
    add('language', 'The language: strings ending in 01',
        'Our alphabet contains zero and one. A string is accepted exactly when its last two symbols are zero followed by one. Zero one and one one zero one are accepted. Zero one zero and the empty string are rejected.', 16)
    add('state', 'Three states. One remembered suffix.',
        'We use three states. Q zero is the start state: there is no useful suffix. Q one means the processed prefix ends in zero. Q two means it ends in zero one. Only Q two is accepting, shown by a double circle.', 19)
    add('table', 'One transition for every state and symbol',
        'This transition table completely defines the D F A. Each state has exactly one next state for zero and one. From Q two, a zero goes to Q one, and a one returns to Q zero. Acceptance is checked only after the entire string is consumed.', 19)
    for word, expected in [('1101', True), ('010', False)]:
        steps, accepted = trace(word)
        assert expected == accepted
        spaced = ' '.join('zero' if c == '0' else 'one' for c in word)
        add('run_start', 'An accepted example' if accepted else 'A rejected example',
            f'Now process {spaced}. We begin in Q zero, before consuming any input.', 7, word=word, consumed=0, current='q0')
        for i, step in enumerate(steps):
            names = {'q0': 'Q zero', 'q1': 'Q one', 'q2': 'Q two'}
            symbol = 'zero' if step['symbol'] == '0' else 'one'
            same = step['from'] == step['to']
            narration = f"Read {symbol}. Follow the highlighted transition from {names[step['from']]} to {names[step['to']]}. "
            if same:
                narration += 'This is a self loop.'
            elif word == '010' and i == 1:
                narration += 'The current prefix ends in zero one, but one symbol is still unread. Do not accept yet.'
            elif word == '010' and i == 2:
                narration += 'The final zero moves us out of the accepting state.'
            else:
                narration += 'Advance the input pointer by one symbol.'
            add('step', f"Read {step['symbol']}  /  step {i+1} of {len(word)}", narration, 6.5,
                word=word, consumed=i, current=step['from'], step=step)
        final = steps[-1]['to']
        add('result', 'ACCEPTED' if accepted else 'REJECTED',
            f"All input is consumed. The final state is {names[final]}. " +
            ('It is an accepting state, and the string ends in zero one. Accepted.' if accepted else 'It is not an accepting state. The string ends in one zero, so it is rejected.'),
            9, word=word, consumed=len(word), current=final, accepted=accepted,
            sequence=['q0']+[step['to'] for step in steps])
    add('tests', 'Small cases matter, too.',
        'Check the boundary cases. The empty string, zero, and one are rejected because none ends in zero one. Zero one, zero zero one, and one zero one are accepted. Reaching Q two early is not enough: the machine must finish there.', 17)
    add('ending', 'The last state tells the story.',
        'The D F A consumes one symbol per step. The highlighted arrow shows the transition, and the input pointer shows progress. After the final symbol, accept exactly when the current state is Q two. That is how this machine recognises every binary string ending in zero one.', 19)
    ROOT.mkdir(exist_ok=True)
    VOICE.mkdir(exist_ok=True)
    OUT.mkdir(exist_ok=True)
    for i, scene in enumerate(scenes):
        scene['id'] = f'{i:02}'
    (ROOT/'plan.json').write_text(json.dumps(scenes,indent=2),encoding='utf-8')
    print(f'Created {len(scenes)} original scenes. DFA checked on {validate()} binary strings.')


FONTS = {}
def font(size, bold=False, serif=False):
    key=(size,bold,serif)
    if key not in FONTS:
        path=Path('C:/Windows/Fonts')/('georgia.ttf' if serif else 'segoeuib.ttf' if bold else 'segoeui.ttf')
        FONTS[key]=ImageFont.truetype(str(path),size)
    return FONTS[key]


def text(d, xy, value, size=28, fill=INK, bold=False, anchor=None, serif=False):
    d.text(xy,str(value),font=font(size,bold,serif),fill=fill,anchor=anchor)


def rounded(d,box,fill,outline=None,width=1,r=15):
    d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)


def base(index,total,label='ANIMATED AUTOMATA / DFA'):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    text(d,(84,43),label,19,ACCENT,bold=True)
    text(d,(1836,43),'RAHUL J  ·  1CR24AD092',19,MUTED,anchor='ra')
    d.line((84,87,1836,87),fill=LINE,width=2)
    d.line((84,1010,1836,1010),fill=LINE,width=2)
    text(d,(84,1031),'ORIGINAL ANIMATION  /  BINARY STRINGS ENDING IN 01',16,MUTED)
    text(d,(1836,1031),f'{index+1:02} / {total:02}',16,MUTED,anchor='ra')
    return im


def cubic(a,b,c,e,n=100):
    pts=[]
    for i in range(n+1):
        t=i/n;u=1-t
        pts.append((a[0]*u**3+3*b[0]*t*u*u+3*c[0]*t*t*u+e[0]*t**3,
                    a[1]*u**3+3*b[1]*t*u*u+3*c[1]*t*t*u+e[1]*t**3))
    return pts


PATHS={
 ('q0','0'): [(512,438),(868,438)],
 ('q1','1'): [(1052,438),(1408,438)],
 ('q0','1'): cubic((373,357),(285,171),(555,171),(467,357)),
 ('q1','0'): cubic((913,357),(825,171),(1095,171),(1007,357)),
 ('q2','0'): cubic((1454,357),(1360,210),(1110,210),(1006,357)),
 ('q2','1'): cubic((1455,517),(1240,735),(680,735),(465,517)),
}
LABELS={('q0','0'):(690,409),('q1','1'):(1230,409),('q0','1'):(420,230),
        ('q1','0'):(960,230),('q2','0'):(1230,251),('q2','1'):(960,675)}


def arrow(d, pts, color, width=4):
    d.line(pts,fill=color,width=width,joint='curve')
    x,y=pts[-1];px,py=pts[-2];angle=math.atan2(y-py,x-px)
    size=17
    d.polygon([(x,y),(x-size*math.cos(angle-.48),y-size*math.sin(angle-.48)),
               (x-size*math.cos(angle+.48),y-size*math.sin(angle+.48))],fill=color)


def graph(d,current=None,edge=None,progress=0,arrival=False):
    for key,pts in PATHS.items():
        arrow(d,pts,ORANGE if key==edge else '#aab2bc',7 if key==edge else 4)
        x,y=LABELS[key]
        rounded(d,(x-25,y-23,x+25,y+23),BG)
        text(d,(x,y-1),key[1],32,ORANGE if key==edge else MUTED,bold=True,anchor='mm')
    arrow(d,[(200,438),(322,438)],INK,4)
    text(d,(217,406),'start',22,MUTED)
    for state,(x,y) in POS.items():
        active=state==current
        if active:d.ellipse((x-109,y-109,x+109,y+109),fill='#dbece3',outline='#a2cfb7',width=2)
        d.ellipse((x-90,y-90,x+90,y+90),fill=GREEN if active else '#fffefa',outline=GREEN if active else INK,width=5)
        if state=='q2':d.ellipse((x-77,y-77,x+77,y+77),outline='#ffffff' if active else INK,width=3)
        text(d,(x,y-3),state,48,'#ffffff' if active else INK,bold=True,anchor='mm')
    if edge and progress<1:
        pts=PATHS[edge];lengths=[0]
        for a,b in zip(pts,pts[1:]):lengths.append(lengths[-1]+math.dist(a,b))
        target=progress*lengths[-1]
        for i in range(1,len(pts)):
            if lengths[i]>=target:
                f=(target-lengths[i-1])/(lengths[i]-lengths[i-1] or 1)
                x=pts[i-1][0]+(pts[i][0]-pts[i-1][0])*f;y=pts[i-1][1]+(pts[i][1]-pts[i-1][1])*f
                d.ellipse((x-13,y-13,x+13,y+13),fill=ORANGE,outline='#ffffff',width=3)
                break


def ribbon(d,word,consumed,reading=False):
    text(d,(125,786),'INPUT',18,MUTED,bold=True)
    start=350;box=95
    for i,ch in enumerate(word):
        x=start+i*115
        fill='#dbece3' if i<consumed else '#fffefa'
        outline=GREEN if i<consumed else LINE
        if reading and i==consumed:fill='#f6e5d0';outline=ORANGE
        rounded(d,(x,761,x+box,850),fill,outline,3)
        text(d,(x+box/2,805),ch,43,INK,bold=True,anchor='mm')
        if reading and i==consumed:
            d.polygon([(x+37,743),(x+58,743),(x+47,755)],fill=ORANGE)
    text(d,(125,877),f'Consumed: {consumed} / {len(word)}',24,MUTED)
    text(d,(start,877),'Orange = reading    ·    Green = consumed',22,MUTED)


def fit_lines(d,value,x,y,max_width,size=28,fill=INK,lineheight=1.45):
    words=value.split();lines=[];line=''
    for word in words:
        attempt=(line+' '+word).strip()
        if d.textlength(attempt,font=font(size))>max_width and line:
            lines.append(line);line=word
        else:line=attempt
    if line:lines.append(line)
    for i,line in enumerate(lines):text(d,(x,y+i*size*lineheight),line,size,fill)


def make_static(scene,index,total):
    im=base(index,total);d=ImageDraw.Draw(im);kind=scene['kind']
    text(d,(84,119),scene['title'],48,INK,serif=True)
    if kind in {'run_start','step','result'}:
        graph(d,current=scene['current'])
        ribbon(d,scene['word'],scene['consumed'])
    elif kind=='intro':
        text(d,(110,257),'From an input string',65,INK,serif=True)
        text(d,(110,344),'to a clear decision.',65,INK,serif=True)
        text(d,(115,477),'Deterministic Finite Automaton',31,ACCENT,bold=True)
        text(d,(115,535),'One symbol. One transition. One current state.',29,MUTED)
        for i,ch in enumerate('1101'):
            x=112+i*120;rounded(d,(x,650,x+94,749),'#fffefa',LINE,2);text(d,(x+47,696),ch,45,INK,bold=True,anchor='mm')
        arrow(d,[(640,697),(833,697)],ACCENT,5)
        rounded(d,(868,650,1215,749),'#dbece3');text(d,(1041,696),'ACCEPTED',37,GREEN,bold=True,anchor='mm')
        text(d,(115,876),'Individual animated simulation · 1CR24AD092',24,MUTED)
    elif kind=='language':
        rounded(d,(115,245,1805,392),'#eeeae1')
        text(d,(155,275),'L = { w in {0,1}*  |  w ends with 01 }',48,INK)
        text(d,(155,344),'Σ = {0, 1}     ·     * includes the empty string ε',25,MUTED)
        for x,title,items,color in [(150,'ACCEPT',['01','1101','001'],GREEN),(1000,'REJECT',['010','111','ε'],RED)]:
            text(d,(x,476),title,24,color,bold=True)
            for i,item in enumerate(items):text(d,(x,535+i*85),item,47,INK,bold=True)
        text(d,(150,901),'The final two symbols decide membership.',31,ACCENT)
    elif kind=='state':
        graph(d)
        labels=[('q0','No useful suffix','Start state'),('q1','Ends in 0','A possible start of 01'),('q2','Ends in 01','Only accepting state')]
        for state,title,note in labels:
            x=POS[state][0];text(d,(x,776),title,31,INK,bold=True,anchor='mm');text(d,(x,827),note,24,MUTED,anchor='mm')
        text(d,(960,938),'Each state describes the prefix read so far.',28,ACCENT,anchor='mm')
    elif kind=='table':
        rows=[('Current state','Read 0','Read 1'),('→ q0','q1','q0'),('q1','q1','q2'),('* q2','q1','q0')]
        for i,row in enumerate(rows):
            y=255+i*112;rounded(d,(120,y,1120,y+95),'#eae5da' if i==0 else '#fffefa',LINE,1)
            for x,value in zip([160,610,875],row):text(d,(x,y+28),value,30,INK,bold=i==0)
        text(d,(1240,281),'DFA definition',32,ACCENT,bold=True)
        for i,line in enumerate(['Q = {q0, q1, q2}','Σ = {0, 1}','Start state = q0','F = {q2}']):text(d,(1240,355+i*80),line,30,INK)
        text(d,(140,795),'→  start state       *  accepting state',27,MUTED)
        fit_lines(d,'There is exactly one transition for each state-symbol pair. No ε-transitions are used.',140,864,1620,30,ACCENT)
    elif kind=='tests':
        rows=[('Input','Final state','Decision'),('ε','q0','REJECT'),('0','q1','REJECT'),('1','q0','REJECT'),('01','q2','ACCEPT'),('001','q2','ACCEPT'),('101','q2','ACCEPT')]
        for i,row in enumerate(rows):
            y=225+i*88;rounded(d,(140,y,1780,y+73),'#eae5da' if i==0 else '#fffefa',LINE)
            for x,value in zip([200,810,1350],row):text(d,(x,y+19),value,30,GREEN if value=='ACCEPT' else RED if value=='REJECT' else INK,bold=i==0)
        text(d,(160,899),'ε consumes no symbols: the machine stays in q0 and rejects.',27,MUTED)
    else:
        text(d,(130,265),'Read  /  Transition  /  Consume  /  Repeat',51,INK,serif=True)
        points=['Highlight the current state.','Follow the arrow for the next input symbol.','Move the pointer forward by one position.','After all input: accept if and only if the state is q2.']
        for i,line in enumerate(points):
            text(d,(140,399+i*95),f'0{i+1}',24,ACCENT,bold=True);text(d,(220,390+i*95),line,31,INK)
        rounded(d,(130,843,1790,950),'#dbece3');text(d,(960,895),'Binary strings ending in 01 — recognised.',38,GREEN,bold=True,anchor='mm')
    return im


def frame(scene,static,t,duration):
    kind=scene['kind']
    if kind not in {'step','result'}:return static
    im=static.copy();d=ImageDraw.Draw(im)
    if kind=='step':
        step=scene['step']
        # Hold the arrow until narration has explained the reading action.
        travel=min(1,max(0,(t-1.1)/2.8));smooth=travel*travel*(3-2*travel)
        state=step['to'] if travel>=1 else step['from']
        # Redraw the clean graph area rather than accumulating motion trails.
        d.rectangle((180,195,1620,737),fill=BG)
        graph(d,state,(step['from'],step['symbol']),smooth)
        d.rectangle((100,740,1800,925),fill=BG)
        consumed=scene['consumed']+(1 if travel>=1 else 0)
        ribbon(d,scene['word'],consumed,reading=travel<1)
        text(d,(1450,795),f"δ({step['from']}, {step['symbol']}) = {step['to']}",32,ORANGE,bold=True)
        text(d,(1450,856),'Current state: '+state,25,GREEN,bold=True)
        if scene['word']=='010' and scene['consumed']==1:
            text(d,(960,950),'One symbol remains. Acceptance is not decided yet.',28,ACCENT,anchor='mm')
    else:
        color=GREEN if scene['accepted'] else RED
        text(d,(960,950),' → '.join(scene['sequence']),30,color,bold=True,anchor='mm')
        text(d,(1450,795),'ACCEPT' if scene['accepted'] else 'REJECT',36,color,bold=True)
        text(d,(1450,852),'All input consumed',23,MUTED)
    return im


def render():
    count=validate();scenes=json.loads((ROOT/'plan.json').read_text(encoding='utf-8'))
    timeline=[];samples=[];clips=[]
    OUT.mkdir(exist_ok=True)
    for i,scene in enumerate(scenes):
        wav=VOICE/(scene['id']+'.wav')
        with wave.open(str(wav),'rb') as voice:
            audio_duration=voice.getnframes()/voice.getframerate()
        duration=math.ceil(max(scene['minimum_seconds'],audio_duration+1.0)*FPS)/FPS
        scene['duration']=duration
        timeline.append({'scene':i+1,'title':scene['title'],'duration':duration,'voice_seconds':audio_duration})
        static=make_static(scene,i,len(scenes))
        static.save(OUT/f'preview_{i:02}.png')
        clip=OUT/f'clip_{i:02}.mp4';clips.append(clip)
        cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24',
             '-video_size',f'{W}x{H}','-framerate',str(FPS),'-i','pipe:0','-i',str(wav),'-map','0:v:0','-map','1:a:0',
             '-af','apad','-t',str(duration),'-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p',
             '-c:a','aac','-b:a','192k','-ar','48000','-ac','2','-movflags','+faststart',str(clip)]
        p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        try:
            if scene['kind'] not in {'step','result'}:
                pixels=static.tobytes()
                for j in range(round(duration*FPS)):p.stdin.write(pixels)
            else:
                for j in range(round(duration*FPS)):
                    p.stdin.write(frame(scene,static,j/FPS,duration).tobytes())
        finally:
            p.stdin.close()
        if p.wait():raise RuntimeError('FFmpeg failed: '+scene['id'])
        print(f"Rendered {i+1}/{len(scenes)} · {scene['title']} · {duration:.1f}s",flush=True)
        if scene['kind']=='step':
            frame(scene,static,2.7,duration).save(OUT/f'motion_{i:02}.png')
    listing=OUT/'concat.txt'
    listing.write_text('\n'.join("file '"+str(p).replace('\\','/')+"'" for p in clips),encoding='utf-8')
    final=OUT/'Rahul_J_1CR24AD092_DFA_Animation.mp4'
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','concat','-safe','0','-i',str(listing),'-c','copy','-movflags','+faststart',str(final)],check=True)
    total=sum(s['duration'] for s in scenes)
    (OUT/'verification.json').write_text(json.dumps({'exhaustive_binary_tests':count,'max_tested_length':11,'resolution':[W,H],
        'fps':FPS,'duration_seconds':total,'narration':'Local computer-generated Microsoft Zira voice','scenes':timeline},indent=2),encoding='utf-8')
    # Contact sheet of selected actual rendered scenes (motion frames included).
    chosen=[0,1,2,3,5,8,9,12,13,14,15,16]
    chosen=[i for i in chosen if i<len(scenes)]
    sheet=Image.new('RGB',(1280,math.ceil(len(chosen)/2)*390),'#e4e3de');sd=ImageDraw.Draw(sheet)
    for j,i in enumerate(chosen):
        pic=frame(scenes[i],make_static(scenes[i],i,len(scenes)),2.7,scenes[i]['duration'])
        pic.thumbnail((620,349));x=10+(j%2)*640;y=10+(j//2)*390;sheet.paste(pic,(x,y));sd.text((x,y+351),f'Scene {i+1}: '+scenes[i]['title'],font=font(16),fill=INK)
    sheet.save(OUT/'contact-sheet.jpg')
    print('FINAL:',final,'seconds:',total,flush=True)


if __name__=='__main__':
    build_plan() if len(sys.argv)>1 and sys.argv[1]=='plan' else render()
