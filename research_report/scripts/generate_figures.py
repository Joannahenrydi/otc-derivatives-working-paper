"""Build publication exhibits from the baseline checkout; raw archives stay local."""
from pathlib import Path
import sys, json, csv
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
R=Path(__file__).resolve().parents[1]
ROOT=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else R.parent
sys.path.insert(0,str(ROOT))
from real_data.quote_audit import quotes, predict
from real_data.pipeline import market
from pricing import implied_volatility
from regime_comparison import best
from risk_limits import candidates
navy,teal,red,amber='#173452','#007E78','#B24439','#B17E21'
plt.rcParams.update({'axes.spines.top':False,'axes.spines.right':False,'font.size':10,'axes.prop_cycle':plt.cycler(color=[navy,teal,amber,red]),'svg.fonttype':'none','pdf.fonttype':42})
manifest=[]
def data(f):return pd.read_csv(ROOT/f)
def fig(title):
    global F,A
    F,A=plt.subplots(figsize=(7.4,3.5),layout='constrained')
    A.set_title(title,loc='left',weight='bold',color=navy)
def save(n,title,source,note):
    for ext in ('pdf','svg','png'):
        d=R/'figures'/ext;d.mkdir(parents=True,exist_ok=True)
        F.savefig(d/f'{n:02d}.{ext}',dpi=300)
    manifest.append(dict(id=n,title=title,source=source,interpretation=note,script='scripts/generate_figures.py',baseline='8182e2c82cae98a6493b21af332ba55f865fcecd'))
    plt.close(F)
def bar(n,title,x,y,unit,src,note):
    fig(title);A.bar(x,y,color=teal);A.set_ylabel(unit);save(n,title,src,note)
q=data('real_data/quote-audit.csv'); ladder=data('stress-ladder.csv');hist=data('historical-replay.csv'); obs=data('real_data/observed-shock-replay.csv')
over=data('optimal-overlap.csv');steps=data('liquidity-steps.csv');s=steps.query("capital_budget==120 and stress_limit==270 and model=='full'")
real=data('real_data/institution-scale-allocation.csv'); fa=data('factorial-regimes.csv')
fig('From observed inputs to conditional economic decisions');A.axis('off')
for i,(a,b) in enumerate([('OBSERVED','1,299 holdouts on two SPXW quote dates'),('CALIBRATED','735 joint historical shocks applied to one fixed book'),('SYNTHETIC','153 budget cells; 9,486 liquidity decisions'),('COUNTERFACTUAL','48/96 breaches fall to zero under historical shocks'),('ALLOCATION','Capital 120 → 100 USD; annual profit stays at 4 USD')]):
    y=.87-i*.19;A.text(.01,y,a,color=teal,weight='bold',transform=A.transAxes);A.text(.32,y,b,transform=A.transAxes)
save(1,'Research architecture','quote-audit, observed-shock-replay, liquidity-steps, controlled-cells','Funding enters the objective; admissibility depends on capital, liquidity and modeled stress loss. CSA carry remains unidentified.')
cov=data('real_data/coverage.csv');fig('Daily market series have unequal histories')
for i,r in cov.iterrows():
    A.plot(pd.to_datetime([r['first'],r['last']]),[i,i],lw=5);A.text(pd.Timestamp('2015-01-01'),i+.17,str(r.observations),fontsize=7)
A.set_yticks(range(len(cov)),cov.series);A.set_xlabel('Calendar year; labels count nonmissing daily observations')
save(2,'Coverage and observation counts','real_data/coverage.csv','Bars show endpoints. Holidays and publication calendars account for within-range gaps. Credit spread availability limits joint replay.')
panel=market(sys.argv[2],sys.argv[3]);m=pd.DataFrame.from_dict(panel,orient='index').sort_index()
moves=m[['SP500','VIXCLS','DGS10','BAMLH0A0HYM2','DEXHKUS']].dropna().copy()
for col in moves:
    moves[col]=moves[col].pct_change() if col in ('SP500','VIXCLS','DEXHKUS') else moves[col].diff()
