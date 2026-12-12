"""Typeset report, executive brief and slide highlights from the audited exhibits."""
import csv,re,shutil,json
from pathlib import Path
R=Path(__file__).resolve().parents[1]
F=list(csv.DictReader((R/'figure_manifest.csv').open()))
title='Risk Measurement, Funding Economics, and Regulatory-Constrained Product Allocation in OTC Derivatives Markets'
def esc(t):
    return t.replace('&',r'\&').replace('%',r'\%').replace('_',r'\_').replace('−','-').replace('–','--').replace('’',"'").replace('→',r'$\rightarrow$')
preamble=r'''\documentclass[11pt]{article}
\usepackage[a4paper,margin=23mm]{geometry}
\usepackage{graphicx,booktabs,amsmath,amssymb,xcolor,hyperref,float,caption,fancyhdr}
\definecolor{navy}{HTML}{173452}\definecolor{teal}{HTML}{007E78}
\hypersetup{colorlinks=true,linkcolor=navy,urlcolor=teal}
\pagestyle{fancy}\fancyhf{}\lhead{\small Joannahenrydi}\rhead{\small Working Paper 0.9.0}\cfoot{\thepage}
\setlength{\headheight}{15pt}\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}
\captionsetup{font=small,labelfont=bf}\setcounter{tocdepth}{1}
\begin{document}
'''
def image(i):
    f=F[i-1]
    return r'\begin{figure}[H]\centering\includegraphics[width=.92\linewidth]{figures/pdf/%02d.pdf}\caption{%s. %s \textit{Source: %s.}}\label{fig:%02d}\end{figure}'%(i,esc(f['title']),esc(f['interpretation']),esc(f['source']),i)
def table(headers,rows,caption):
    return '\n'.join([r'\begin{table}[H]\centering\small\begin{tabular}{'+'l'*len(headers)+'}',r'\toprule',' & '.join(headers)+r'\\\midrule',*[' & '.join(row)+r'\\' for row in rows],r'\bottomrule\end{tabular}\caption{'+caption+r'}\end{table}'])
paper=preamble+r'\begin{titlepage}\thispagestyle{empty}\textcolor{teal}{QUANTITATIVE RESEARCH WORKING PAPER}\par\bigskip{\huge\bfseries\color{navy}'+title+r'}\par\bigskip{\Large A Market-Calibrated Quantitative Study}\par\bigskip Joannahenrydi\quad |\quad v0.9.0\quad |\quad December 12, 2026\par\vfill\includegraphics[width=\linewidth]{figures/pdf/01.pdf}\vfill\small Independent research. The work represents the author\textquotesingle s research and does not represent an employer, actual institutional trading positions or investment recommendations.\end{titlepage}'
paper+=r'\section*{Abstract}'+esc((R/'abstract.md').read_text())+r'\par\textbf{Keywords:} OTC derivatives, model validation, liquidity, funding, integer allocation.\par\textbf{JEL:} G12, G21, G28, C61.\par\bigskip\textbf{Executive interpretation}\par '+esc((R/'executive_summary.md').read_text())+r'\clearpage\tableofcontents\clearpage'
sections=re.split(r'^### \d+\. (.+)$',(R/'methodology.md').read_text(),flags=re.M)[1:]
groups=[[26],[1],[14],[2,3,4,5],[13],[6,7,8,9,10,11,12],[15,16,17,18,19,20],[21,22,23,24,25],[],[27,28,33],[29,30,31,32],[37],[34,35,36],[],[38],[],[39]]
eq={5:r'C=S e^{-qT}\Phi(d_1)-K e^{-rT}\Phi(d_2),\quad d_{1,2}=\frac{\log(S/K)+(r-q\pm\sigma^2/2)T}{\sigma\sqrt T}.',7:r'\Delta V_{G}=\nabla V^\top\Delta m+\tfrac12\Gamma_S(\Delta S)^2,\qquad R_G=V(m+\Delta m)-V(m)-\Delta V_G.',8:r'\Pi=3x-h+2y-r_f(12x+8h+25y)-w(x+h/2).',9:r'\max_{x,h,y}\Pi\quad\mathrm{s.t.}\ K\leq\bar K,\ L\leq\bar L,\ \max_{s}[-\Delta V_s]_+\leq\bar R.',10:r'J(\mathcal O_G,\mathcal O_F)=\frac{|\mathcal O_G\cap\mathcal O_F|}{|\mathcal O_G\cup\mathcal O_F|}.',11:r'D_L(K,L,R)=\Pi^*(K,L+1,R)-\Pi^*(K,L,R).'}
tabs={6:table(['Date','Holdouts','Inside','IV MAE','Price MAE'],[['2023-08-25','694','679','0.0296','0.0837'],['2022-02-02','605','599','0.0251','0.0572']],'Cross-sectional errors in index points; validation targets were excluded from fitting.'),
10:table(['Capital','Stress limit','Greeks book','Full book','Regret'],[['160','290','1/1/2','0/0/3','0'],['120','90','1/1/0','0/0/0','Undefined']],'Selected books under two limits. Position order is call, short half-call hedge, receivable.'),
11:table(['Liquidity cap','Book','Capital','Liquidity','Profit','Full loss'],[['40--44','2/2/0','120','40','4','192.73'],['45--49','1/1/1','110','45','4','191.48'],['50--70','0/0/2','100','50','4','190.24']],'Selected full-model holdings. All monetary amounts are USD.'),
13:table(['Replacement','Breaches / all','Breaches / Greeks'],[['None','48/96','48/48'],['Shock only','0/96','0/48'],['Budget only','36/96','36/48'],['Funding only','48/96','48/48'],['Execution only','48/96','48/48'],['All','0/96','0/48']],'Controlled contrasts at original valuation base and fixed USD 90 limit.')}
for n,(name,body) in enumerate(zip(sections[::2],sections[1::2]),1):
    paper+=r'\section{'+esc(name)+'}\n'+esc(body.strip())+'\n'
    if n in eq: paper+=r'\begin{equation}'+eq[n]+r'\end{equation}'
    paper+=tabs.get(n,'')
    for i in groups[n-1]:paper+=image(i)
    paper+=r'\clearpage'
