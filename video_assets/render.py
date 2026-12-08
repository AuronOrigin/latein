from PIL import Image, ImageDraw, ImageFont
import os, subprocess
from pathlib import Path
import imageio_ffmpeg
root=Path(__file__).resolve().parent
ff=imageio_ffmpeg.get_ffmpeg_exe()
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
scenes=[('egypt',50,'Wissen  ·  Beständigkeit  ·  Struktur',20,48),('ki',30,'Ki  →  Lebensenergie  ·  Fluss  ·  Verbindung',3,27),('brain',30,'Brain Interface  ·  Neural Mapping  ·  Digital Bridge',3,27),('connection',20,'Die Verbindung',3,18),('sunrise',20,'Die Suche geht weiter',5,18)]
for name,duration,text,start,end in scenes:
    img=Image.new('RGBA',(1280,720),(0,0,0,0)); d=ImageDraw.Draw(img)
    size=46 if name=='connection' else 30
    f=ImageFont.truetype(font,size)
    box=d.textbbox((0,0),text,font=f); w=box[2]-box[0]
    y=333 if name=='connection' else 613
    x=(1280-w)//2
    d.text((x+2,y+2),text,font=f,fill=(0,0,0,200),stroke_width=2,stroke_fill=(0,0,0,160))
    d.text((x,y),text,font=f,fill=(255,250,235,245))
    img.save(root/f'{name}_text.png')
    # Slowly drift through each still; fade scene and typography independently.
    frames=duration*24
    filt=(f"[0:v]scale=1600:900:force_original_aspect_ratio=increase,crop=1600:900,"
          f"zoompan=z='1.02+0.10*on/{frames}':x='(iw-iw/zoom)*(1-on/{frames})':y='(ih-ih/zoom)/2':d={frames}:s=1280x720:fps=24,"
          f"fade=t=in:st=0:d=1.3,fade=t=out:st={duration-1.3}:d=1.3[bg];"
          f"[1:v]format=rgba,fade=t=in:st={start}:d=1.5:alpha=1,fade=t=out:st={end-1.5}:d=1.5:alpha=1[txt];"
          f"[bg][txt]overlay=0:0:enable='between(t,{start},{end})':shortest=1,format=yuv420p[v]")
    cmd=[ff,'-y','-loop','1','-i',str(root/f'{name}.png'),'-loop','1','-framerate','24','-i',str(root/f'{name}_text.png'),'-filter_complex',filt,'-map','[v]','-t',str(duration),'-an','-c:v','libx264','-preset','veryfast','-crf','21','-movflags','+faststart',str(root/f'{name}.mp4')]
    subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    print('Finished',name,flush=True)
listing=root/'concat.txt'
listing.write_text(''.join(f"file '{name}.mp4'\n" for name,*_ in scenes))
subprocess.run([ff,'-y','-f','concat','-safe','0','-i',str(listing),'-c','copy','-movflags','+faststart',str(root.parent/'Die_Verbindung.mp4')],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
print('Done',flush=True)