moves=moves.dropna()
fig('Distribution of aligned changes across five risk factors')
A.boxplot([(moves[c]-moves[c].mean())/moves[c].std() for c in moves],tick_labels=['Equity','VIX','Rate','Spread','HKD/USD']);A.set_ylabel('Standard deviations from sample mean')
save(3,'Risk-factor dynamics','FRED source archive, complete-date changes','Changes span adjacent common dates and may bridge holidays. Standardization facilitates comparisons across different units.')
fig('Dependence of common-date market changes');im=A.imshow(moves.corr(),vmin=-1,vmax=1,cmap='BrBG');labels=['Equity','VIX','Rate','Spread','HKD/USD'];A.set_xticks(range(5),labels);A.set_yticks(range(5),labels);F.colorbar(im,ax=A,label='Pearson correlation')
save(4,'Empirical dependence','FRED source archive','A pooled correlation can mask regime shifts. Realized moves preserve dependence without imposing a Gaussian correlation model.')
f=data('real_data/us_institution_facts.csv');cnt=f.groupby('metric').size().sort_values();fig('US group disclosures vary by accounting concept');A.barh([x.replace('LongTermDebtAndCapitalLeaseObligationsIncludingCurrentMaturities','Debt incl. capital leases') for x in cnt.index],cnt);A.set_xlabel('Available reporting dates')
save(5,'Institutional coverage','us_institution_facts.csv','US consolidated disclosures span 23 reporting dates. The separately sourced CICC observations describe named entities.')
quoteset=list(quotes(sys.argv[4],False));dayslist=sorted(set(x[1] for x in quoteset));day=min(dayslist,key=lambda d:abs(d-30));rate=panel['2023-08-24']['SOFR']/100
points=[];nodes=[]
for t in dayslist:
    chain=sorted(q for _,d,q in quoteset if d==t)
    for i,(k,spot,b,a) in enumerate(chain):
        iv=lambda p:implied_volatility(p,spot,k,rate,.015,t/365,'call')*100
        if i%2==0:nodes.append((t,k/spot,iv((a+b)/2)))
        if t==day:points.append((k/spot,iv((a+b)/2),iv(b),iv(a),i%2))
P=np.array(points);fig(f'Observed and held-out SPXW smile | {day} calendar days')
A.fill_between(P[:,0],P[:,2],P[:,3],color='lightgrey',label='Bid–ask IV band');a=P[P[:,4]==0];b=P[P[:,4]==1];A.plot(a[:,0],a[:,1],'.-',label='Training nodes / linear IV');A.scatter(b[:,0],b[:,1],s=12,marker='x',color=red,label='Observed holdout IV');A.legend(fontsize=8);A.set(xlabel='Strike / spot',ylabel='Implied volatility (%)')
save(6,'Local smile interpolation','Cboe 217, 2023-08-25','Implied volatilities are calculated from price observations. Only training neighbors enter the fitted line. The band measures quote width.')
v=np.array(nodes);fig('SPXW training-node coverage');im=A.scatter(v[:,1],v[:,0],c=v[:,2],s=6,cmap='viridis');F.colorbar(im,ax=A,label='Training IV (%)');A.set(xlabel='Strike / spot',ylabel='Days to expiration')
save(7,'Volatility surface support','Cboe 217','The scatter displays observed training locations, leaving unsupported maturities and wings blank. The implementation interpolates within expiry only.')
hold=[]
for d in dayslist:
    chain=sorted(q for _,dd,q in quoteset if dd==d)
    for i in range(1,len(chain)-1,2):
        k,spot,b,a=chain[i];px,_=predict(chain[i-1],chain[i+1],k,spot,d/365,rate);hold.append((d,(a+b)/2,px,a-b))
