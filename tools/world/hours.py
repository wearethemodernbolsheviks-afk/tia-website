import pandas as pd, numpy as np, warnings; warnings.filterwarnings('ignore')
b=np.load('base.npz'); C=[str(c) for c in b['C']]; I=[str(i) for i in b['I']]; ni=50; nc=len(C); va=b['va'].reshape(nc,ni).astype(float); x=b['x'].reshape(nc,ni).astype(float)
e=pd.read_csv('employment-by-sector/data/employment-by-activity.csv',low_memory=False); E=e[e.year==2024].pivot_table(index='area_code',columns='activity_code',values='employment_thousands'); E21=e[e.year==2021].pivot_table(index='area_code',columns='activity_code',values='employment_thousands')
p=pd.read_csv('penn-world-table/data/pwt.csv'); P=p[p.year==2023].set_index('countrycode'); o=pd.read_csv('owid-co2.csv'); O=o[o.year==2024].set_index('iso_code'); Ow=o[(o.year==2024)&(o.country=='World')].iloc[0]; Oi=o[(o.year==2024)&(o.country=='International aviation')|(o.year==2024)&(o.country=='International shipping')]
G={'A':['A01','A02','A03'],'B':['B05','B06','B07','B08','B09'],'C':[i for i in I if i[0]=='C'],'DE':['D','E'],'F':['F'],'G':['G'],'HJ':[i for i in I if i[0] in'HJ'],'I':['I'],'K':['K'],'LMN':['L','M','N'],'O':['O'],'P':['P'],'Q':['Q'],'RSTU':['R','S','T']}
sea=pd.read_pickle('sea.pkl'); m={'B':['B05','B06','B07','B08','B09'],'C10-C12':'C10T12','C13-C15':'C13T15','C17':'C17_18','C18':'C17_18','C24':['C24A','C24B'],'C30':['C301','C302T309'],'C31_C32':'C31T33','C33':'C31T33','D35':'D','E36':'E','E37-E39':'E','G45':'G','G46':'G','G47':'G','J58':'J58T60','J59_J60':'J58T60','J62_J63':'J62_63','K64':'K','K65':'K','K66':'K','L68':'L','M69_M70':'M','M71':'M','M72':'M','M73':'M','M74_M75':'M','O84':'O','P85':'P','R_S':['R','S'],'U':'T'}
rel={}                                   # people per dollar of value added, by country and industry, 2014
em=sea[sea.variable=='EMP'].set_index(['country','code'])[2014]; vv=sea[sea.variable=='VA'].set_index(['country','code'])[2014]
for c in sea.country.unique():
    n=np.zeros(ni); v=np.zeros(ni)
    for k in sea.code.unique():
        t=m.get(k,k); t=[t] if isinstance(t,str) else t
        for i in t: n[I.index(i)]+=np.nan_to_num(em.get((c,k),0))/len(t); v[I.index(i)]+=np.nan_to_num(vv.get((c,k),0))/len(t)
    r=np.where((v>0)&(n>0),n/np.where(v>0,v,1),np.nan)
    for g in G.values():
        ix=[I.index(i) for i in g]; q=np.nansum(n[ix])/max(np.nansum(v[ix]),1e-9); r[ix]=r[ix]/q if q>0 else np.nan
    rel[c]=r
typ=np.nanmedian(np.array(list(rel.values())),0); typ=np.where(np.isfinite(typ),typ,1); print(dict(zip(I,typ.round(2))))
W=np.zeros((nc,ni)); cov=0
glist=list(G); 
for k,c in enumerate(C):
    if c=='ROW': continue
    row=E.loc[c] if c in E.index else E21.loc[c]*(P.emp[c]*1000/E21.loc[c].sum()); r=np.where(np.isfinite(rel[c]),rel[c],typ) if c in rel else typ; r=np.clip(r,.1,10)
    for g in glist:
        ix=[I.index(i) for i in G[g]]; w=np.maximum(va[k,ix],0)*r[ix]; w=w if w.sum()>0 else np.maximum(x[k,ix],1e-9); W[k,ix]=row[g]*w/w.sum()
