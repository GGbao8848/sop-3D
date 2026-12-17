def design(w,h,portrait):
    canvas=np.zeros((h,w,3),np.float32); canvas[:]=(9,16,24)
    scale=1.08 if portrait else w/1080
    offset=307 if portrait else 74
    shot=im.resize((round(1080*scale),round(1080*scale)),Image.Resampling.LANCZOS)
    xx=(shot.width-w)//2; height=min(h-offset,shot.height)
    raw=np.asarray(shot.crop((xx,0,xx+w,height)),np.float32)
    base=np.clip(raw*.98+np.sqrt(raw/255)*12,0,255)
    y=np.arange(height)[:,None,None]
    # Photographic shading away from the operator, never an illustrated replacement.
    alpha=np.clip(y/(190 if portrait else 143),0,1)**1.55
    canvas[offset:offset+height]=canvas[offset:offset+height]*(1-alpha)+base*alpha
    pixels=Image.fromarray(np.uint8(canvas),'RGB')
    x=77 if portrait else 92
    textA=ImageFont.truetype(font,91 if portrait else 94,index=2)
    textB=ImageFont.truetype(font,139 if portrait else 153,index=2)
    yA=118 if portrait else 71; yB=249 if portrait else 188
    d=ImageDraw.Draw(pixels)
    d.text((x,yA),'Codex',font=textA,fill=color,anchor='lt',stroke_width=2,stroke_fill=(9,16,24))
    d.text((x,yB),'顺着网线',font=textB,fill=yellow,anchor='lt',stroke_width=2,stroke_fill=(9,16,24))
    step=round(d.textlength('顺着网线',font=textB))
    d.text((x+step,yB),'干活',font=textB,fill=color,anchor='lt',stroke_width=2,stroke_fill=(9,16,24))
    assert d.textbbox((x,yB),'顺着网线干活',font=textB,anchor='lt')[2]<w-50
    return pixels