h=np.array(hold);fig('Predictions track held-out midpoints');A.scatter(h[:,1],h[:,2],s=4,alpha=.5);A.plot([0,max(h[:,1])],[0,max(h[:,1])],'--',color=amber);A.set(xlabel='Observed midpoint (index points)',ylabel='Predicted price (index points)')
save(8,'Predicted versus observed','Cboe 217','The identity line is a benchmark. At this scale, pricing differences are difficult to see; the spread-normalized diagnostic measures them directly.')
spread=h[:,3]>0;res=(h[spread,2]-h[spread,1])/h[spread,3];fig('Residuals measured against executable quote width');A.scatter(h[spread,0],res,s=5,color=teal);A.axhspan(-.5,.5,color=teal,alpha=.13);A.set(xlabel='Days to expiry',ylabel='(Prediction − midpoint) / full spread')
save(9,'Bid–ask validation','Cboe 217','The shaded band is the observed spread. Locked quotes are excluded from this normalized diagnostic.')
qa=q.query("group=='all'");fig('Interpolation benchmark on independent quote dates')
for method,g in qa.groupby('method'):A.plot(g.date,g.mae,'o-',label=method)
A.legend();A.set_ylabel('Mean absolute error (index points)')
save(10,'Pricing benchmarks','quote-audit.csv','Both methods use the same training neighbors. The earlier date independently tests a frozen procedure; it does not measure future price changes.')
fig('Smile interpolation error across expiries')
for date,g in q[q.group.str.startswith('tenor') & (q.method=='linear_iv')].groupby('date'):
    xx=g.group.str.extract(r'(\d+)')[0].astype(int);A.scatter(xx,g.mae,s=14,label=date)
