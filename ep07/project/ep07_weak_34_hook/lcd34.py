"""Calm laptop-only smart re-typesetting; physical device mattes from EP07 rig."""
from __future__ import annotations
from functools import lru_cache
import numpy as np
def install(p,dev):
    original_ui=dev.ui
    @lru_cache(160)
    def ui(which,mode,step,lit=True):
        if which!='l':return original_ui(which,mode,step,lit)
        bg=p.rgb('ebeae6' if lit else '929897')
        ink=p.rgb('222825' if lit else '455150')
        slate=p.rgb('656965' if lit else '657272')
        rail=p.rgb('d5d6cf' if lit else '8b9591')
        src=np.full((548,958,3),bg,np.uint8)
        def txt(v,x,y,z,c=ink,b=False):
            p.text(src,v,x,y,z,c,'l',b)
        txt('Codex',27,28,22,ink,True)
        p.line(src,(26,50),(453,50),rail,.6)
        user,text,attach={
            'draft':(True,'灯亮了，这颗为什么没记？',True),
            'ask':(True,'先找出这颗为什么没记。',True),
            'diag':(False,'先分清是点位，还是没认到灯。',False),
            'dispatch':(True,'我开远程，你去端侧查。',False),
            'attach':(True,'用这 8 段录像，对比新旧规则。',True),
            'monitor':(False,'在端侧跑同一批录像。',False),
            'sync':(False,'代码已推送。',False),
            'next':(False,'下班次再开新版复测。',False),
        }[mode]
        if user:
            chip=p.rgb('dddeda' if lit else '899391')
            p.rr(src,62,77,387,111 if attach else 74,15,chip)
            txt(text,83,114,24)
            if attach:
                p.rr(src,84,147,12,13,1,rail)
                p.line(src,(85,155),(89,151),slate,.6)
                p.line(src,(89,151),(94,155),slate,.6)
                txt('录像附件',106,153,16,slate)
        else:
            # AI prose left aligned, no second competing panel/bubble.
            txt(text,30,119,25)
        if mode=='dispatch':
            txt('已发送' if step else '待发送',378,168,14,slate)
        return src
    dev.ui=ui
