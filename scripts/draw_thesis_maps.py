"""Draws the four thesis maps (English labels) from data in this repository. Requires geopandas and matplotlib."""
import json
from pathlib import Path
import geopandas as g,pandas as pd,matplotlib as mpl
mpl.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap,BoundaryNorm
from matplotlib.patches import Patch,FancyBboxPatch
mpl.rcParams.update({'font.family':'Liberation Serif','font.size':11,'savefig.dpi':200,'savefig.bbox':'tight','savefig.pad_inches':.08,'axes.formatter.use_locale':False})
R=str(Path(__file__).resolve().parents[1])+'/'; O=R+'public/figures/'
B=g.read_file(R+'public/data/brussels_neighbourhoods.geojson').to_crs(31370)
A=g.read_file(R+'public/data/amsterdam_neighbourhoods.geojson').to_crs(28992)
NA='#d9d9d9'
for _d in (A,B): _d['neighbourhood_code']=[i.split(':')[1] for i in _d.id]
B['neighbourhood_code']=[str(int(float(x))) for x in B.neighbourhood_code]
def scale(ax,m=2000):
    x0,x1=ax.get_xlim(); y0,y1=ax.get_ylim(); x=x0+(x1-x0)*.03; y=y0+(y1-y0)*.02
    ax.plot([x,x+m],[y,y],color='k',lw=2); ax.text(x+m/2,y+(y1-y0)*.012,f'{m//1000} km',ha='center',fontsize=9)
def base(ax,d): d.plot(ax=ax,color=NA,edgecolor='white',lw=.3); ax.set_axis_off()
# Fig A indicators
fig,ax=plt.subplots(2,3,figsize=(10,6.6))
cols=[('score_surface_temperature','Surface temperature'),('score_green_deficit','Public green deficit'),('score_income_deprivation','Low median income')]
for i,(d,n) in enumerate([(B,'Brussels'),(A,'Amsterdam')]):
    for j,(c,t) in enumerate(cols):
        a=ax[i,j]; base(a,d); e=d[d.eligible.astype(float)==1]
        e.plot(ax=a,column=e[c].astype(float),cmap='YlOrRd',vmin=0,vmax=100,edgecolor='white',lw=.3)
        if i==0: a.set_title(t,fontsize=12)
    ax[i,0].text(-.04,.5,n,transform=ax[i,0].transAxes,rotation=90,va='center',fontsize=13); scale(ax[i,0])
sm=mpl.cm.ScalarMappable(cmap='YlOrRd',norm=mpl.colors.Normalize(0,100))
fig.tight_layout(rect=(0,.09,1,1)); cb=fig.colorbar(sm,cax=fig.add_axes([.25,.05,.35,.018]),orientation='horizontal'); cb.set_label('Within-city percentile (100 = highest need)',fontsize=10)
fig.legend(handles=[Patch(color=NA,label='Missing data')],loc=(.68,.03),frameon=False); fig.savefig(O+'indicators.png'); plt.close()
# Fig B scenarios in top quartile
fig,ax=plt.subplots(1,2,figsize=(10,5.4)); pal=['#f2f0eb','#fdd49e','#fc8d59','#d7301f','#7f0000']; cnts={}
for a,(d,f,n) in zip(ax,[(B,'brussels','Brussels'),(A,'amsterdam','Amsterdam')]):
    r=pd.read_csv(R+f'analysis/sensitivity_5_5/{f}_results.csv',dtype={'neighbourhood_code':str},keep_default_na=False); q=-(-len(r)//4)
    r['neighbourhood_code']=r.neighbourhood_code.replace('','NA'); r['k']=sum((r[c]<=q).astype(int) for c in ['rank_esit','rank_sicaklik','rank_yesil','rank_gelir'])
    cnts[n]=(len(r),q,r.k.value_counts().sort_index().to_dict())
    m=d.merge(r[['neighbourhood_code','k']],on='neighbourhood_code',how='left'); print(n,m.k.notna().sum())
    base(a,d); e=m[m.k.notna()]; e.plot(ax=a,color=[pal[int(k)] for k in e.k],edgecolor='#999',lw=.3); a.set_title(n,fontsize=13); scale(a)
fig.legend(handles=[Patch(fc=pal[i],ec='#999',label=l) for i,l in enumerate(['In none','In 1 scenario','In 2 scenarios','In 3 scenarios','In all 4'])]+[Patch(color=NA,label='Missing data')],ncol=6,loc='lower center',frameon=False)
fig.tight_layout(rect=(0,.07,1,1)); fig.savefig(O+'scenarios_top_quartile.png'); plt.close(); print(cnts)
# Fig C Brussels exploratory
ALL=json.load(open(R+'analysis/exploratory_top_quartile_share.json')); sh={int(k):v for k,v in ALL['any_part/deficit_current'].items()}; sh2={int(k):v for k,v in ALL['any_part/access_2012'].items()}
fig,ax=plt.subplots(1,2,figsize=(10,6.2)); B['c']=B.neighbourhood_code.astype(float).astype(int)
for a,(s,t) in zip(ax,[(sh2,'Access to green space (2012)'),(sh,'Current green deficit')]):
    e=B[B.c.isin(s)].copy(); e['s']=[100*s[c] for c in e.c]
    x0,y0,x1,y1=e.total_bounds; base(a,B); e.plot(ax=a,column='s',cmap='YlOrRd',vmin=0,vmax=100,edgecolor='#666',lw=.5)
    a.set_xlim(x0-300,x1+300); a.set_ylim(y0-300,y1+300); a.set_title(t,fontsize=12); scale(a,1000)
    for c,nm,dx,dy in [(8,'Marolles',-2600,-900),(10,'Anneessens',-3000,300),(9,'Stalingrad',-3000,-300),(19,'Vieux Laeken Ouest',-3100,700),(77,'Heembeek',-300,0),(21,'Quartier Nord',900,600)]:
        p=e[e.c==c].geometry.iloc[0].representative_point()
        if dx==-300: a.text(p.x,p.y,nm,ha='center',fontsize=9)
        else: a.annotate(nm,(p.x,p.y),(p.x+dx,p.y+dy),fontsize=9,arrowprops=dict(arrowstyle='-',lw=.6))
sm=mpl.cm.ScalarMappable(cmap='YlOrRd',norm=mpl.colors.Normalize(0,100)); fig.tight_layout(rect=(0,.1,1,1))
cb=fig.colorbar(sm,cax=fig.add_axes([.3,.06,.4,.02]),orientation='horizontal'); cb.set_label('Share of weight combinations placing the area in the top quartile (%)',fontsize=10)
fig.savefig(O+'brussels_exploratory_model.png'); plt.close()
# Fig D Amsterdam heat risk
H=g.read_file(R+'data/source/extra/raw/ams_risk_fs_layer0_geom.geojson').to_crs(28992)
fig,a=plt.subplots(figsize=(7.5,6.4)); H.plot(ax=a,column='HI_TOTAAL_S',cmap='YlOrRd',edgecolor='white',lw=.2,legend=True,legend_kwds={'shrink':.55,'label':'Total risk score (1–5)'}); a.set_axis_off(); scale(a); fig.axes[1].yaxis.set_major_formatter(lambda v,_:f'{v:.1f}')
fig.tight_layout(); fig.savefig(O+'amsterdam_heat_risk.png'); plt.close()