A.set(xlabel='Days to expiry',ylabel='Mean absolute error (points)');A.legend()
save(11,'Pricing error by maturity','quote-audit.csv','Each point averages one expiry. Eligibility restricts strikes to the interval from spot to 110 percent of spot.')
fig('Held-out pricing errors relative to quote width');A.hist(abs(res),bins=35,color=teal);A.axvline(.5,color=red,ls='--');A.set(xlabel='Absolute error / bid–ask width',ylabel='Held-out quotes')
save(12,'Normalized pricing errors','Cboe 217','A value above one-half places the prediction outside the quote. Near-zero widths amplify the normalized error.')
fig('Terminal note redemption depends on barrier history');x=np.linspace(.45,1.3,100);A.plot(x,np.minimum(1,x)*1000+80,label='FCN, knock-in');A.plot(x,np.ones(100)*1080,'--',label='FCN, no knock-in (feasible above barrier)');A.lines[-1].set_data(x[x>=.75],np.full((x>=.75).sum(),1080));A.plot(x,np.minimum(1,x)*1000,':',label='Snowball, knock-in, no autocall');A.legend(fontsize=8);A.set(xlabel='Terminal spot / initial spot',ylabel='Maturity proceeds (USD)')
save(13,'Path-dependent payoff branches','real_data/contracts.py','Conditional terminal cash flows on USD 1,000 principal. Autocall pays earlier and is absent from the terminal branch.')
a=data('allocation-model-comparison.csv').query("model=='greeks'");fig('Loss estimates and limit breaches')
A.scatter(a.greeks_loss,a.full_loss,c=np.where(a.full_breach>0,red,teal),s=15);A.plot([0,310],[0,310],ls='--',color='gray');A.set(xlabel='Greeks loss (USD)',ylabel='Full loss (USD)')
save(14,'Model risk diagnostic','allocation-model-comparison.csv','Points above the diagonal underestimate loss. Red marks a full-limit breach at the selected cell; repeated holdings can overlap.')
fig('Local approximation breaks down along the joint stress path');A.plot(-ladder.spot_shock_pct,-ladder.error,'o-');A.set(xlabel='Equity decline labeling proportional five-factor shock (%)',ylabel='Underestimated loss (USD)')
save(15,'Stress severity','stress-ladder.csv','Every factor scales together. The response curve describes one synthetic book and direction.')
fig('Historical error distribution');A.hist(np.log10(np.maximum(abs(hist.error),1e-9)),bins=28,color=teal);A.set(xlabel='Log10 absolute USD error (floor 1e-9)',ylabel='Historical moves')
save(16,'Error distribution','historical-replay.csv','The 224 historical moves reprice a fixed book. Most daily errors are small but the upper tail is material.')
fig('Largest errors dominate cumulative approximation error');e=np.sort(abs(hist.error))[::-1];A.plot(np.arange(1,len(e)+1),100*np.cumsum(e)/sum(e));A.set(xlabel='Historical moves ranked by absolute error',ylabel='Cumulative share (%)')
save(17,'Tail concentration','historical-replay.csv','The largest move alone accounts for 42 percent of total absolute error; the observations are not independent tail draws.')
j=json.loads((ROOT/'risk-audit.json').read_text())['attribution']['factors'];fig('Exact Shapley allocation of the joint loss');vals=np.array([r['shapley'] for r in j.values()]);prev=np.r_[0,np.cumsum(vals)[:-1]];A.bar(['Spot','Vol','Rate','Credit','FX'],vals,bottom=prev,color=[red if z<0 else teal for z in vals]);A.axhline(0,color='gray',lw=.6);A.set_ylabel('Cumulative attributed P&L (USD)')
save(18,'Five-factor waterfall','risk-audit.json','Each bar starts at the preceding cumulative P&L. Reconciliation uses full precision across all 32 market states.')
fig('Two measures of nonlinearity');A.plot(-ladder.spot_shock_pct,ladder.error,'o-',label='Full less Greeks');A.plot(-ladder.spot_shock_pct,ladder.interaction,'s--',label='Full less standalone sum');A.legend();A.set(xlabel='Joint stress label (% equity decline)',ylabel='Residual (USD)')
save(19,'Interaction and approximation residuals','stress-ladder.csv','Residuals overlap. Summing them would double count components.')
fig('Fixed-book repricing under 735 observed moves');A.plot(pd.to_datetime(obs.end),obs.full,lw=.65);A.axhline(-90,color=amber,ls='--',label='Illustrative −90 USD');A.legend();A.set_ylabel('Same-date P&L (USD)')
save(20,'Historical shock replay','observed-shock-replay.csv','Observed market changes are applied to the December 2026 synthetic book. The resulting series is not a daily trading account.')
row=real.sort_values('funding').iloc[-1];x,hg,y=eval(row.lots,{'__builtins__':{}},{});gross=3*x+2*y;vv=[gross,-hg,-row.funding,-row.transaction_cost];fig('Annual objective components in a selected synthetic book');A.bar(['Gross fees','Hedge','Funding','Execution'],vv,bottom=np.r_[0,np.cumsum(vv)[:-1]],color=[teal,red,red,red]);A.set_ylabel('Cumulative annual objective (USD)')
save(21,'Economic profit bridge','institution-scale-allocation.csv','Example is the selected row with highest funding expense. Actual collateral remuneration and legal capital charges are unobserved.')
fig('Profit sensitivity to one-year funding rates');rates=np.linspace(0,.12,100)
for L,profit in [(25,2),(40,4),(50,4)]:A.plot(100*rates,profit-L*rates,label=f'Pre-funding {profit}; balance {L}')
A.legend(fontsize=8);A.axhline(0,color='gray');A.set(xlabel='Assumed funding rate (%)',ylabel='Annual contribution before execution (USD)')
save(22,'Funding-rate sensitivity','risk_limits.py, regime_comparison.py','New sensitivity at fixed holdings. The 0–12 percent range is a scenario grid, not a forecast.')
bar(23,'Break-even funding before execution',['One receivable','Hedged option book','Two receivables'],[8,10,8],'Annual break-even rate (%)','risk_limits.py, liquidity coefficients','Divide pre-funding profit by financed liquidity. Other costs lower each threshold.')
cont=data('real_data/controlled-cells.csv');g=cont.query("historical==1 and budget==1 and execution==1");bar(24,'Funding and selected annual objective',['No incremental funding','Benchmark funding'],g.groupby('funding').objective.mean().values,'Mean annual objective (USD)','controlled-cells.csv','Equally weighted design cells repeat conditions. This is a model comparison, not an institution-level average return.')
g=real.groupby('entity').funding_rate.first();bar(25,'Funding benchmark versus consolidated debt-cost proxy',['CICC (SOFR)','JPMorgan (debt proxy)'],[g.iloc[0]*100,g.loc['JPMorgan Chase & Co.']*100],'Annual rate (%)','institution-scale-allocation.csv','SOFR prices overnight secured borrowing. The JPMorgan proxy divides annual debt interest by average long-term debt.')
books=list(candidates());caps=np.arange(0,161,5);limits=np.arange(0,301,5);boards=[];keys=[]
for mod in ('greeks','full'):
    mat=[]
    for l in limits:
        line=[]
        for k in caps:
            p=best([p for p in books if p['capital']<=k],mod,l);key=f"{p['calls']}/{p['half_call_hedges']}/{p['receivables']}"
            if key not in keys:keys.append(key)
            line.append(keys.index(key))
        mat.append(line)
    boards.append(mat)
