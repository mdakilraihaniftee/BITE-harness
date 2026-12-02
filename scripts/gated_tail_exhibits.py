"""Publication tables and vector figures for the mathematically scoped Attempt 1."""

import csv
from collections import Counter
from fractions import Fraction as Q
from statistics import mean, median

from openvlharness.parsec_vl.research.experiments import save


def table(path,rows):
    if not rows:
        return
    names=list(dict.fromkeys(k for row in rows for k in row))
    path.parent.mkdir(exist_ok=True,parents=True)
    with path.open("w",newline="") as f:
        w=csv.DictWriter(f,fieldnames=names)
        w.writeheader()
        w.writerows(rows)


COMPLEXITY=[
    {"class":"Loose budgets, private/adopted explicit fixed reveal","result":"Polynomial",
     "method":"DAG tails and integral maximum closure"},
    {"class":"Scalar unit budget, world-disjoint useful operations","result":"Polynomial",
     "method":"Enumerate total spend and apply multiple-choice DP"},
    {"class":"Scalar binary integer costs, world-disjoint useful operations","result":"Weakly NP-complete",
     "method":"Knapsack reduction and pseudo-polynomial DP"},
    {"class":"Scalar unit budget, shared useful operations","result":"Strongly NP-complete",
     "method":"CLIQUE via edge worlds and one dummy world"},
    {"class":"Deterministic independent jobs, pool capacity in input","result":"Strongly NP-hard",
     "method":"3-PARTITION, single world and loose budget"},
    {"class":"Arbitrary progressive revelation or vector budgets","result":"Unestablished here","method":"Outside the proved contract"},
]


def scaled_rows(rows):
    out=[]
    for group in ("scaling","scaling_threshold_stress"):
        for row in rows[group]:
            for mode in ("dense","compact"):
                timings=[r for r in row["timings"] if r["network"]==mode]
                out.append({"population":group,"name":row["name"],"operations":row["operations"],"worlds":row["worlds"],
                            "network":mode,"nodes":timings[0]["nodes"],"edges":timings[0]["edges"],
                            "peak_bytes":row["peak_bytes"][mode],"median_seconds":median(t["elapsed"] for t in timings),
                            "cold_seconds":timings[0]["elapsed"],"mean_seconds":mean(t["elapsed"] for t in timings),
                            "min_seconds":min(t["elapsed"] for t in timings),"max_seconds":max(t["elapsed"] for t in timings),
                            "median_build_s":median(t["construction"] for t in timings),
                            "median_flow_s":median(t["flow"] for t in timings),
                            "median_replay_validation_s":median(t["verification"] for t in timings),
                            "objective":row["objective"],"robust_worlds_replayed":row["worlds_replayed"]})
    return out


def historical_summary(rows):
    out=[]
    for pop in ("heldout","larger","fresh"):
        cases=[r for r in rows if r["population"]==pop]
        classes=Counter(x["status"] for x in cases)
        prices=[r for r in cases if r["information_early"][1]=="0"]
        signs=Counter("negative" if Q(r["interaction"][1])<0 else "positive" if Q(r["interaction"][0])>0
                      else "zero" if tuple(map(Q,r["interaction"]))==(0,0) else "indeterminate" for r in cases)
        out.append({"population":pop,"n":len(cases),"strict_subclass":sum(x["strict_subclass"] for x in cases),
                    "proved_root_relaxation":sum(x["closure_lower_bound"] is not None for x in cases),
                    "closure_improved_lower":sum(Q(x["closure_lower_bound"])>Q(x["previous"][0]) for x in cases),
                    "closure_added_optimality":sum(x["additional_closure_endpoint"] for x in cases),
                    "closure_added_information_endpoint":sum(
                        Q(x["closure_lower_bound"]) > Q(x["previous"][0]) and Q(x["closure_lower_bound"]) == Q(x["previous"][1])
                        and Q(x["previous"][1]) == Q(x["previous"][2]) for x in cases),
                    "v0_exact":sum(x["no_early_status"]=="EXACT" for x in cases),
                    "w0_exact":sum(all(s=="EXACT" for s in x["no_early_pi_status"]) for x in cases),
                    "singleton":sum(x["singleton"] for x in cases),
                    "singleton_new_structural_zero":sum(x["singleton"] and x["structural_zero_without_historical_endpoint"] for x in cases),
                    "historical_multiple_world_endpoint_zero":sum(not x["singleton"] and x["historical_endpoint_zero"] for x in cases),
                    "zero_information":len(prices),"speculation_classes":dict(classes),
                    "mean_speculation_low":float(mean(Q(x["speculation"][0]) for x in cases)),
                    "mean_speculation_high":float(mean(Q(x["speculation"][1]) for x in cases)),
                    "mean_ordinary_lower":float(mean(Q(x["ordinary_headroom"][0]) for x in cases)),
                    "mean_ordinary_upper":float(mean(Q(x["ordinary_headroom"][1]) for x in cases)),
                    "zero_information_no_early":sum(Q(r["information_no_early"][1])==0 for r in cases),
                    "positive_information_no_early":sum(Q(r["information_no_early"][0])>0 for r in cases),
                    "no_early_permission_controls":sum(r["not_applicable_speculation"] for r in cases),
                    "interaction_signs":dict(signs),
                    "median_ordinary_headroom_lower":float(median(Q(x["ordinary_headroom"][0]) for x in cases)),
                    "mean_closure_minus_archived":float(mean(Q(x["closure_lower_bound"])-Q(x["previous"][0]) for x in cases)),
                    "fully_certified_no_early_and_pi":sum(x["bounds"]["v0"][0]==x["bounds"]["v0"][1] and
                                                         x["bounds"]["w0"][0]==x["bounds"]["w0"][1] for x in cases)})
    return out


