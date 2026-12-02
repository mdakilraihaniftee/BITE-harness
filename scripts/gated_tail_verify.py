"""Independent reductions of frozen closure, budget and historical evidence."""

from collections import Counter
from copy import deepcopy
from fractions import Fraction as Q
from types import SimpleNamespace

from openvlharness.parsec_vl.research.experiments import digest, json_bytes, save
from openvlharness.parsec_vl.research.gated_tail_audit import check_profile, gain, require, verify_closure
from openvlharness.parsec_vl.research.gated_tail_bruteforce import all_subsets, expected, replay
from openvlharness.parsec_vl.research.gated_tail_cases import build, witnesses
from openvlharness.parsec_vl.research.gated_tail_extras import wide_graph
from openvlharness.parsec_vl.research.gated_tail_study import ROOT

import json

STAGES = ("witnesses","development","falsification","exact_reference","budgeted","hardness",
          "historical","scaling","scaling_threshold_stress")


def read(path):
    return json.loads(path.read_bytes())


def load_stage(run,phase):
    d=run/phase
    index=read(d/"identity.json")
    key=index.pop("fingerprint")
    require(digest(json_bytes(index))==key and digest((run/"protocol.json").read_bytes())==index["protocol"],
            f"Invalid {phase} identity")
    for name,checksum in index["code"].items():
        require(digest((ROOT/name).read_bytes())==checksum,f"Changed input for {phase}: {name}")
    snapshot=read(d/"results.json")
    require(snapshot["fingerprint"]==key,"Aggregate stage identity mismatch")
    rows=snapshot["rows"]
    require(len(rows)==len(index["instances"])==len({r["name"] for r in rows}),"Incomplete or repeated stage rows")
    for row in rows:
        path=d/"raw"/f'{row["name"]}.json'
        raw=read(path)
        require(raw["instance"]==row["name"] and raw["identity"]==key and raw["result"]==row
                and raw["sha256"]==digest(json_bytes(row)),f"Damaged checkpoint {path.name}")
    return rows


def actual_value(graph,trace,variant,operations):
    """Independent topological release timing after event replay."""
    total_time, total_charge=Q(),Q()
    for world,(member,p,row) in enumerate(zip(graph.worlds,graph.probabilities(),trace)):
        starts={}
        paid={i for i in operations}|member.required
        actual=set()
        for i in range(len(graph.operations)):
            if i not in paid:
                continue
            job=graph.operations[i]
            dependencies=[starts[j]+graph.operations[j].duration for j in job.parents]
            if job.gated and i not in operations:
                dependencies.append(graph.tau)
            if variant=="adopted" and any(graph.operations[j].gated for j in job.parents):
                dependencies.append(graph.tau)
            start=max(dependencies,default=0)
            starts[i]=start
            if job.gated and start<graph.tau:
                actual.add(i)
        require(actual==set(operations),"Paid early set disagrees with release DAG")
        elapsed=max(starts[i]+graph.operations[i].duration for i in member.required)
        charges=graph.charge(paid)
        require(elapsed==Q(row["time"]) and list(map(Q,row["expenditure"]))==list(charges)
                and {i:Q(t) for i,t in row["starts"]}==starts
                and set(row["paid"])==paid,f"Physical trace disagreement in {graph.name}, world {world}")
        total_time+=p*elapsed
        total_charge+=p*charges[0]
    return total_time+graph.charge_weight*total_charge,total_time,total_charge


def network_record(record):
    values={**record}
    for key in ("cut","phi","R","v0","v1","w0","w1","required_charge","expected_waste","frontier_benefit"):
        values[key]=Q(values[key])
    return SimpleNamespace(**values)


def check_network(graph, record):
    cert=network_record(record)
    _, traces=expected(graph,cert.operations,cert.variant)
    verify_closure(graph,cert,traces)
    return cert