fig('');F.clear();axs=F.subplots(1,2,sharey=True)
for ax,mat,t in zip(axs,boards,['Greeks','Full revaluation']):
    ax.pcolormesh(caps,limits,mat,cmap=ListedColormap(plt.get_cmap('tab20').colors[:len(keys)]),vmin=-.5,vmax=len(keys)-.5,shading='nearest');ax.set(title=t,xlabel='Capital budget (USD)')
axs[0].set_ylabel('Stress limit (USD)')
from matplotlib.patches import Patch
F.legend([Patch(color=c) for c in plt.get_cmap('tab20').colors[:len(keys)]],keys,loc='outside lower center',ncol=5,fontsize=7)
save(26,'Optimal allocation phase diagram','risk_limits.py, regime_comparison.py','Five-dollar grid, identical colors per book. Legend gives calls / half-call hedges / receivables. Regions describe selected integer holdings.')
fig('Where Greeks-selected books breach the full limit');g=data('matched-disagreement.csv');A.scatter(g.limit,g.capital_budget,c=np.where(g.full_breach>0,red,'#cddadd'),marker='s');A.set(xlabel='Stress limit (USD)',ylabel='Capital budget (USD)')
save(27,'Feasibility disagreement','matched-disagreement.csv','Red indicates a full-revaluation violation. Thirty of 153 matched cells breach.')
bar(28,'Overlap of all profit-maximizing holdings',['Disjoint','Partial','Identical'],[(over.jaccard==i).sum() for i in (0,.5,1)],'Matched cells','optimal-overlap.csv','Partial overlap occurs at capital 160 and loss limit 290. Both models admit the same profit-maximizing choice there.')
fig('Two discrete substitutions release capital at unchanged profit')
for col in ('capital','liquidity','profit','full_loss'):A.step(s.liquidity_budget,s[col],where='post',label=col)
for xx in (45,50):A.axvline(xx,color=amber,ls=':',lw=1)
A.legend(ncol=2,fontsize=8);A.set(xlabel='Liquidity budget (USD)',ylabel='USD; profit is annual')
save(29,'Liquidity-induced substitution','liquidity-steps.csv','Full model, capital 120 and limit 270. At 45 and 50, lower-capital books enter the optimal set. Annual profit stays at four dollars.')
fig('Profit per unit of allocated capital');A.step(s.liquidity_budget,100*s.profit/s.capital,where='post');A.set(xlabel='Liquidity budget (USD)',ylabel='Annual profit / economic capital (%)')
save(30,'Capital efficiency','liquidity-steps.csv','The ratio rises from 3.33 to 4 percent entirely through a smaller denominator.')
from regime_comparison import liquidity
pool=[p for p in books if p['full_loss']<=270 and p['capital']<=120 and p['profit']==4];fig('Resource frontier at fixed annual profit of four dollars');A.scatter([p['capital'] for p in pool],[liquidity(p) for p in pool],color=teal);A.set(xlabel='Capital (USD)',ylabel='Liquidity (USD)')
save(31,'Trade-off frontier','risk_limits.py','Full limit 270 and capital at most 120. These equal-profit books exchange liquidity for capital.')
fig('Discrete profit response to two budgets');gg=pd.read_csv(ROOT/'liquidity-steps.csv').query("model=='full' and stress_limit==270").pivot(index='capital_budget',columns='liquidity_budget',values='profit');im=A.imshow(gg,aspect='auto',origin='lower',cmap='viridis');A.set_xticks([0,10,20,30],[40,50,60,70]);A.set_yticks(range(3),gg.index);A.set(xlabel='Liquidity budget (USD)',ylabel='Capital budget (USD)');F.colorbar(im,ax=A,label='Annual profit (USD)')
save(32,'Constraint response','liquidity-steps.csv','Flat cells are integer optima. The two-dimensional projection avoids implying feasible fractional lots.')
fig('Budget switches across nine stress configurations')
for name,g in fa.groupby('model'):
    v=g.groupby(['capital_cap','liquidity_cap']).profit.mean();A.plot(['None','Liquidity','Capital','Both'],v,'o-',label=name)
