#!/usr/bin/env python3
"""Rebuild the published episode's edit as a still-based review MP4."""
import argparse
from array import array
import json
import math
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import wave

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

HERE = Path(__file__).resolve().parent

def validate(data):
    fmt = data["format"]
    cursor = 0
    keys = set(data["assets"])
    if fmt["fps"] != 30 or fmt["width"] != fmt["height"]:
        raise ValueError("This preview expects a square 30 fps timeline.")
    for part in data["segments"]:
        start, end = part["start"], part["end"]
        if start != cursor or end <= start or part["asset"] not in keys:
            raise ValueError(f"Broken edit or missing asset at frame {start}")
        if part["kind"] not in {"look", "cards", "chat", "prompt", "box"}:
            raise ValueError(f"Invalid kind at frame {start}")
        if set(part.get("cards", ())) - keys:
            raise ValueError(f"Invalid card at frame {start}")
        for msg in part.get("messages", ()):
            if not 0 <= round(msg.get("offset", 0) * 30) < end - start:
                raise ValueError(f"Message offset out of bounds at frame {start}")
            if any(f.get("image") not in keys for f in msg.get("files", ()) if f.get("image")):
                raise ValueError(f"Missing attachment thumbnail asset at frame {start}")
        cursor = end
    if cursor != fmt["frames"]:
        raise ValueError("Timeline and declared frame count do not match.")
    if any(not 0 <= c["frame"] < cursor for c in data["audio"]["cues"]):
        raise ValueError("Sound cue outside timeline.")

class Art:
    def __init__(self, data, asset_root, font_path):
        self.src = {}
        self.fonts = {}
        self.font_path = font_path
        for key, name in data["assets"].items():
            with Image.open(asset_root / name) as im:
                self.src[key] = im.convert("RGB")
    def font(self, size):
        if size not in self.fonts:
            self.fonts[size] = ImageFont.truetype(str(self.font_path), size)
        return self.fonts[size]
    def frame(self, part, active):
        base = ImageOps.fit(self.src[part["asset"]], (540,540), Image.Resampling.LANCZOS)
        kind = part["kind"]
        if kind == "chat":
            base = Image.blend(base.filter(ImageFilter.GaussianBlur(8)),
                               Image.new("RGB", (540,540), "#102027"), .32)
        d = ImageDraw.Draw(base)
        def label(x,y,value,fill="#ffffff",size=16):
            d.text((x,y), value, font=self.font(size), fill=fill, stroke_width=1,
                   stroke_fill="#152129" if fill == "#ffffff" else fill)
        def chip(x,y,value):
            w = math.ceil(d.textlength(value,font=self.font(15))) + 20
            d.rounded_rectangle((x,y,x+w,y+26),radius=6,fill="#17343e")
            label(x+10,y+3,value,size=15)
        chip(12,12,"模拟画面 · 剪辑预览")
        if kind in {"look","cards","box"} and part.get("label"):
            chip(20,82,part["label"])
        if kind == "chat":
            for i,msg in enumerate(part["messages"][:active]):
                y=150+i*105
                mine=msg["who"]=="小宋"
                x=108 if mine else 30
                label(x,y-24,msg["who"],size=13)
                cards=msg.get("files",[])
                d.rounded_rectangle((x,y,x+402,y+(88 if cards else 44)),radius=12,
                                    fill="#17434a" if mine else "#edf3ef")
                label(x+13,y+10,msg["text"],"#ffffff" if mine else "#10242b",17)
                for j,item in enumerate(cards):
                    xx=x+12+j*184
                    d.rounded_rectangle((xx,y+40,xx+174,y+76),radius=6,fill="#22434b" if mine else "#234049")
                    key=item.get("image")
                    if key:
                        thumb=ImageOps.fit(self.src[key], (36,26))
                        base.paste(thumb,(xx+5,y+45))
                    label(xx+(47 if key else 9),y+47,item["name"],size=12)
        if kind == "cards":
            cards=part["cards"]
            w,h=(208,128) if len(cards)==2 else (152,102)
            for i,key in enumerate(cards):
                x=(540-(w*len(cards)+12*(len(cards)-1)))//2+i*(w+12)
                y=(540-h)//2
                base.paste(ImageOps.fit(self.src[key],(w,h)),(x,y))
                removed=i in part.get("removed",[])
                d.rectangle((x,y,x+w,y+h),outline="#ff7878" if removed else "#bce9dc",width=2)
                if removed:
                    d.line((x+6,y+7,x+w-7,y+h-7),fill="#ff7878",width=4)
                    d.line((x+6,y+h-7,x+w-7,y+7),fill="#ff7878",width=4)
        if kind == "prompt":
            chip(30,88,part["label"])
            d.rounded_rectangle((30,122,429,170),radius=8,fill="#ecf2ef")
            label(44,134,part["prompt"],"#152b31",18)
        if kind == "box":
            # Approximate UI marker, not a model prediction. Adjust with a new source view.
            d.rectangle((125,161,408,424),outline="#86ebc9",width=3)
        return base