def envelope_check(graph, variant, frontier, v0):
    baseline,_=expected(graph,(),variant)
    coefficient=Q(graph.charge_weight)
    if coefficient:
        baseline-= sum(p*graph.charge(w.required)[0] for p,w in zip(graph.probabilities(),graph.worlds))*coefficient
    lines={}
    for permissions in all_subsets(graph):
        _,traces=expected(graph,permissions,variant)
        actual=frozenset(i for i,t in traces[0].starts if t<graph.tau and graph.operations[i].gated)
        gain=baseline-sum(p*t.time for p,t in zip(graph.probabilities(),traces))
        waste=sum(p*(t.expenditure[0]-graph.charge(w.required)[0]) for p,t,w in zip(graph.probabilities(),traces,graph.worlds))
        lines[actual]=gain,waste
    breaks=[(Q(p),frozenset(selection)) for p,selection in frontier["breakpoints"]]
    endpoints=[(Q(),frozenset(frontier["initial"])),*breaks]
    for index,(start,selection) in enumerate(endpoints):
        end=endpoints[index+1][0] if index+1<len(endpoints) else Q(frontier["certified_ceiling"])
        require(start<=end,"Nonmonotone breakpoints")
        selected=lines[selection]
        for point in (start,end):
            scores={ops:a-point*b for ops,(a,b) in lines.items()}
            require(selected[0]-point*selected[1]==max(scores.values()), "Missing or false parametric segment")
    require(endpoints[-1][1]==frozenset(frontier["last"]) and lines[endpoints[-1][1]][1]==0,
            "Frontier does not reach its terminal constant component")


def tiny_check(graph,row):
    for variant,rec in row["variants"].items():
        cost,time,charge=actual_value(graph,rec["trace"],variant,rec["operations"])
        v0,v1,w0,w1=map(Q,(rec["v0"],rec["v1"],rec["w0"],rec["w1"]))
        require(cost==v1==Q(rec["dense_v1"])==Q(rec["subset_value"])
                and time==Q(rec["evidence_time"]) and charge==Q(rec["expenditure"]), "Replayed objective mismatch")
        require(v0==w0 and v0-v1==Q(rec["phi"]) and w0-w1==Q(rec["R"]) and v1-w1==Q(rec["cut"]),
                "Four-class identity violated")
        require(rec["solver_status"]=="EXACT" and rec["certificate_verification_status"]=="VERIFIED","Wrong exact status")
        grid=[{**k,**{s:Q(k[s]) for s in ("penalty","phi","cut")}} for k in rec["grid"]]
        check_profile(grid)
        if "certificate" in rec:
            dense, compact = (check_network(graph,rec[k]) for k in ("dense_certificate","certificate"))
            require(dense.v1==compact.v1==v1,"Network witness mismatch")
            envelope_check(graph,variant,rec["frontier"],v0)


def historical_check(row):
    require(row["operational_class"]=="ADOPTED_DEPENDENCY", "Historical class mismatch")
    physical=[Q(x["lower"]) for x in row["relaxations"] if x["status"]=="PROVED_ROOT_MAPPING"]
    old_l,old_u,old_pi_l,old_pi_u=map(Q,row["previous"])
    require(physical and max(physical)==Q(row["closure_lower_bound"]),"Relaxation composition mismatch")
    require(max(physical)<=old_u,"Relaxation exceeds feasible historical upper")
    b={k:tuple(map(Q,v)) for k,v in row["bounds"].items()}
    require(Q(row["combined_bound"])==b["v1"][0] and b["v1"][0]>=max(old_l,*physical),
            "Incorrect combined NA bound")
    require(b["v1"][1]<=old_u and b["w1"][0]>=old_pi_l and b["w1"][1]<=old_pi_u,"Loosened historical endpoints")
    spec=gain(b["v0"],b["v1"])
    i0=gain(b["v0"],b["w0"])
    i1=gain(b["v1"],b["w1"])
    if row["operationally_identical_worlds"]:
        i0=i1=(Q(),Q())
    for key,computed in (("speculation",spec),("information_no_early",i0),("information_early",i1)):
        require(tuple(map(Q,row[key]))==computed,f"Incorrect historical interval {key}")
    early=gain(b["w0"],b["w1"])
    interaction=(max(spec[0]-early[1],i0[0]-i1[1]),min(spec[1]-early[0],i0[1]-i1[0]))
    require(tuple(map(Q,row["interaction"]))==interaction,"Incorrect interaction interval")
    j=Q(row["no_early_feasible_baseline"])
    require(tuple(map(Q,row["ordinary_headroom"]))==(j-b["v0"][1],j-b["v0"][0]),"Ordinary headroom mismatch")