A.legend();A.set_ylabel('Mean model objective (USD)')
save(33,'Factorial design','factorial-regimes.csv','Averages over three stress scales and three limits. A model objective may violate the common full limit.')
sev=data('real_data/matched-severity.csv').query("lots=='(1, 1, 1)'");fig('Matched portfolio stress losses')
for flag,g in sev.groupby('historical'):A.plot(g.year,g.full_loss,'o-',label='Annual observed worst' if flag else 'Synthetic joint shock')
A.legend();A.set(xlabel='Historical shock year',ylabel='Full loss (USD)')
save(34,'Matched severity','matched-severity.csv','Product units and market baseline are fixed. End years have partial coverage.')
c=data('real_data/original-base-controlled-cells.csv');labels=['Original','Shock','Funding','Budgets','Execution','All'];switches=[(0,0,0,0),(1,0,0,0),(0,1,0,0),(0,0,1,0),(0,0,0,1),(1,1,1,1)];counts=[]
for bits in switches:
    g=c[(c[['historical','funding','budget','execution']]==bits).all(axis=1)];counts.append((g.breach>0).sum())
bar(35,'Breach counts under controlled replacements',labels,counts,'Breaches / 96 cells (48 Greeks decisions)','original-base-controlled-cells.csv','Each single replacement changes one switch at the original base. Full-model selections satisfy their own limit by construction.')
bar(36,'Valuation-base dependence',['Original base','Public-data base'],[counts[0],(cont.query('historical==0 and funding==0 and budget==0 and execution==0').breach>0).sum()],'Breaches / 96 design cells','controlled-cells.csv and original-base-controlled-cells.csv','Market levels, FX denomination and strike reset vary jointly across blocks. Their individual effects remain unidentified.')
fig('Selected annual objectives by institutional scale')
for entity,g in real.groupby('entity'):A.plot(g.groupby('shock_year').profit.mean(),'o-',label=entity)
A.legend(fontsize=7);A.set(xlabel='Historical shock year',ylabel='Mean annual model profit (USD)')
save(37,'Institution-scale allocation','institution-scale-allocation.csv','Each point averages eight model and budget cells. These are hypothetical desk results.')
fig('Resource costs of three equal-profit selected books');xx=[0,1,2]
for col in ('capital','liquidity','full_loss'):A.plot(xx,s[s.liquidity_budget.isin([40,45,50])][col],'o-',label=col)
A.set_xticks(xx,['2/2/0','1/1/1','0/0/2']);A.set(ylabel='USD',xlabel='Calls / hedges / receivables');A.legend()
save(38,'Performance trade-offs','liquidity-steps.csv','All three holdings earn four dollars annually. Their stress and resource footprints differ.')
fig('Evidence and inference');A.axis('off')
for i,(t,b) in enumerate([('Numerical','Exact enumeration and Shapley reconciliation'),('Market-supported','Local SPXW interpolation on two separate dates'),('Conditional','Liquidity can change holdings at unchanged optimal profit'),('Unresolved','Statutory FRR, actual FTP and post-policy profitability')]):
    A.text(.01,.85-i*.23,t,color=teal,weight='bold',transform=A.transAxes);A.text(.31,.85-i*.23,b,transform=A.transAxes)
save(39,'Evidence summary','Experiment register','The evidence supports model-validation and conditional allocation conclusions. Actual regulatory impact needs legal mapping and post-event data.')
pd.DataFrame(manifest).to_csv(R/'figure_manifest.csv',index=False)