def make_tables(run,rows,audit):
    dest=run/"tables"
    scalable=scaled_rows(rows)
    h=historical_summary(rows["historical"])
    table(dest/"complexity.csv",COMPLEXITY)
    table(dest/"assumptions.csv",[
        {"item":"worlds", "contract":"Explicit positive rational finite support"},
        {"item":"revelation","contract":"Mandatory root, fixed time, no prior information"},
        {"item":"resources","contract":"Provably ample workers and every pool"},
        {"item":"expenditure","contract":"Loose coordinatewise irreversible budget, reuse per identity"},
        {"item":"guard","contract":"Physical publication independent of prior knowledge"},
        {"item":"dependencies","contract":"Private or adopted with additional physical proof edges"},
        {"item":"completion","contract":"Required evidence-ready timing and successful outcomes"},
    ])
    table(dest/"policy_classes.csv",[
        {"class":k,"world_known":k[0]=="W","early":k[1]=="1","physical_revelation_required":True}
        for k in ("V0","V1","W0","W1")])
    table(dest/"witnesses.csv",[{"name":r["name"],"variant":variant,
          **{k:d[k] for k in ("v0","v1","w0","w1","R","phi","cut","operations","expected_waste")}
          } for r in rows["witnesses"] for variant,d in r["variants"].items()])
    table(dest/"validation_coverage.csv",[{"stage":k,"verified_rows":n} for k,n in sorted(audit["stages"].items())])
    table(dest/"dynamic_exact_reference.csv",[
        {"name":r["name"],"variant":v,"class":k,"status":d["statuses"][k],"objective":d["values"][k],
         "closure":d["closure"][k],**d["work"][k]} for r in rows["exact_reference"] for v,d in r["variants"].items()
        for k in ("v0","v1","w0","w1")])
    witness=rows["witnesses"][0]["variants"]["private"]
    table(dest/"parametric_grid.csv",[
        {"name":r["name"],"variant":v,**x,"n_selected":len(x["operations"])}
        for r in (*rows["witnesses"],*rows["development"]) for v,d in r["variants"].items() for x in d["grid"]])
    table(dest/"dense_compact.csv",[{"name":r["name"],"variant":v,"nodes":d["nodes"],"dense_edges":d["dense_edges"],
          "compact_edges":d["compact_edges"],"edge_reduction":d["dense_edges"]-d["compact_edges"]}
          for r in rows["falsification"] for v,d in r["variants"].items()])
    table(dest/"budgeted_validation.csv",[
        {"name":r["name"],"kind":r["kind"],"visited_subsets":r["subset_cases"],"exact_dp":r["result"]["objective"],
         "exact_subsets":r["reference"],"robust_spend":r["result"]["spend"],"dp_transitions":r["result"]["transitions"]}
        for r in rows["budgeted"]])
    table(dest/"hardness_validation.csv",[{k:r[k] for k in ("name","n","k","induced_edges","gain","threshold","value","clique")}
          for r in rows["hardness"]])
    table(dest/"historical_coverage.csv",h)
    table(dest/"historical_instances.csv",[
        {"name":r["name"],"population":r["population"],"strict_subclass":r["strict_subclass"],
         "disposition":r["status"],"unsupported_assumptions":"|".join(r["unsupported_assumptions"]),
         "previous_na_lower":r["previous"][0],"closure_lower":r["closure_lower_bound"],"combined_lower":r["combined_bound"],
         "closure_added_certificate":r["additional_closure_endpoint"],"singleton":r["singleton"],
         **{f"{metric}_{side}":r[metric][idx] for metric in ("speculation","information_no_early","information_early",
              "interaction","ordinary_headroom","total_headroom") for idx,side in enumerate(("lower","upper"))}}
        for r in rows["historical"]])
    table(dest/"bound_improvements.csv",[
        {"name":r["name"],"population":r["population"],"old_lower":r["previous"][0],
         "new_lower":r["combined_bound"],"new_optimality_certificate":r["additional_closure_endpoint"]}
        for r in rows["historical"] if r["strict_improvement"]])
    table(dest/"scaling.csv",scalable)
    table(dest/"dispositions.csv",[
        {"claim":"Every retained graph exact under strict subclass","result":"Coverage 0/348 under sufficient recognition"},
        {"claim":"Later virtual reveal gives a lower bound","result":"Counterexample, lower bound withdrawn"},
        {"claim":"All selected levels imply zero information value","result":"False for positive wrong-world charge"},
        {"claim":"Progressive or residual closure automatically exact","result":"Unsupported, separate proof necessary"},
    ])
    for filename,title,data in (
        ("historical.tex",("Population","n","Closure lower improved","V0 exact","W0 exact"),
         [(r["population"],r["n"],r["closure_improved_lower"],r["v0_exact"],r["w0_exact"]) for r in h]),
        ("worked.tex",("V0","V1","W0","W1","Cut"),[tuple(witness[k] for k in ("v0","v1","w0","w1","cut"))])):
        lines=[r"\begin{tabular}{"+"l"+"r"*(len(title)-1)+"}",r"\toprule", " & ".join(title)+r" \\",r"\midrule"]
        lines.extend(" & ".join(map(str,r))+r" \\" for r in data)
        lines.extend((r"\bottomrule",r"\end{tabular}"))
        (dest/filename).write_text("\n".join(lines)+"\n")
    summary={"historical":h,"audit":audit,"largest":scalable[-2:],"worked":{k:witness[k] for k in
             ("v0","v1","w0","w1","cut","phi","R","evidence_time","expenditure","operations")},
             "frozen_subset_policies":sum(d["subset_cases"] for r in rows["falsification"] for d in r["variants"].values()),
             "all_eight_event_classes_complete":sum(all(s=="EXACT" for family in r["variants"].values() for s in family["statuses"].values())
                                                    for r in rows["exact_reference"])}
    save(run/"SUMMARY.json",summary)
    return summary,scalable