def wave_cues(path, data):
    rate = 22050
    fps = data["format"]["fps"]
    n = math.ceil(data["format"]["frames"] * rate / fps)
    track = array("h", [0]) * n
    tones = {"type":(1100,.035,950), "send":(705,.12,3000), "reply":(855,.115,2500),
             "remove":(355,.09,2200), "box":(960,.10,2500)}
    for cue in data["audio"]["cues"]:
        hz,span,amp = tones[cue["type"]]
        offset = round(cue["frame"]*rate/fps)
        for i in range(min(round(span*rate), n-offset)):
            ramp=min(1,i/(rate*.006))
            value=round(amp*ramp*math.exp(-5*i/(span*rate))*math.sin(2*math.pi*hz*i/rate))
            track[offset+i]=max(-32768,min(32767,track[offset+i]+value))
    if sys.byteorder != "little":
        track.byteswap()
    with wave.open(str(path),"wb") as f:
        f.setparams((1,2,rate,0,"NONE","not compressed"))
        f.writeframes(track.tobytes())

def run(args):
    data = json.loads(args.timeline.read_text(encoding="utf-8"))
    validate(data)
    if args.check:
        print(f"{len(data['segments'])} segments; {data['format']['frames']} frames")
        return
    if not args.font.exists():
        raise SystemExit("Provide a Noto Sans CJK font via --font.")
    root = args.assets or (args.timeline.parent / data["asset_root"])
    art = Art(data, root, args.font.resolve())
    fps = data["format"]["fps"]
    count = data["format"]["frames"]
    runtime = count / fps
    for src in (args.voice,args.music):
        if src and not src.is_file():
            raise SystemExit(f"Missing local audio input: {src}")
    if args.output.resolve() in [p.resolve() for p in (args.voice,args.music) if p]:
        raise SystemExit("Output cannot overwrite an audio source.")
    with tempfile.TemporaryDirectory(prefix="ep05-preview-") as scratch:
        temp=Path(scratch)
        plan=["ffconcat version 1.0"]
        i=0
        for part in data["segments"]:
            points=[(part["start"],0)]
            if part["kind"]=="chat":
                points=[(part["start"]+round(m.get("offset",0)*fps),j+1)
                        for j,m in enumerate(part["messages"])]
                if points[0][0] > part["start"]:
                    points.insert(0,(part["start"],0))
            points.append((part["end"],0))
            for (first,active),(next_frame,_) in zip(points,points[1:]):
                if next_frame <= first:
                    continue
                name=f"shot-{i:03d}.png"
                art.frame(part,active).save(temp/name)
                plan.extend([f"file '{name}'",f"option framerate {fps}",f"duration {(next_frame-first)/fps:.9f}"])
                i+=1
        plan.extend([f"file '{name}'",f"option framerate {fps}"])
        (temp/"cuts.ffconcat").write_text("\n".join(plan)+"\n",encoding="utf-8")
        shutil.copyfile(args.captions,temp/"captions.srt")
        wave_cues(temp/"cues.wav",data)
        cmd=["ffmpeg","-hide_banner","-loglevel","error","-n","-filter_complex_threads","1",
             "-f","concat","-safe","0","-i","cuts.ffconcat","-i","cues.wav"]
        audio=["[1:a]aresample=48000[fx]"]
        mix=["[fx]"]
        for option,tag,volume in [(args.voice,"voice",1),(args.music,"music",.12)]:
            if option:
                cmd+=["-i",str(option.resolve())]
                audio.append(f"[{len(mix)+1}:a]aresample=48000,volume={volume}[{tag}]")
                mix.append(f"[{tag}]")
        vf=(f"[0:v]fps={fps},scale={args.size}:{args.size}:flags=lanczos,"
            "subtitles=captions.srt:force_style='FontName=Noto Sans CJK SC,FontSize=16,MarginV=20,Outline=2'[v]")
        af="".join(mix)+f"amix=inputs={len(mix)}:duration=first:normalize=0,alimiter=limit=0.94:level=false,apad[a]"
        cmd += ["-filter_complex",";".join([vf,*audio,af]),"-map","[v]","-map","[a]",
                "-c:v","libx264","-preset","fast","-threads","2","-crf",str(args.crf),
                "-pix_fmt","yuv420p","-c:a","aac","-b:a","128k","-frames:v",str(count),
                "-t",f"{runtime:.9f}","-movflags","+faststart",str(args.output.resolve())]
        subprocess.run(cmd,cwd=temp,check=True)

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--timeline",type=Path,default=HERE/"timeline.json")
    p.add_argument("--captions",type=Path,default=HERE/"captions.srt")
    p.add_argument("--assets",type=Path,help="Override the synthetic image directory")
    p.add_argument("--font",type=Path,default=Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"))
    p.add_argument("--voice",type=Path,help="Optional aligned local narration")
    p.add_argument("--music",type=Path,help="Optional licensed local audio bed")
    p.add_argument("--output",type=Path,default=Path("ep05-preview.mp4"))
    p.add_argument("--size",type=int,choices=(540,1080),default=540)
    p.add_argument("--crf",type=int,default=20)
    p.add_argument("--check",action="store_true",help="Validate the editable timeline, without rendering")
    run(p.parse_args())

if __name__=="__main__":
    main()
