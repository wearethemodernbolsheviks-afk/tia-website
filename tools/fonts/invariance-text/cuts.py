"""plain files for programs that can't use the variable one, and small web files"""
import os,subprocess,sys; from fontTools.ttLib import TTFont; from fontTools.varLib import instancer; from fontTools.ttLib.removeOverlaps import removeOverlaps
os.makedirs('out/static',exist_ok=True); os.makedirs('out/web',exist_ok=True); V='out/InvarianceText-Variable.ttf'
def cut(fam,style,w,m,s):
    f=instancer.instantiateVariableFont(TTFont(V),{'wght':w,'MONO':m,'slnt':s}); removeOverlaps(f,ignoreErrors=True)
    if 'STAT' in f: del f['STAT']
    nm=f['name']; rb=style in('Regular','Bold','Italic','Bold Italic'); fam1=fam if rb else fam+' '+style; st=style if rb else 'Regular'
    for i in list(nm.names):
        if i.nameID in(16,17,21,22,25) or i.nameID>25: nm.names.remove(i)
    for k,v in((1,fam1),(2,st),(3,fam+' '+style+' 1.0'),(4,fam+' '+style),(6,fam.replace(' ','')+'-'+style.replace(' ','')),(16,fam),(17,style)): nm.setName(v,k,3,1,0x409); nm.setName(v,k,1,0,0)
    o=f['OS/2']; o.usWeightClass=w; o.fsSelection=0x80|(0x20 if 'Bold' ==style.split()[0] else 0)|(1 if s else 0)|(0x40 if style=='Regular' or not rb else 0); f['head'].macStyle=(1 if style.startswith('Bold') else 0)|(2 if s else 0); f['post'].italicAngle=s
    if m: f['post'].isFixedPitch=1; o.panose.bProportion=9
    p='out/static/%s-%s.ttf'%(fam.replace(' ',''),style.replace(' ','')); f.save(p); return p
for a in(('Invariance Text','Light',300,0,0),('Invariance Text','Regular',400,0,0),('Invariance Text','Italic',400,0,-10),('Invariance Text','Medium',500,0,0),('Invariance Text','Bold',700,0,0),('Invariance Text','Bold Italic',700,0,-10),('Invariance Text','ExtraBold',800,0,0),('Invariance Text Mono','Regular',400,1,0),('Invariance Text Mono','Italic',400,1,-10),('Invariance Text Mono','Bold',700,1,0),('Invariance Text Mono','Bold Italic',700,1,-10)): p=cut(*a)
R={'latin':'U+0000-00FF,U+0131,U+0152-0153,U+02C6,U+02DC,U+2000-200D,U+2010-2027,U+2032-2033,U+221A,U+202F-2039,U+203A,U+2044,U+2070-209F,U+20AC,U+2116,U+2122,U+2190-2199,U+2212,U+2248,U+2260-2265,U+215B-215E,U+25A0-25A1,U+25B2-25C6,U+25CF,U+2713,U+2715','latin-ext':'U+0100-0130,U+0132-0151,U+0154-024F,U+1E00-1EFF,U+20BD','cyrillic':'U+0400-045F,U+0490-0491','greek':'U+0370-03FF'}
css=''
for k,u in R.items():
    o='out/web/InvarianceText-%s.woff2'%k; subprocess.run([sys.executable,'-m','fontTools.subset',V,'--unicodes='+u,'--layout-features=*','--flavor=woff2','--output-file='+o],check=True); print(k,os.path.getsize(o))
    css+='@font-face{font-family:"Invariance Text";src:url("InvarianceText-%s.woff2") format("woff2");font-weight:250 800;font-style:oblique 0deg 10deg;font-display:swap;unicode-range:%s}\n'%(k,u)
open('out/web/invariance-text.css','w').write(css)