rest=E.loc['X01']-pd.Series({g:W[:,[I.index(i) for i in G[g]]].sum() for g in glist}); k=C.index('ROW'); print('rest of world jobs, millions',(rest/1000).round(1).to_dict())
for g in glist: ix=[I.index(i) for i in G[g]]; w=np.maximum(va[k,ix],0)*np.clip(typ[ix],.1,10); W[k,ix]=max(rest[g],0)*w/w.sum()
have=[c for c in C if c in P.index]; avh=np.array([P.avh[c] if c in P.index and P.avh[c]>0 else np.nan for c in C]); poor=[c for c in P.index if c not in C and P.avh[c]>0]; avh[k]=np.average(P.avh[poor],weights=P.emp[poor]) if poor else 2100; avh=np.where(np.isfinite(avh),avh,avh[k]); print('hours a year, rest',avh[k].round(), 'countries',len(poor)); print({c:round(avh[C.index(c)]) for c in('DEU','USA','CHN','IND','MEX','BGD','JPN')})
H=W*1000*avh[:,None]/1e9          # billions of hours
pop=np.array([O.population.get(c,np.nan) for c in C]); pop[k]=Ow.population-np.nansum(pop); print('people',np.nansum(pop)/1e9,'world hours, trillions',H.sum()/1000,'a week each',H.sum()*1e9/(W.sum()*1000)/52)
fc=b['Fc'].astype(float).sum(0); pl=np.array([P.pl_c[c] if c in P.index else np.nan for c in C]); ropop=[c for c in P.index if c not in C and P.pl_c[c]>0 and P['i_outlier'][c]!='Outlier']; pl[k]=np.average(P.pl_c[ropop],weights=P['pop'][ropop]); print('rest price level',pl[k])
real=fc*1e6/pop/pl; print('real use per person, $ at US prices'); print({c:round(real[i]) for i,c in enumerate(C) if c in('USA','DEU','CHN','IND','NGA','COD','LUX','ROW','BRA')}, 'world',round((fc*1e6/pl).sum()/pop.sum()))
# carbon
Z=b['Z'].astype(float); Fc=b['Fc'].astype(float); S=lambda i:[a*ni+I.index(i) for a in range(nc)]
coal=Z[S('B05')].sum(0).reshape(nc,ni); oil=Z[S('C19')].sum(0).reshape(nc,ni); gas=Z[S('B06')].sum(0).reshape(nc,ni); coal[:,I.index('C19')]*=.2; coal[:,I.index('B05')]=0; oil[:,I.index('C20')]*=.25; oil[:,I.index('C19')]*=.3; oil[:,I.index('F')]*=.35; gas[:,I.index('C19')]=0; gas[:,I.index('C20')]*=.4; gas[:,I.index('B06')]*=.1; hoil=Fc[S('C19')].sum(0)
e2=np.zeros((nc,ni)); hh=np.zeros(nc); val=lambda c,f:0 if c not in O.index or np.isnan(O[f].get(c,np.nan)) else O[f][c]
T={f:np.array([val(c,f) for c in C]) for f in('coal_co2','oil_co2','gas_co2','cement_co2','flaring_co2','other_industry_co2')}
for f in T: iw=Oi[f].sum() if f=='oil_co2' else 0; T[f][k]=max(0,Ow[f]-(iw if iw==iw else 0)-T[f].sum())
for a in range(nc):
    e2[a]+=T['coal_co2'][a]*coal[a]/max(coal[a].sum(),1e-9); t=oil[a].sum()+hoil[a]; e2[a]+=T['oil_co2'][a]*oil[a]/t; hh[a]+=T['oil_co2'][a]*hoil[a]/t; e2[a]+=T['gas_co2'][a]*.78*gas[a]/max(gas[a].sum(),1e-9); hh[a]+=T['gas_co2'][a]*.22; e2[a,I.index('C23')]+=T['cement_co2'][a]; e2[a,I.index('B06')]+=T['flaring_co2'][a]; e2[a,I.index('C20')]+=T['other_industry_co2'][a]
for n,i in(('International aviation','H51'),('International shipping','H50')): v=Oi[Oi.country==n].co2.iloc[0]; w=x[:,I.index(i)]; e2[:,I.index(i)]+=v*w/w.sum()
print('CO2 Mt',e2.sum()+hh.sum(),'published',Ow.co2, dict(sorted(zip(I,(e2.sum(0)/1000).round(2)),key=lambda t:-t[1])[:8]),'homes',hh.sum()/1000)
np.savez('lab.npz',W=W,H=H,avh=avh,pop=pop,pl=pl,e=e2,hh=hh)
# whose hours does each country use?
A=Z/np.where(x.ravel()>0,x.ravel(),1); h=H.ravel()/np.where(x.ravel()>0,x.ravel(),1); F=Fc+b['Fg']+b['Fi']; X=F.copy()
Y=F.copy()
for _ in range(60): Y=A@Y; X+=Y
print('left',Y.sum()/F.sum(), 'output matches',abs(X.sum()-x.sum())/x.sum()); M=np.array([(h[:,None]*X)[a*ni:(a+1)*ni].sum(0) for a in range(nc)]); np.save('M.npy',M); w=M.sum(1); u=M.sum(0); q=pop/1e9
for c in('USA','DEU','GBR','CHN','IND','BGD','MEX','NGA','ROW','LUX','VNM'): a=C.index(c); print(c,'works per head',round(w[a]/q[a]),'uses per head',round(u[a]/q[a]),'net',round((u[a]-w[a])))
