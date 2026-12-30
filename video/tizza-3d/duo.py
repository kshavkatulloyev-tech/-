from PIL import Image
s=Image.new('RGBA',(1080,960),(12,20,30,255))
for i,f in enumerate(('h.png','o.png')): s.alpha_composite(Image.open(f).resize((540,960)),(i*540,0))
s.crop((0,200,1080,760)).resize((1620,840)).convert('RGB').save('duo.jpg')
