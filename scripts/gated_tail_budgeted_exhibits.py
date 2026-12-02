"""Build the benchmark's publication figures and numerical tables."""

from collections import defaultdict
from fractions import Fraction as Q
from statistics import median
import csv
import json
import os

from gated_tail_budgeted_audit import read, rows
from openvlharness.parsec_vl.research.gated_tail_budget_study import save


def num(x):
    return float(Q(x))


def plain(x):
    return json.dumps(x,sort_keys=True) if isinstance(x,(dict,list)) else x


def table(run,name,rows_list):
    if not rows_list:
        return
    dest=run/"tables"/name
    keys=tuple(dict.fromkeys(key for item in rows_list for key in item))
    save(dest.with_suffix(".json"),rows_list)
    with dest.with_suffix(".csv").open("w",newline="") as out:
        writer=csv.DictWriter(out,fieldnames=keys)
        writer.writeheader()
        writer.writerows({k:plain(v) for k,v in item.items()} for item in rows_list)
    def tex(v):
        text=str(plain(v) if v is not None else "").replace("\\",r"\textbackslash{}")
        for symbol in ("&","%","_","#","$","{","}"):
            text=text.replace(symbol,"\\"+symbol)
        return text.replace("~",r"\textasciitilde{}").replace("^",r"\textasciicircum{}")
    sample=rows_list if len(rows_list)<19 and len(keys)<8 else rows_list[:10]
    keys=keys[:min(len(keys),7)]
    endrow=" "+"\\"*2
    lines=[r"\begin{tabular}{"+"l"*len(keys)+"}",r"\hline"," & ".join(tex(k.replace("_"," ")) for k in keys)+endrow,r"\hline"]
    lines.extend(" & ".join(tex(row.get(k)) for k in keys)+endrow for row in sample)
    lines.extend((r"\hline",r"\end{tabular}"))
    dest.with_suffix(".tex").write_text("% Complete machine-readable values are in the identically named CSV.\n"+"\n".join(lines)+"\n")


def grouped(items, key, fields):
    buckets=defaultdict(list)
    for item in items:
        buckets[key(item)].append(item)
    return [fields(k,r) for k,r in sorted(buckets.items())]


