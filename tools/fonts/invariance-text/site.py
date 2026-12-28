"""web files for the site: upright (weight + typewriter dial) and a real slant, one file per alphabet, fetched only when used"""
import os,re,subprocess,sys; from fontTools.ttLib import TTFont; from fontTools.varLib import instancer
H=os.path.dirname(os.path.abspath(__file__)); S=H+'/../../../assets/fonts/'; V=H+'/out/InvarianceText-Variable.ttf'
R=dict(re.findall(r'InvarianceText-([a-z-]+)\.woff2.*?unicode-range:([^}]+)',open(H+'/out/web/invariance-text.css').read()))
face=[]
for st,loc in(('',{'slnt':0}),('Italic-',{'slnt':-10,'MONO':0})):
    f=instancer.instantiateVariableFont(TTFont(V),loc)
    if 'STAT' in f: del f['STAT']
    f.save('/tmp/v.ttf')
    for k,u in R.items():
        o='InvarianceText-%s%s.woff2'%(st,k); subprocess.run([sys.executable,'-m','fontTools.subset','/tmp/v.ttf','--unicodes='+u,'--layout-features=*','--flavor=woff2','--output-file='+S+o],check=True); face.append((o,'italic' if st else 'normal',u)); print(o,os.path.getsize(S+o))
def css(name): return ''.join("@font-face { font-family: '%s'; src: url('/assets/fonts/%s?v=1') format('woff2'); font-style: %s; font-weight: 250 800; font-display: swap; unicode-range: %s; }\n"%(name,o,s,u) for o,s,u in face)
open(S+'fonts.css','w').write("/* Every font on the site is served from here: no requests to Google or any other font host. Licences: /assets/fonts/licenses/\n   Invariance Text is drawn by us. Each alphabet is its own file, fetched only by pages that use it. Source: tools/fonts/invariance-text/ */\n"+css('Invariance Text'))
A=['Source Serif 4','Lora','Georgia','Times New Roman','Inter','Archivo','Rajdhani','JetBrains Mono','Abril Fatface','Special Elite','Helvetica Neue','Helvetica','Arial','Arial Black','Arial Narrow','Verdana','Menlo','Consolas','Courier New']
t='''
/* Invariance Text for the whole site: every typeface a page may ask for by name is Invariance Text here, so nothing has to be renamed page by page.
   Old Greek with its many accents falls back to a serif. The Plain letters setting switches this sheet off (extras.js). */
'''+''.join(css(n) for n in A)+''.join("@font-face { font-family: '%s'; src: url('/assets/fonts/SourceSerif4.woff?v=1') format('woff'); font-weight: 250 800; font-display: swap; unicode-range: U+1F00-1FFF; }\n"%n for n in('Source Serif 4','Lora','Georgia'))+'''pre, code, kbd, samp { font-variation-settings: "MONO" 1; font-kerning: none; }
'''
open(S+'text-all.css','w').write(t); print(len(t))
