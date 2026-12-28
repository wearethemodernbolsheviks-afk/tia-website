import sys,more; from look import *; from PIL import Image
def sheet(lines,out,sz=92,wt=400,m=0,w=1700):
    im=Image.new('L',(w*2,int(len(lines)*sz*1.5*2)),12)
    for i,t in enumerate(lines): draw(im,t,20,(i+.95)*sz*1.5,sz,wt,m,G=more.G)
    im.resize((w,im.height//2),Image.LANCZOS).save(out)
L=['.,:;…·•!?¡¿\'"‘’“”„«»‹›-–—()[]{}/|\\','+−±=≠≈×÷~<>≤≥^*#%‰&@$¢€£¥₽§¶†‡°','¹²³⁴½¼¾ªº©®™№→←↑↓↗↙■●▶✓ßẞæœøØÆŒðþÞđłŋ','àáâãäåçèéêëìíîïñòóôõöùúûüýÿĀăąČčďěğģķľņňőřşșťůžŐŮŻȘ','абвгґдеёєжзиіїйклмнопрстуфхцчшщъыьэюя','АБВГҐДЕЁЄЖЗИІЇЙКЛМНОПРСТУФ','ХЦЧШЩЪЫЬЭЮЯЂЉЊЋЏђљњћџ','αβγδεζηθικλμνξοπρσςτυφχψωάίΐ','ΓΔΘΛΞΣΦΨΩ Призрак бродит по Европе']
sheet(L,'/tmp/s1.png',76); sheet(L,'/tmp/s2.png',62,800); sheet([L[i] for i in(0,1,2,4,5,6,7)],'/tmp/s3.png',52,400,1,1500)