def exhibits(run):
    os.environ.setdefault("MPLCONFIGDIR",str(run.resolve()/".matplotlib"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    matplotlib.rcParams.update({"font.size":9,"axes.spines.top":False,"axes.spines.right":False,
                                "figure.dpi":150,"pdf.fonttype":42,"axes.labelcolor":"#26344a",
                                "axes.titleweight":"bold"})
    audit=read(run/"independent_audit.json")
    manifest=read(run/"generation_manifest.json")
    budget=read(run/"tables/budget_regimes.json")
    times=read(run/"tables/scaling_times.json")
    pairs=read(run/"tables/timing_pairs.json")
    ablation=read(run/"tables/threshold_ablation.json")
    capacity=read(run/"tables/capacity_checks.json")
    wf=rows(run,"workflows")
    wk=rows(run,"witnesses")
    rows(run,"dynamic_reference")
    historical=read(run/"historical/independent_manifest_audit.json")["rows"]
    controls=rows(run,"unsupported")
    alpha=sorted({r["alpha"] for r in budget},key=Q)
    fam=list(dict.fromkeys(r["family"] for r in budget if r["population"]=="B2"))
    method_colors={"cp_sat":"#c65240","two_world":"#1b707b","optimized":"#2d7f63",
                   "basic":"#7974a7","closure":"#8b8e98","scalar_dp":"#ad7c33"}
    colors=("#1b707b","#6da7aa","#e3a458","#c65240")
    folder=run/"figures"
    folder.mkdir(exist_ok=True)
    captions = []

    def conclude(fig,name,caption):
        captions.append({"figure":name,"caption":caption})
        fig.savefig(folder/(name+".pdf"),bbox_inches="tight",metadata={"Author":None,"Creator":"Scheduling study"})
        plt.close(fig)

    fig,ax=plt.subplots(figsize=(6,2.5),layout="constrained")
    for label,y,start,duration,color in (("Reveal",3,0,100,colors[0]),("Early gated a",2,0,80,colors[2]),
                                         ("Private successor",1,80,55,colors[1]),("Adopted successor",0,100,55,colors[3])):
        ax.barh(y,duration,left=start,height=.55,color=color)
    ax.axvline(100,color="#28374c",linestyle="--",label="World known at 100 ms")
    ax.set(yticks=range(4),yticklabels=["Adopted successor","Private successor","Early gated a","Reveal"],xlabel="Physical time (ms)")
    ax.legend(frameon=False,loc="lower right")
    conclude(fig,"01_scheduling_structure","An authorized successor can become ready before revelation under private semantics. Adoption delays consumption of the gated result until revelation. Synthetic illustration.")

    fig,ax=plt.subplots(figsize=(7.2,3.4),layout="constrained")
    ax.axis("off")
    boxes=[(.5,.9,"Validate graph and mandatory affordability"),(.5,.67,"Check minimal closure against original caps"),
           (.17,.38,"Affordable\nExact minimum cut"),(.49,.38,"Two worlds\nOpposite-world scans"),
           (.81,.38,"Other valid cases\nDP, prefix unions or CP-SAT"),(.5,.10,"Reconstruct starts, paid identities and certified bounds")]
    for x,y,label in boxes:
        ax.text(x,y,label,ha="center",va="center",bbox={"boxstyle":"round,pad=.45","fc":"#e8f2f1","ec":"#497d85"},transform=ax.transAxes)
    for x,y,tx,ty in [(.5,.85,.5,.72),(.5,.62,.17,.46),(.5,.62,.49,.46),(.5,.62,.81,.46),
                      (.17,.30,.47,.15),(.49,.30,.5,.15),(.81,.30,.53,.15)]:
        ax.annotate("",xy=(tx,ty),xytext=(x,y),xycoords="axes fraction",arrowprops={"arrowstyle":"->","color":"#497d85"})
    conclude(fig,"02_solver_family","Unified dispatch with mandatory affordability and exact replay. Limited constrained arms retain intervals.")

    complexity=[
        {"regime":"Loose shared caps","method":"Minimum cut","classification":"Polynomial"},
        {"regime":"Two explicit worlds, rational vectors","method":"Independent prefix scans","classification":"Polynomial"},
        {"regime":"Fixed explicit world count","method":"Threshold union product","classification":"XP in worlds"},
        {"regime":"Disjoint, scalar unit spend","method":"Spend-indexed DP","classification":"Polynomial"},
        {"regime":"Disjoint, scalar binary integer spend","method":"Spend-indexed DP","classification":"Weak NP-complete"},
        {"regime":"Shared identities, variable explicit worlds","method":"Constrained closure","classification":"Strong NP-complete"},
        {"regime":"General progressive observations","method":"Outside this theorem","classification":"Unresolved here"},
    ]
    fig,ax=plt.subplots(figsize=(7.5,2.5),layout="constrained")
    ax.axis("off")
    klass=ax.table(cellText=[(r["regime"],r["classification"]) for r in complexity],colLabels=["Regime","Proved boundary"],
                   colWidths=[.58,.36],cellLoc="left",loc="center")
    klass.auto_set_font_size(False)
    klass.set_fontsize(9)
    klass.scale(1,1.35)
    for (row,col),cell in klass.get_celld().items():
        cell.set_linewidth(.35)
        cell.set_facecolor("#dbeeed" if row==0 else "#f6f8fa" if row%2 else "white")
    conclude(fig,"03_tractability","Proved classification. Fixed explicit m allows polynomial running time with a degree depending on m.")

    fig,ax=plt.subplots(figsize=(5.4,2.65),layout="constrained")
    ax.bar(["Cap 2","Cap 3"],[100,0],color=colors[2],label="Budget-induced gap")
    ax.scatter([0,1],[0,0],color=colors[0],zorder=3,label="Loose-budget gap")
    ax.set(ylabel="Information value (ms)",ylim=(-4,112))
    ax.legend(frameon=False)
    conclude(fig,"04_budget_created_information","Three-operation witness at zero charge weight. Gluing both early branches fits only at cap three.")

    data=manifest["populations"]["B2"]
    fig,axs=plt.subplots(1,3,figsize=(8.4,3.2),layout="constrained")
    for ax,key,title in zip(axs,("worlds","cost_style","alpha"),("World count","Physical charge","Shared slack α")):
        levels=sorted({r["factors"][key] for r in data},key=Q if key=="alpha" else None)
        for j,lev in enumerate(levels):
            vals=[sum(r["factors"]["family"]==f and r["factors"][key]==lev for r in data) for f in fam]
            ax.bar([i+(j-(len(levels)-1)/2)*.20 for i in range(6)],vals,width=.18,label=str(lev),color=colors[j])
        ax.set(xticks=range(6),xticklabels=[f"F{i}" for i in range(1,7)],title=title,ylabel="Graphs")
        ax.legend(frameon=False,fontsize=7)
    conclude(fig,"05_factor_coverage","Achieved factor frequencies over 600 base graphs. F1–F6 follow the benchmark specification.")

    fig,ax=plt.subplots(figsize=(5.4,3),layout="constrained")
    for j,lam in enumerate(sorted({r["lambda"] for r in budget})):
        y=[]
        for a in alpha:
            vals=[num(r["delta"]) for r in budget if r["alpha"]==a and r["lambda"]==lam and r["population"]=="B2"]
            y.append(sum(vals)/len(vals))
        ax.plot(range(len(alpha)),y,marker="o",color=colors[j],label=f"λ = {lam}")
    ax.set(xticks=range(len(alpha)),xticklabels=alpha,xlabel="Shared slack α",ylabel="Mean budget-induced gap (ms-equivalent)")
    ax.legend(frameon=False)
    conclude(fig,"06_binding_budget_gap","Budget-induced component on B2. Points aggregate matched semantics descriptively within generated budget strata.")

    for world_set,name,title in (((2,),"07_two_world_scaling","Two explicit worlds"),((3,4),"08_fixed_world_scaling","Three and four explicit worlds")):
        fig,ax=plt.subplots(figsize=(5.5,3),layout="constrained")
        for method in ("cp_sat","two_world","optimized","basic"):
            selected=[r for r in times if r["worlds"] in world_set and r["method"]==method and r["status"]=="OPTIMAL"]
            if selected:
                grouped_sizes=grouped(selected,lambda r:r["n"],lambda n,rr:(n,median(r["end_to_end_ms"] for r in rr)))
                ax.plot(*zip(*grouped_sizes),label=method.replace("_"," "),marker="o",color=method_colors[method])
        ax.set(xscale="log",yscale="log",xlabel="Physical operations",ylabel="Median end-to-end time (ms)",title=title)
        ax.legend(frameon=False)
        conclude(fig,name,"Per-layout medians over three order rotations, plotted by operation count. Exact completed arm timings with verified bounds.")

    fig,ax=plt.subplots(figsize=(6.2,3.1),layout="constrained")
    bottom=[0]*len(fam)
    for label,regimes,color in (("Loose sufficient",{"R1"},colors[0]),("Exact affordability only",{"R2","R3"},colors[1]),
                                 ("Strict loss",{"R4"},colors[3])):
        vals=[sum(r["family"]==f and r["regime"] in regimes and r["population"]=="B2" for r in budget) for f in fam]
        ax.bar(range(len(fam)),vals,bottom=bottom,color=color,label=label)
        bottom=[a+b for a,b in zip(bottom,vals)]
    ax.set(xticks=range(len(fam)),xticklabels=[f"F{i}" for i in range(1,7)],ylabel="Variant × charge comparisons")
    ax.legend(frameon=False,fontsize=8)
    conclude(fig,"09_closure_coverage","R2 and R3 certify a loose optimum even where the conservative all-permissions check fails.")

    fig,axs=plt.subplots(1,2,figsize=(8,2.9),layout="constrained")
    grid=range(251)
    for ax,x,title in ((axs[0],(lambda p:max(0,100-p)),"Two-world nested depth"),
                       (axs[1],(lambda p:max(0,120-.7*p,90-.4*p)),"Binding three-world counterexample")):
        ax.plot(grid,[x(lam) for lam in grid],color=colors[0],linewidth=1.8)
        ax.axvline(100,color=colors[3],linestyle="--",linewidth=.9)
        ax.set(title=title,xlabel="Charge weight λ",ylabel="Optimal net gain")
    conclude(fig,"10_charge_frontiers","Left, independent prefixes change at λ=100. Right, two distinct singleton policies exchange optimality there.")

    fig,ax=plt.subplots(figsize=(6,3),layout="constrained")
    match=defaultdict(dict)
    for r in budget:
        if r["population"]=="B2" and r["lambda"]==0:
            match[r["family"],r["id"]][r["variant"]]=num(r["v1"])
    diff=[[matches["adopted"]-matches["private"] for (g,name),matches in match.items() if g==f] for f in fam]
    ax.boxplot(diff,tick_labels=[f"F{i}" for i in range(1,7)],patch_artist=True,boxprops={"facecolor":"#b4d5d4"})
    ax.set(ylabel="Adopted minus private objective (ms)")
    conclude(fig,"11_dependency_semantics","Matched λ=0 objective difference. Both variants use the same durations, obligations and caps.")

    fig,ax=plt.subplots(figsize=(7.5,3.3),layout="constrained")
    selected=[r for r in wf if "arms" in r and r["alpha"]=="0" and r["variant"]=="private"]
    names=[r["id"].removeprefix("workflow-").replace("-"," ") for r in selected]
    ax.barh(range(len(names)),[num(r["arms"]["auto"]["row"]["I_budget"]) for r in selected],color=colors[0],height=.66)
    ax.set(yticks=range(len(names)),yticklabels=names,xlabel="Tight-budget information gap (ms-equivalent)")
    ax.invert_yaxis()
    conclude(fig,"12_declared_workflows","Supported offline synthetic tool workflows. One progressive-observation control is rejected and omitted from numerical axes.")

    fig,ax=plt.subplots(figsize=(6.8,3),layout="constrained")
    labels=("Closure","Two-world","Threshold union","CP-SAT")
    stack=[0.]*4
    for key,color in (("preparation_ms",colors[0]),("model_build_ms",colors[1]),("solver_ms",colors[2]),
                      ("reconstruction_ms","#7974a7"),("verification_ms",colors[3])):
        v=[median([(r[key] or 0) for r in times if r["method"]==m]) for m in ("closure","two_world","optimized","cp_sat")]
        ax.bar(labels,v,bottom=stack,color=color,label=key.replace("_ms","").replace("_"," "))
        stack=[a+b for a,b in zip(stack,v)]
    ax.set(ylabel="Median component time (ms)")
    ax.legend(frameon=False,ncols=2)
    conclude(fig,"13_computation_breakdown","Component medians are descriptive across heterogeneous layouts and therefore need not add to the median end-to-end time.")

    fig,axs=plt.subplots(1,2,figsize=(7.3,2.8),layout="constrained")
    h=[len(historical),sum(r["no_authorized_early"] for r in historical),sum(r["exact_model_supported"] for r in historical)]
    axs[0].barh(["Historical total","No early permission","Exact model"],h,color=colors[0])
    axs[0].set(xlabel="Historical instances")
    caps=sorted({r["capacities"][1] for r in capacity})
    axs[1].bar(caps,[sum(r["capacities"][1]==n and r["exact_by_feasible_replay"] for r in capacity) for n in caps],
               color=colors[2])
    axs[1].set(xlabel="Slots in work pool",ylabel="Replay certificates",xticks=caps)
    conclude(fig,"14_applicability_limits","The historical cohort is outside the new exact contract. Reserving the reveal pool makes matched capacity checks possible in the designed cohort.")
    table(run,"figure_captions",captions)
    table(run,"complexity_classification",complexity)

    tables={
        "01_model_assumptions":[{"assumption":x} for x in ("mandatory time-zero reveal","finite explicit positive rational worlds",
            "fixed predecessor-closed obligations","deterministic positive duration","ample resources","additive irreversible vector",
            "private/adopted physical semantics","robust shared original caps")],
        "02_theorems":[{"id":"T"+str(i),"dossier":"THEORY.md"} for i in range(1,10)],
        "04_analytical_witnesses":[{"id":r["id"],"variant":r["variant"],"lambda":r["lambda"],"status":r["status"],
                                   "value":r.get("physical_reference")} for r in wk],
        "05_populations":[{"population":k,"base_graphs":v} for k,v in audit["population_counts"].items()]+
                         [{"population":"B4 subset","base_graphs":100},{"population":"B6 archival","base_graphs":348}],
        "06_coverage":[{"factor":k,"observations":v} for k,v in audit["coverage"].items()],
        "07_exact_validation":[{"metric":k,"value":audit[k]} for k in ("matched_evaluations","solver_arm_audits",
                                 "candidate_sets_physically_replayed","cp_sat_exact","cp_sat_limited")],
        "08_dynamic_reference":[{"class_and_status":k,"comparisons":v} for k,v in audit["dynamic"].items()],
        "09_binding_regimes":budget,
        "10_affordability_certificate":grouped(budget,lambda r:r["population"],lambda k,rr:{"population":k,"pairs":len(rr),
                           "minimal_closure_affordable":sum(r["regime"]!="R4" for r in rr),
                           "conservative_misses":sum(r["regime"] in {"R2","R3"} for r in rr)}),
        "11_two_world":[r for r in times if r["method"]=="two_world"],
        "12_threshold_enumeration":ablation,
        "13_generic_optimizer":[r for r in times if r["method"]=="cp_sat"],
        "14_scalar_dp":[r for r in times if r["method"]=="scalar_dp"],
        "15_scaling":times,"16_timing_pairs":pairs,
        "17_budget_information":grouped(budget,lambda r:(r["population"],r["lambda"],r["alpha"]),lambda k,rr:{
            "population":k[0],"lambda":k[1],"alpha":k[2],"observations":len(rr),
            "mean_budget_gap":str(sum(Q(r["delta"]) for r in rr)/len(rr)),"positive":sum(Q(r["delta"])>0 for r in rr)}),
        "18_zero_charge":[r for r in budget if r["lambda"]==0],
        "19_sensitivity":[{"id":r["id"],"variant":r["variant"],"alpha":r["intervention"],"objective":r["row"]["objective"],
                           "information":r["row"]["I_budget"]} for r in rows(run,"frozen_validation") if "intervention" in r],
        "20_parametric_verification":[{"id":r["id"],"variant":r["variant"],"frontier":r["frontier"]} for r in wk if r.get("frontier")],
        "21_historical_zero":[r for r in historical if r["no_authorized_early"] or r["singleton"]],
        "22_historical_scope":historical,
        "23_capacity":capacity,
        "24_workflows":[{"id":r["id"],"domain":r["workflow"]["domain"],"variant":r.get("variant"),"alpha":r.get("alpha"),
                         "status":r.get("status","OPTIMAL"),"value":r["arms"]["auto"]["row"]["objective"] if "arms" in r else None,
                         "budget_gap":r["arms"]["auto"]["row"]["budget_induced_information_gap"] if "arms" in r else None} for r in wf],
        "25_unsupported":[{"control":x["control"],"status":x["raw"]["status"],"reason":x.get("explanation",x["raw"]["limitations"])}
                          for x in controls],
        "26_prior_art":[{"category":c,"disposition":d} for c,d in (
            ("Maximum closure","established prior art"),("Scalar budgeted closure","direct prior-art equivalence"),
            ("Fixed world thresholds","known structural specialization"),("Matched information-value theorem","plausibly differentiated"))],
        "27_negative_results":[{"limitation":x} for x in ("General progressive information","Lack of representative deployed traces",
            "Variable-world strong NP-completeness","Dynamic reference limits","CP-SAT sometimes faster","No generic runtime guarantee")],
        "28_verification":[{"check":"Numerical audit","status":audit["status"]},
                           {"check":"Witness corruption tests","status":read(run/"certificate_verification.json")["status"]}],
        "29_claims":[{"claim":f"T{i}","artifact":"THEORY.md"} for i in range(1,10)],
    }
    for name,rr in tables.items():
        table(run,name,rr)
    print(f"Published {len(captions)} vector figures and {len(tables)+1} scientific tables",flush=True)
