from pathlib import Path
import argparse, csv, json, statistics
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import MultipleLocator
ROOT = Path(__file__).resolve().parent.parent
parser = argparse.ArgumentParser(description="Recompute the anonymized paired study results.")
parser.add_argument("--output", type=Path, default=ROOT)
OUT = parser.parse_args().output
OUT.mkdir(parents=True, exist_ok=True)
(OUT / "figures").mkdir(exist_ok=True)
with (ROOT / "user-study-attempts.csv").open(encoding="utf-8-sig", newline="") as f:
    rows = list(csv.DictReader(f, delimiter=";"))
ids=['P01','P02','P03','P04']; tasks=['T1','T2','T3']
assert len(rows)==24 and all(r['outcome']=='answered' for r in rows)
times={(r['participant'],r['method'],r['task']):int(r['elapsed_seconds']) for r in rows}
assert set(times)=={(i,m,t) for i in ids for m in ['manual','system'] for t in tasks}
assert all(v > 0 for v in times.values())
assert all(r['organizer_confirmed']=='yes' and r['assistance_or_interruption'] in ('none','unknown') for r in rows)
total={m:sum(v for (i,mm,t),v in times.items() if mm==m) for m in ['manual','system']}
diff={t:[times[i,'manual',t]-times[i,'system',t] for i in ids] for t in tasks}
med={t:statistics.median(v) for t,v in diff.items()}
byid={i:{m:sum(times[i,m,t] for t in tasks) for m in ['manual','system']} for i in ids}
assert sum(sum(v) for v in diff.values())==total['manual']-total['system']
# The organizer confirmed every submitted answer. Missing assistance/interference is unknown, not zero.
bykey={(r['participant'],r['method'],r['task']):r for r in rows}
def declared_unaided(i,m,t):
 r=bykey[i,m,t]
 return r['assistance_or_interruption']=='none'
eligible={t:[i for i in ids if all(declared_unaided(i,m,t) for m in ['manual','system'])] for t in tasks}
eligible_diff={t:{i:times[i,'manual',t]-times[i,'system',t] for i in eligible[t]} for t in tasks}
summary={'participants':4,'reported_attempts':24,'reported_answers':24,'organizer_confirmed_answers':24,'catalog_answers_checked_against_frozen_data':12,'total_seconds':total,'individual_seconds':byid,'differences_seconds':diff,'medians_seconds':med,'faster_pairs':sum(x>0 for v in diff.values() for x in v),'slower_pairs':sum(x<0 for v in diff.values() for x in v),'relative_total_reduction_percent':100*(1-total['system']/total['manual']),'pairs_with_explicit_no_assistance_or_interruption':eligible,'eligible_differences_seconds':eligible_diff,'eligible_pair_counts':{t:len(eligible[t]) for t in tasks},'eligible_medians_seconds':{t:statistics.median(eligible_diff[t].values()) if eligible_diff[t] else None for t in tasks},'assistance_or_interruption_status':{'explicitly_none_attempts':sum(declared_unaided(*key) for key in bykey),'unknown_attempts':sum(not declared_unaided(*key) for key in bykey)},'interpretation':'Описательное сравнение всех предоставленных замеров; правильность подтверждена организатором. Только явно самостоятельные по формам пары включены в отдельный расчёт. Независимая повторная проверка живых карточек ограничена; организатор подтвердил порядок и отсутствие лимита и пропусков; точные отметки начала двух сессий несогласованны.'}
(OUT/'user-study-summary.json').write_text(json.dumps(summary,ensure_ascii=False,indent=2)+'\n')
with (OUT/'paired_times.csv').open('w',newline='',encoding='utf-8-sig') as f:
 w=csv.writer(f,delimiter=';',lineterminator='\n');w.writerow(['participant','task','manual_seconds','system_seconds','difference_seconds'])
 for i in ids:
  for t in tasks:w.writerow([i,t,times[i,'manual',t],times[i,'system',t],times[i,'manual',t]-times[i,'system',t]])
font=Path('/System/Library/Fonts/Supplemental/Times New Roman.ttf')
if font.exists():font_manager.fontManager.addfont(str(font))
plt.rcParams.update({'font.family':font_manager.FontProperties(fname=str(font)).get_name() if font.exists() else 'DejaVu Serif','font.size':11,'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'0.3','figure.facecolor':'white','axes.facecolor':'white','savefig.facecolor':'white','axes.labelsize':11})
fig,ax=plt.subplots(figsize=(6.4,4.2))
markers=['o','s','^','v']
for k,i in enumerate(ids):
 ax.scatter([diff[t][k] for t in tasks],[j-.30+k*.16 for j in range(3)],marker=markers[k],facecolor='white',edgecolor='0.18',linewidth=1,s=43,label=i,zorder=3)
ax.scatter([med[t] for t in tasks],[j+.36 for j in range(3)],marker='D',color='0.12',s=40,label='Медиана',zorder=4)
ax.axvline(0,color='0.25',lw=.8,ls='--')
ax.set_yticks(range(3),['T1 – подбор жилья','T2 – сопоставление','T3 – поиск дома'])
ax.invert_yaxis();ax.set_ylim(2.60,-.55)
lo=min(0,min(x for values in diff.values() for x in values));hi=max(0,max(x for values in diff.values() for x in values));span=max(hi-lo,1)
ax.set_xlim(lo-.08*span,hi+.08*span)
ax.xaxis.set_major_locator(MultipleLocator(25 if span<300 else 100));ax.set_xlabel('Разность времени (вручную − каталог), с')
ax.grid(axis='x',color='.87',lw=.6);ax.set_axisbelow(True)
ax.legend(loc='upper center',bbox_to_anchor=(.5,-.22),ncol=5,frameon=False,fontsize=9,columnspacing=1.1,handletextpad=.3)
fig.tight_layout();fig.savefig(OUT/'figures'/'figure_paired_times.png',dpi=450,bbox_inches='tight',pad_inches=.08);plt.close(fig)
print(json.dumps(summary,ensure_ascii=False,indent=2))
