# Demo of every fx.py effect (renders a 16 s test reel). Needs photos/desk.jpg next to it; pair with fx_demo_mix.py.
import sys; import os; sys.path.insert(0, os.path.expanduser('~/Desktop/personal-projects/claude-skills/.claude/skills/reel-editor/scripts'))
from kit import *; from fx import *
TOT=16.0
BGI=cover(rd('photos/desk.jpg')); BGG=grade(BGI,(150,90,255),.25)
ANIMS=['typewriter','random_rise','stretch_in','flicker','vhs','font_change','squeeze','terminal']
def frame(i):
    t=i/FPS
    if t<2.5:
        im=to_im(BGG); c=keyword_caption('ye drawing maine','DOODLE',t,'se banayi 😳'.replace(' 😳',''),'yellow'); put(im,c,540,LAYOUT['caption_y'])
        im=transition('letterbox_open',im,t/.5) if t<.5 else im
    elif t<10.5:
        k=int((t-2.5)); q=(t-2.5)%1; im=to_im(bw(BGI)*0+np.uint8(25)); 
        put(im,animate(ANIMS[k],'GRID',q,190),540,800); put(im,pill(ANIMS[k]),540,1200)
    elif t<13:
        q=t-10.5; im=to_im(BGG); put(im,counter(0,1200,q,suffix='+'),540,600)
        c,dy=slide_up(glass_card(620,220,highlighter('Proportions sahi',q),bg=im,pos=(230,900)),q-.3); im.alpha_composite(c,(210,880+dy))
        label_arrow(im,'Eyes yahan',(540,1350),(300,1300),q-.6); im.alpha_composite(progress_dashes(5,1+int(q*2)))
    else:
        q=t-13; im=to_im(BGG); put(im,comment_cta('GRID'),540,700); s,dy=sticker('🔥',q); put(im,s,540,950+dy)
    for tc,kind in [(10.5,'pixel_blocks'),(13,'light_sweep'),(6.5,'gradient_flash'),(8.5,'invert')]:
        if abs(t-tc)<.12: im=transition(kind,im,(t-tc+.12)/.24)
    return im.convert('RGB')