def expect_reject(action,name):
    try:
        action()
    except ValueError:
        return name
    raise AssertionError(f"Audit accepted corruption: {name}")


def independent_audit(run):
    p=read(run/"protocol.json")
    rows={t:load_stage(run,t) for t in STAGES}
    W=witnesses()
    for index,row in enumerate(rows["witnesses"]):
        tiny_check(W[index],row)
    for stage in ("development","falsification"):
        for index,row in enumerate(rows[stage]):
            tiny_check(build(p[f"seed_{stage}"],index,prefix=stage),row)
    limits=0
    exact=0
    for row in rows["exact_reference"]:
        for v in row["variants"].values():
            for k,status in v["statuses"].items():
                if status=="EXACT":
                    require(Q(v["values"][k])==Q(v["closure"][k]),"Independent event value mismatch")
                    exact+=1
                else:
                    require(v["values"][k] is None,"Unknown value treated as exact")
                    limits+=1
    for row in rows["historical"]:
        historical_check(row)
    for row in rows["hardness"]:
        edges=[set(e) for e in row["edges"]]
        k=row["k"]
        masks=[set(i for i in range(row["n"]) if mask>>i&1) for mask in range(1<<row["n"]) if mask.bit_count()<=k]
        best=max(sum(e<=mask for e in edges) for mask in masks)
        require(Q(row["gain"])==Q(best,len(edges)+1) and row["clique"]==(best==k*(k-1)//2),"Wrong CLIQUE witness")
    for row in rows["budgeted"]:
        result=row["result"]
        require(Q(result["objective"])==Q(row["reference"]),"Budget optimum changed")
        require(all(all(Q(a)<=Q(b) for a,b in zip(trace["expenditure"],row["spec"]["budgets"]))
                    for trace in row["world_traces"]),"Budgeted trace exceeded its cap")
    for stage in ("scaling","scaling_threshold_stress"):
        for i,row in enumerate(rows[stage]):
            args=row["operations"],row["worlds"]
            g=(wide_graph(*args,i) if stage.endswith("stress") else
               build(p["seed_scaling"],i,size=args[0],worlds=args[1],prefix="scale"))
            check_network(g,row["certificate"])
    bad=deepcopy(rows["witnesses"][0])
    bad["variants"]["private"]["trace"][0]["time"]="0"
    attacks=[expect_reject(lambda:tiny_check(W[0],bad),"tampered physical time")]
    bad=deepcopy(rows["witnesses"][0]["variants"]["private"]["certificate"])
    bad["flow"][0]=-1
    attacks.append(expect_reject(lambda:check_network(W[0],bad),"negative arc flow"))
    bad={**rows["historical"][0],"operational_class":"PRIVATE_DEPENDENCY"}
    attacks.append(expect_reject(lambda:historical_check(bad),"wrong historical class"))
    bad={**rows["historical"][0],"speculation":["12000","12001"]}
    attacks.append(expect_reject(lambda:historical_check(bad),"incorrect speculation interval"))
    out={"status":"PASS","stages":{k:len(v) for k,v in rows.items()},"dynamic_exact_values":exact,
         "dynamic_limits":limits,"corruptions_rejected":attacks,"historical_classes":dict(Counter(r["status"] for r in rows["historical"])),
         "static_replays":2*sum(len(rows[x]) for x in ("witnesses","development","falsification"))}
    save(run/"independent_audit.json",out)
    return rows,out
