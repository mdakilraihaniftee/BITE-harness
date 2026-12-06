"""Publication figures and machine-readable summaries for Phase 1."""

from collections import Counter
from fractions import Fraction as Q
import os

from gated_tail_budgeted_exhibits import table
from progressive_audit import load_rows
from openvlharness.parsec_vl.research.progressive_study import read


def render(run):
    os.environ.setdefault("MPLCONFIGDIR",str(run.resolve()/".matplotlib"))
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    matplotlib.rcParams.update({"font.size":9,"axes.spines.top":False,"axes.spines.right":False,"pdf.fonttype":42})
    audit=read(run/"independent_audit.json")
    counts=audit["outcomes"]
    manifest=read(run/"generation_manifest.json")
    frames={k:read(run/"tables"/(k+".json")) for k in ("frozen_validation","binding_stress","information","four_world","horizon","scaling")}
    support=load_rows(run,"expanded_controls")
    history=load_rows(run,"historical_preflight")
    fpath=run/"figures"
    fpath.mkdir(exist_ok=True)
    captions=[]
    blue,green,orange,red="#244b72","#247d72","#d0923d","#a44336"

    def panel(w=5.9,h=3):
        return plt.subplots(figsize=(w,h),layout="constrained")

    def save(fig,name,caption):
        fig.savefig(fpath/(name+".pdf"),bbox_inches="tight",metadata={"Author":None,"Creator":"Scheduling study"})
        plt.close(fig)
        captions.append({"figure":name,"caption":caption})

    fig,ax=panel()
    points={("all",0):(0,1.5),("A",50):(50,2.4),("B",50):(50,.6),
            ("A1",100):(100,3),("A2",100):(100,2),("B1",100):(100,1),("B2",100):(100,0)}
    for a,b in (((("all",0),("A",50))),((("all",0),("B",50))),
                ((("A",50),("A1",100))),((("A",50),("A2",100))),
                ((("B",50),("B1",100))),((("B",50),("B2",100)))):
        x,y=zip(points[a],points[b])
        ax.plot(x,y,color=blue)
    for (name,_),(x,y) in points.items():
        ax.scatter(x,y,s=28,color=green,zorder=2)
        ax.text(x+2,y+.05,name)
    ax.set(xlim=(-5,114),ylim=(-.3,3.3),xticks=[0,50,100],yticks=[],xlabel="Physical time (ms)")
    save(fig,"01_information_tree","Both probes start at zero; dispatch at each probe completion uses the new partition.")

    fig,axes=plt.subplots(1,2,figsize=(7,3),layout="constrained")
    matrix=[[0,100,50,50],[100,0,50,50],[50,50,0,100],[50,50,100,0]]
    axes[0].imshow(matrix,vmin=0,vmax=100,cmap="Blues")
    for i,row in enumerate(matrix):
        for j,v in enumerate(row):
            axes[0].text(j,i,str(v) if i!=j else "∞",ha="center",va="center",color="white" if v>50 else "black")
    labels=["A1","A2","B1","B2"]
    axes[0].set(xticks=range(4),yticks=range(4),xticklabels=labels,yticklabels=labels,title="Pairwise separation (ms)")
    axes[1].barh(["Probe 1","Probe 2","Exclusive work"],[50,100,100],color=green)
    axes[1].set(title="Path tails in each world",xlabel="Duration (ms)")
    save(fig,"02_separation_and_tails","Separation is a calendar property; completion tails use only the physical required DAG.")

    fig,ax=panel()
    ax.plot([100,150,150,200,200,225],[3,3,1,1,0,0],color=green)
    ax.scatter([150,200],[1,0],color=green,zorder=2)
    ax.scatter([150,200],[3,1],facecolors="white",edgecolors=green,zorder=3)
    ax.set(xlabel="Target deadline for A1 (ms)",ylabel="Wrong-world copies",yticks=[0,1,2,3])
    save(fig,"03_strict_deadline_threshold","A1's target forces its identity in B1/B2 below 150 ms and in A2 below 200 ms. Equality releases the corresponding commitment.")

    fig,ax=panel()
    ax.axis("off")
    for y,label in ((.86,"Contingent deadlines"),(.63,"Greatest legal table"),(.40,"Least per-world paid identity sets"),(.17,"Coordinatewise maximum determines sufficient caps")):
        ax.text(.5,y,label,ha="center",va="center",transform=ax.transAxes,
                bbox={"boxstyle":"round,pad=.40","fc":"#e4eff4","ec":blue})
    for a,b in ((.81,.69),(.58,.46),(.35,.23)):
        ax.annotate("",xy=(.5,b),xytext=(.5,a),xycoords="axes fraction",arrowprops={"arrowstyle":"->","color":blue})
    save(fig,"04_least_acquisition","Lower-bound releases and the same-history start rule give the greatest table. Nonnegative additive costs turn subset inclusion into a sufficient-cap certificate.")

    fig,ax=panel()
    ax.axvspan(75,100,color="#f5dddb")
    ax.plot([100,150,150,200,200,220],[6,6,4,4,3,3],color=blue)
    ax.scatter([100,150,200],[6,4,3],color=blue,zorder=3)
    ax.set(xlim=(75,220),ylim=(2.6,6.5),xlabel="Common deadline (ms)",ylabel="Minimum shared cap")
    ax.text(87.5,4.7,"Physical\ninfeasibility",ha="center",color=red)
    save(fig,"05_physical_and_budget_floor","The four-world model has a 100 ms physical floor. Deadline affordability depends on the shared cap from that point onward.")

    fig,ax=panel()
    lookup={(r["mode"],r["budget"]):float(Q(r["objective"])) for r in frames["four_world"]}
    caps=(3,4,5,6)
    for mode,color in (("final",orange),("progressive",green),("perfect",blue)):
        ax.plot(caps,[lookup[mode,b] for b in caps],marker="o",label=mode,color=color)
    ax.plot(caps,[200]*len(caps),linestyle="--",color=red,label="Observation-gated")
    ax.set(xticks=caps,xlabel="Shared cap",ylabel="Expected evidence-ready time (ms)")
    ax.legend(frameon=False)
    save(fig,"06_four_world_sweep","Analytical values cross-checked by event search and original-physical CP-SAT. Intermediate information has positive value at caps four and five.")

    fig,ax=panel()
    ax.axis("off")
    for x,y,label in ((.16,.7,"A1 deadline 100"),(.48,.7,"A1 deadline 150"),(.82,.7,"Source reward"),
                      (.16,.30,"B1 pays a1"),(.48,.30,"B2 pays a1"),(.82,.30,"A2 pays a1")):
        ax.text(x,y,label,transform=ax.transAxes,ha="center",va="center",bbox={"boxstyle":"round,pad=.35","fc":"#e4eff4"})
    for x,y,a,b in ((.27,.7,.37,.7),(.72,.7,.60,.7),(.14,.63,.14,.37),(.19,.63,.45,.37),(.56,.63,.78,.37)):
        ax.annotate("",xy=(a,b),xytext=(x,y),xycoords="axes fraction",arrowprops={"arrowstyle":"->","color":blue})
    save(fig,"07_package_closure","An A1 deadline of 100 ms implies the 150 ms level and newly adds two B-world charges. The realized A2 payment is represented once.")

    complexity=[
        ("Prescribed deadlines and arbitrary rational shared vectors","Polynomial"),
        ("Loose cap objective at fixed calendar","Polynomial closure"),
        ("Budgeted exact objective with explicit worlds","XP in world count"),
        ("Inherited binary-cost disjoint single reveal","Weakly NP-complete"),
        ("Inherited shared unit-cost variable-world class","Strongly NP-complete"),
        ("General endogenous sensing or variable contention","Outside contract"),
    ]
    fig,ax=panel(7.4,2.4)
    ax.axis("off")
    tile=ax.table(cellText=complexity,colLabels=["Model regime","Proved result"],colWidths=[.62,.37],cellLoc="left",loc="center")
    tile.auto_set_font_size(False)
    tile.set_fontsize(9)
    tile.scale(1,1.35)
    for (row,_),cell in tile.get_celld().items():
        cell.set_facecolor("#e4eff4" if row==0 else "#f1f5f7" if row%2 else "white")
        cell.set_linewidth(.4)
    save(fig,"08_complexity_map","The explicit fixed-calendar model admits a polynomial feasibility oracle. Optimizing the deadline vector has stronger complexity boundaries.")

    fig,ax=panel()
    vals=[counts["deadline_FEASIBLE"],counts["deadline_INFEASIBLE"]]
    ax.bar(["Feasible","Infeasible"],vals,color=[green,red])
    for i,v in enumerate(vals):
        ax.text(i,v+110,f"{v:,}",ha="center")
    ax.set(ylabel="Exact rational deadline queries",ylim=(0,8400))
    save(fig,"09_deadline_oracle_agreement","All ten thousand queries matched backward propagation, including greatest tables and exact caps on physically feasible queries.")

    fig,ax=panel(6.8,3)
    main=manifest["main"]
    fam=list(dict.fromkeys(x["factors"]["family"] for x in main))
    by=Counter((x["factors"]["family"],x["factors"]["worlds"]) for x in main)
    stem=[0]*len(fam)
    for world,color in zip((3,4,6,8),(blue,green,orange,red)):
        v=[by[f,world] for f in fam]
        ax.bar(range(len(fam)),v,bottom=stem,color=color,label=f"{world} worlds")
        stem=[x+y for x,y in zip(stem,v)]
    ax.set(xticks=range(len(fam)),xticklabels=["Independent","Shared","Chains","Fork–join","Adoption","Incidence"],
           ylabel="Base graphs")
    ax.legend(frameon=False,ncols=2)
    save(fig,"10_structural_coverage","Each frozen main family contains 24 base graphs across four explicit world counts.")

    fig,axes=plt.subplots(1,2,figsize=(7,3),layout="constrained")
    axes[0].bar(["Main","Stress"],[audit["main_strict"]/audit["main_rows"],audit["stress_strict"]/audit["stress_rows"]],
                color=[blue,green])
    axes[0].set(ylim=(0,.25),ylabel="Strict budget-loss share")
    axes[1].bar(["Positive","Zero"],[audit["information_positive"],audit["information_zero"]],color=[orange,green])
    axes[1].set(ylabel="Matched calendar comparisons")
    save(fig,"11_budget_and_adaptation","Strict losses come from matched semantics and weight rows. Adaptive-value counts use the 24-base-calendar intervention subset.")

    fig,ax=panel()
    rr=load_rows(run,"scaling")
    for m,color in zip((4,8,16),(blue,green,orange)):
        block=[r for r in rr if r["factors"]["worlds"]==m]
        ax.scatter([r["arms"]["closure"]["timing"]["packages_s"]*1000 for r in block],
                   [r["arms"]["propagated"]["timing"]["packages_s"]*1000 for r in block],color=color,label=f"{m} worlds",alpha=.78)
    ax.set(xscale="log",yscale="log",xlabel="Direct incidence construction (ms)",ylabel="Repeated propagation (ms)")
    low=max(ax.get_xlim()[0],ax.get_ylim()[0])
    high=min(ax.get_xlim()[1],ax.get_ylim()[1])
    ax.plot((low,high),(low,high),color="#888",linestyle="--",linewidth=.8)
    ax.legend(frameon=False)
    save(fig,"12_construction_cost","Matched candidate set and flow backend. Two rotations per layout. Component timing excludes replay and generic model creation.")

    fig,ax=panel()
    horizon=frames["horizon"]
    ax.plot([r["factor"] for r in horizon],[r["direct_nodes"] for r in horizon],marker="o",color=green,label="Direct nodes")
    ax.plot([r["factor"] for r in horizon],[r["expanded_variables"] for r in horizon],linestyle="--",color=orange,label="Expanded variables")
    for r in horizon:
        ax.scatter(r["factor"],r["expanded_variables"],facecolors=orange if r["expanded_status"]=="OPTIMAL" else "white",edgecolors=orange)
    ax.set(xscale="log",yscale="log",xlabel="Common factor scaling physical times",ylabel="Representation size")
    ax.legend(frameon=False)
    save(fig,"13_horizon_representation","The direct graph size is invariant. Open expanded points are analytic predicted counts above the safe allocation cap.")

    fig,ax=panel()
    labels=["Exact original","Relax capacity","Normalize probes","Unsupported"]
    vals=[audit["historical"].get(k,0) for k in ("EXACT_ORIGINAL_SUPPORTED","SUPPORTED_AFTER_CAPACITY_RELAXATION",
                                              "REQUIRES_PROVED_CALENDAR_NORMALIZATION","UNSUPPORTED")]
    ax.barh(labels,vals,color=[green,blue,orange,red])
    ax.set(xlabel="Historical instances")
    save(fig,"14_historical_preflight","Static recognition records remaining exclusions. Capacity relaxation is separate from exact original-instance admissibility.")

    tables={
        "01_model_assumptions":[{"assumption":x} for x in ("common DAG","explicit worlds","invariant positive durations",
             "fixed root probes","periodically refining fixed information","fixed obligations","monotone rational releases",
             "stable identities","ample renewable capacity","shared nonnegative rational additive cap")],
        "02_theorem_register":[{"id":f"P{i}","reference":"THEORY.md"} for i in range(1,13)],
        "03_analytical_witnesses":[{"id":x["identity"],"status":x["status"],"budget":x.get("budget"),"mode":x.get("information"),
                                 "objective":x["structural"].get("upper")} for x in load_rows(run,"witnesses")],
        "04_counterexamples":[{"scope":x} for x in ("earlier table union can overspend","fixed probe availability is weaker than prescription",
            "hidden permanent release can create physical information value","intermediate information gain can be nonmonotone",
            "feasible suboptimal replay needs independent optimality evidence")],
        "05_deadline_agreement":[{"result":k,"count":v} for k,v in counts.items() if k.startswith("deadline_")],
        "06_exhaustive_tables":[{"id":r["id"],"status":r["exhaustive"]["status"],"legal_tables":r["exhaustive"]["legal_tables"]}
                               for r in load_rows(run,"exhaustive")],
        "07_physical_floor_edges":[{"id":r["id"],**x} for r in support for x in r["floor_checks"]],
        "08_minimum_sufficient_budget":[{"id":r["id"],"direction":x["direction"],"minimum":x["minimum_budget"],"status":x["status"]}
                                        for r in support for x in r["floor_checks"]],
        "09_frozen_coverage":[{"family":f,"worlds":m,"graphs":n} for (f,m),n in sorted(by.items())],
        "10_binding_stress":frames["binding_stress"],"11_exact_optimization":frames["frozen_validation"],
        "12_dynamic_reference":[{"status":k,"cases":v} for k,v in counts.items() if k.startswith("dynamic_")],
        "13_information_calendar":frames["information"],"14_four_world_witness":frames["four_world"],
        "15_backward_compatibility":[{"attempted":audit["compatibility"],"agreements":audit["compatibility"],
                                      "budget_interventions":audit["budget_interventions"]}],
        "16_optimizer_status":[{"status":k,"calls":v} for k,v in counts.items() if "sat" in k],
        "17_construction_and_scaling":frames["scaling"],
        "18_unsupported":[r for r in load_rows(run,"unsupported")],
        "19_workflows":load_rows(run,"workflows"),
        "20_historical":history,
        "21_negative_findings":[{"finding":r} for r in ("No exact original historical instances","Dynamic event limits",
            "Scale cap on all time expansion layouts","No FPT result","Human originality review pending")],
        "22_claim_mapping":[{"claim":c,"evidence":e} for c,e in (
            ("Direct greatest deadline table","deadline_audit/results.json"),("Original-physical objective equality","frozen_validation/results.json"),
            ("Budgetable late table","tables/08_minimum_sufficient_budget.json"),("Horizon-independent construction","tables/horizon.json"),
            ("Adaptive gain","tables/four_world.json"),("Published scope","CLAIMS.json"))],
    }
    workflow_rows=[]
    for item in tables["19_workflows"]:
        workflow_rows.append({"id":item["id"],"alpha":item["alpha"],"domain":item["factors"]["domain"],
                              "adaptive":item["gaps"]["adaptive"],"external_calls":0})
    tables["19_workflows"]=workflow_rows
    for name,rows in tables.items():
        table(run,name,rows)
    table(run,"figure_captions",captions)
    print(f"Published {len(captions)} vector exhibits and {len(tables)} table categories",flush=True)