def figures(run,rows,summary,scalable):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    blue,orange,green,gray="#0072B2","#D55E00","#009E73","#444444"
    plt.rcParams.update({"font.size":9,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42})
    root=run/"figures"
    root.mkdir(exist_ok=True)
    def write(fig,name):
        for extension in ("pdf","png"):
            fig.savefig(root/f"{name}.{extension}",bbox_inches="tight",dpi=200,
                        metadata={"CreationDate":None,"ModDate":None} if extension=="pdf" else None)
        plt.close(fig)

    a=rows["witnesses"][0]["variants"]["private"]
    fig,ax=plt.subplots(figsize=(6,2.6))
    intervals=[("Required reveal",0,100,blue),("A1, early",0,100,green),
               ("A2, after reveal",100,100,green),("B, early",0,100,orange)]
    for i,(name,start,d,color) in enumerate(intervals):
        ax.barh(i,d,left=start,height=.56,color=color)
    ax.axvline(float(Q(a["gate_time"])),color=gray,linestyle="--")
    ax.set(yticks=range(len(intervals)),yticklabels=[r[0] for r in intervals],xlabel="Physical modeled time (ms)",
           title="Worked schedule with both branch permissions")
    ax.invert_yaxis()
    write(fig,"01-gated-tails")

    fig,ax=plt.subplots(figsize=(6,2.4))
    ax.axis("off")
    positions={0:(.07,.48),1:(.94,.48),2:(.68,.72),3:(.68,.26),4:(.36,.72),5:(.36,.26)}
    labels={0:"Source",1:"Sink",2:"A1",3:"B",4:"World A level",5:"World B level"}
    nodes={}
    for node,(x,y) in positions.items():
        nodes[node]=ax.text(x,y,labels[node],ha="center",va="center",zorder=3,
                           bbox={"boxstyle":"round,pad=.45","facecolor":"white","edgecolor":blue if node>=4 else gray})
    fig.canvas.draw()
    for u,v,c in a["certificate"]["edges"]:
        x1,y1=positions[u]
        x2,y2=positions[v]
        ax.annotate("",(x2,y2),(x1,y1),arrowprops={"arrowstyle":"->","color":gray,"shrinkA":4,"shrinkB":4,
                    "patchA":nodes[u].get_bbox_patch(),"patchB":nodes[v].get_bbox_patch()},zorder=2)
        cap=Q(c,a["certificate"]["scale"])
        label="Implication" if u>=4 else str(cap)
        ax.text((x1+x2)/2,(y1+y2)/2+.07,label,ha="center",fontsize=7)
    ax.set_title("Closure network for the worked example, λ = 50")
    write(fig,"02-closure-network")

    fig,ax=plt.subplots(figsize=(5.5,3))
    vals=[float(Q(a[k])) for k in ("v0","v1","w0","w1")]
    bars=ax.bar(["NA gated","NA early","PI gated","PI early"],vals,color=[blue,blue,green,green],width=.65)
    ax.bar_label(bars,fmt="%.0f",padding=3)
    ax.set(ylim=(0,max(vals)*1.2),ylabel="Objective (ms-equivalent)",title=f"Information value with early permission = {a['cut']}")
    write(fig,"03-quadrant-information")

    fig,ax=plt.subplots(figsize=(5.8,3.5))
    for mode,color in (("dense",orange),("compact",blue)):
        sel=[p for p in scalable if p["population"]=="scaling_threshold_stress" and p["worlds"]==16 and p["network"]==mode]
        ax.plot([x["operations"] for x in sel],[1000*x["median_seconds"] for x in sel],marker="o",color=color,label=f"{mode.title()} closure, 16 worlds")
    event=[]
    for row in rows["exact_reference"]:
        p=row["variants"]["private"]
        if p["statuses"]["v1"]=="EXACT":
            event.append((len(row["graph"]["operations"]),1000*p["work"]["v1"]["seconds"]))
    for n in sorted({t[0] for t in event}):
        ax.scatter(n,median(y for size,y in event if size==n),marker="x",color=gray)
    ax.scatter([],[],marker="x",color=gray,label="Small dynamic reference, median by size")
    ax.set(xscale="log",yscale="log",xlabel="Operations",ylabel="Median CPU wall time (ms)")
    ax.legend(frameon=False,fontsize=7)
    write(fig,"04-exact-scaling")

    fig,ax=plt.subplots(figsize=(5.8,3))
    grid=[p for p in a["grid"] if float(Q(p["penalty"]))<=500]
    points=[float(Q(p["penalty"])) for p in grid]
    ax.plot(points,[float(Q(p["phi"])) for p in grid],color=blue,marker="o",label="Speculation value")
    ax.plot(points,[float(Q(p["cut"])) for p in grid],color=orange,marker="s",label="Information value")
    counts=ax.twinx()
    counts.step(points,[len(p["operations"]) for p in grid],where="post",color=green,linestyle="--",label="Selected operations")
    counts.set_ylabel("Selected operations")
    counts.spines["right"].set_visible(True)
    counts.set_yticks([0,1,2])
    ax.set(xlabel="Charge penalty λ (ms per charge)",ylabel="Value (ms-equivalent)",title="Worked example with exact breakpoint at λ = 100")
    h0,l0=ax.get_legend_handles_labels()
    h1,l1=counts.get_legend_handles_labels()
    ax.legend(h0+h1,l0+l1,frameon=False,fontsize=7,loc="center right")
    write(fig,"05-parametric-frontier")

    fig,ax=plt.subplots(figsize=(7.2,2.6))
    ax.axis("off")
    data=[(c["class"],c["result"]) for c in COMPLEXITY[:-1]]
    box=ax.table(cellText=data,colLabels=("Proved class","Computational boundary"),loc="center",cellLoc="left",colWidths=(.71,.27))
    box.auto_set_font_size(False)
    box.set_fontsize(8)
    box.scale(1,1.6)
    for col in (0,1):
        box[(0,col)].set_facecolor("#EAF2F8")
    write(fig,"06-complexity-boundary")

    fig,ax=plt.subplots(figsize=(5.8,2.8))
    h=summary["historical"]
    x=range(len(h))
    bars=ax.bar(x,[r["proved_root_relaxation"] for r in h],color="#C9DFEB",label="Proved root mapping")
    ax.bar_label(bars,padding=2)
    gains=ax.bar(x,[r["closure_improved_lower"] for r in h],color=orange,label="Stronger lower bound")
    for bar,r in zip(gains,h):
        ax.annotate(str(r["closure_improved_lower"]),(bar.get_x()+bar.get_width()/2,bar.get_height()),
                    xytext=(0,1),textcoords="offset points",ha="center",color=orange)
    ax.set(xticks=list(x),xticklabels=["Primary","Larger","Fresh"],ylabel="Instances",ylim=(0,290),
           title="Root relaxation applicability and tightness")
    ax.legend(frameon=False,fontsize=7)
    write(fig,"07-historical-relaxation")
