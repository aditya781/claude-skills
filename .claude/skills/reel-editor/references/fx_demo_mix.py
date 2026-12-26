import sys; import os; sys.path.insert(0, os.path.expanduser('~/Desktop/personal-projects/claude-skills/.claude/skills/reel-editor/scripts')); from audio import Mix
mx=Mix(16.0); mx.music(os.path.expanduser('~/Desktop/personal-projects/claude-skills/.claude/skills/reel-editor/assets/music/doodle-ref-r2-bed.mp3'),db=-20)
for k,a in enumerate(['typewriter','random_rise','stretch_in','flicker','vhs','font_change','squeeze','terminal']): mx.anim(a,2.5+k,'GRID')
mx.anim('slam',.5); mx.cuts([10.5,13.0]); mx.reveal(10.5); mx.success(11.3); mx.fail(12.2); mx.sfx('pop',[13.0],-30)
mx.save('fxmix.wav'); print('ok',round(mx.loudness_hint(),1))