paper+=r'''\appendix\section{Replication and source provenance}
The baseline is \texttt{8182e2c82cae98a6493b21af332ba55f865fcecd}. The release includes an experiment manifest, source registry, figure manifest and research code. Raw market inputs require separate acquisition. All 28 baseline tests passed in a separate archived checkout. Re-execution of material valuation, optimization, historical replay and calibration pipelines produced byte-identical tracked outputs in that checkout. The underlying regulatory interpretation and issuer transcription have not undergone independent third-party audit.

\section{Marginal contribution weights}
Let $v(S)$ be the value with shocks applied only to factors in $S$. In a uniformly sampled permutation, the probability that precisely $S$ precedes factor $i$ equals $|S|!(n-|S|-1)!/n!$. Thus
\begin{equation}
\phi_i=\sum_{S\subseteq N\setminus\{i\}}\frac{|S|!(n-|S|-1)!}{n!}[v(S\cup\{i\})-v(S)].
\end{equation}
Summing increments along any permutation telescopes to the joint change. Averaging preserves this identity. Removing intermediate states by grouping factors can alter attribution without changing the total.

\section{References and primary sources}
\begin{enumerate}
\item Black, F. and M. Scholes (1973). The Pricing of Options and Corporate Liabilities. Journal of Political Economy 81(3), 637--654. \url{https://doi.org/10.1086/260062}.
\item Shapley, L. S. (1953). A Value for n-Person Games. Contributions to the Theory of Games II, 307--317.
\item Diamond, D. W. and P. H. Dybvig (1983). Bank Runs, Deposit Insurance, and Liquidity. Journal of Political Economy 91(3), 401--419. \url{https://doi.org/10.1086/261155}.
\item Cboe DataShop. Option EOD Summary and Option Quotes, samples 217 and 215. \url{https://datashop.cboe.com/option-eod-summary}.
\item Federal Reserve Bank of St. Louis. FRED eight-series registry (JPM equity price separately from Yahoo Finance). \url{https://fred.stlouisfed.org/}. 
\item US Securities and Exchange Commission. JPMorgan Chase and Co., CIK 19617, XBRL Company Facts. \url{https://data.sec.gov/api/xbrl/companyfacts/CIK0000019617.json}.
\item China International Capital Corporation. Annual reports 2024 and 2025, interim report 2026. Entity-level locators in the source registry.
\item Hong Kong Securities and Futures Commission. Financial Resources Rules consultation, 25CP8, July 2025, and industry webinar circular 26EC41, July 2026. \url{https://apps.sfc.hk/edistributionWeb/gateway/EN/consultation/doc?refNo=25CP8}.
\end{enumerate}
\end{document}'''
(R/'working_paper.tex').write_text(paper.replace('FRED eight-series registry','FRED market series'))
brief=preamble+r'\section*{Executive research brief}'+esc(title)+r'\par Joannahenrydi, December 2026\par '+esc((R/'executive_summary.md').read_text())+image(29)+r'\clearpage\section*{Market and model validation}'+tabs[6]+image(35)+r'\textbf{Interpretation.} The shock family alone can remove violations at a fixed valuation base. The conditional design cannot estimate the frequency of real-world breaches. The institution study uses hypothetical books and accounting scale proxies.\end{document}'
(R/'executive_research_brief.tex').write_text(brief)
deck=r'\documentclass[aspectratio=169]{beamer}\usepackage{graphicx}\setbeamertemplate{navigation symbols}{}\begin{document}'
for i in [1,10,14,15,18,26,29,22,34,35,39]:
    f=F[i-1];deck+=r'\begin{frame}{'+esc(f['title'])+r'}\centering\includegraphics[height=.64\paperheight]{figures/pdf/%02d.pdf}\par\scriptsize '%i+esc(f['interpretation'])+r'\end{frame}'
(R/'research_highlights.tex').write_text(deck+r'\end{document}')
for dst,src in [('graphical_abstract.png','png/01.png'),('graphical_abstract.pdf','pdf/01.pdf'),('research_infographic.png','png/39.png')]:
    shutil.copyfile(R/'figures'/src,R/dst)
(R/'figure_gallery.md').write_text('# Research figure gallery\n\n'+'\n\n'.join('### '+f['title']+'\n\n!['+f['title']+'](figures/png/%02d.png)\n\n'%int(f['id'])+f['interpretation'] for f in F))
