"""Physical DAGs and exogenous refining observations for offline scheduling."""

from dataclasses import dataclass
from fractions import Fraction as Q
from math import inf

EXACT = (int, Q)


@dataclass(frozen=True)
class Operation:
    identity: str
    duration: int | Q
    costs: tuple
    parents: tuple = ()
    fixed: int | Q | None = None
    adoption: tuple = ()


@dataclass(frozen=True)
class World:
    mass: int | Q
    required: frozenset
    releases: tuple


@dataclass(frozen=True)
class Observation:
    probe: int
    blocks: tuple


@dataclass(frozen=True)
class Model:
    identity: str
    operations: tuple
    worlds: tuple
    observations: tuple = ()
    budget: tuple | None = None
    penalty: int | Q = 0
    semantics: str = "private"
    information: str = "progressive"
    legality: str = "public"

    def mass(self):
        total = sum(Q(w.mass) for w in self.worlds)
        return tuple(Q(w.mass)/total for w in self.worlds)

    def charge(self, identities):
        cost = [0]*len(self.operations[0].costs)
        for o in identities:
            for j,c in enumerate(self.operations[o].costs):
                cost[j] += c
        return tuple(cost)

    def essential(self, w):
        return self.worlds[w].required

    def evidence_floor(self, w):
        return 0

    def release(self, w, o):
        start = self.worlds[w].releases[o]
        if start is None:
            return inf
        op = self.operations[o]
        if op.fixed is not None:
            return op.fixed
        if self.semantics == "adopted":
            for p in op.adoption:
                probe = self.operations[p]
                start = max(start,probe.fixed+probe.duration)
        return start

    def calendar(self):
        """Combine simultaneous observations before dispatch at that date."""
        final = {}
        for event in self.observations:
            probe = self.operations[event.probe]
            final[probe.fixed+probe.duration] = event.blocks
        if self.information == "perfect":
            return ((0,tuple(range(len(self.worlds)))),)
        if self.information == "final" and final:
            instant = max(final)
            return ((instant,final[instant]),)
        return tuple(sorted(final.items()))

    def errors(self):
        if not self.operations or not self.worlds:
            return ("EMPTY_SUPPORT_OR_DAG",)
        n,m = len(self.operations),len(self.worlds)
        d = len(self.operations[0].costs)
        errors = []
        if self.semantics not in ("private","adopted") or self.information not in ("progressive","final","perfect"):
            errors.append("UNSUPPORTED_INFORMATION_OR_ARTIFACT_CONTRACT")
        if self.legality not in ("public","hidden"):
            errors.append("UNSUPPORTED_PHYSICAL_AUTHORIZATION")
        if type(self.penalty) not in EXACT or self.penalty<0:
            errors.append("INVALID_OBJECTIVE_WEIGHT")
        if not d or self.budget is not None and (len(self.budget)!=d or any(type(x) not in EXACT or x<0 for x in self.budget)):
            errors.append("INVALID_BUDGET_VECTOR")
        names = set()
        for i,o in enumerate(self.operations):
            if not isinstance(o.identity,str) or not o.identity or o.identity in names:
                errors.append("DUPLICATE_OR_INVALID_IDENTITY")
            names.add(o.identity)
            if (type(o.duration) not in EXACT or o.duration<=0 or len(o.costs)!=d
                    or any(type(x) not in EXACT or x<0 for x in o.costs)):
                errors.append("INVALID_DURATION_OR_COST")
            if len(set(o.parents))!=len(o.parents) or any(type(p) is not int or not 0<=p<i for p in o.parents):
                errors.append("DAG_NOT_TOPOLOGICAL")
            if o.fixed is not None and (type(o.fixed) not in EXACT or o.fixed<0 or o.parents or o.adoption):
                errors.append("FIXED_PROBE_MUST_BE_ROOT")
            if any(type(p) is not int or not 0<=p<n or self.operations[p].fixed is None for p in o.adoption):
                errors.append("INVALID_ADOPTION_PROBE")
        if errors:
            return tuple(dict.fromkeys(errors))
        for w in self.worlds:
            if type(w.mass) not in EXACT or w.mass<=0 or any(type(o) is not int or not 0<=o<n for o in w.required):
                errors.append("INVALID_WORLD")
                continue
            if len(w.releases)!=n or any(x is not None and (type(x) not in EXACT or x<0) for x in w.releases):
                errors.append("INVALID_RELEASE")
                continue
            if any(not set(self.operations[o].parents)<=w.required for o in w.required):
                errors.append("OBLIGATIONS_NOT_PREDECESSOR_CLOSED")
            if any(o.fixed is not None and (i not in w.required or w.releases[i] is None or w.releases[i]>o.fixed)
                   for i,o in enumerate(self.operations)):
                errors.append("FIXED_PROBE_NOT_MANDATORY_AND_LEGAL")
        if errors:
            return tuple(dict.fromkeys(errors))
        previous = (0,)*m
        last = 0
        for observation in self.observations:
            p,blocks = observation.probe,observation.blocks
            if type(p) is not int or not 0<=p<n or self.operations[p].fixed is None:
                return ("OBSERVATION_WITHOUT_FIXED_PROBE",)
            when = self.operations[p].fixed+self.operations[p].duration
            if when<last or len(blocks)!=m or any(type(x) not in (str,int) for x in blocks):
                return ("INVALID_CALENDAR_ORDER_OR_PARTITION",)
            hierarchy = {}
            for block,old in zip(blocks,previous):
                if hierarchy.setdefault(block,old)!=old:
                    return ("NONREFINING_CALENDAR",)
            last,previous = when,blocks
        if len(set(previous))!=m:
            return ("INCOMPLETE_FINAL_REVELATION",)
        if self.legality == "public":
            delta = separations(self)
            for w in range(m):
                for v in range(w):
                    for o in range(n):
                        a,b=self.release(w,o),self.release(v,o)
                        if a!=b and min(a,b)<delta[w][v]:
                            return ("PUBLIC_RELEASE_LEAKS_INFORMATION",)
        return ()

    def mandatory_affordable(self):
        return self.budget is None or all(fits(self.charge(self.essential(w)),self.budget) for w in range(len(self.worlds)))


def fits(spend, budget):
    return budget is None or all(c<=b for c,b in zip(spend,budget,strict=True))


def separations(model):
    dates = model.calendar()
    m = len(model.worlds)
    return tuple(tuple(next((t for t,B in dates if B[w]!=B[v]),inf) for v in range(m)) for w in range(m))


def gated_baseline(model):
    """Earliest required-only dispatch with no acquisitions in a wrong world."""
    m = len(model.worlds)
    table = [[inf]*len(model.operations) for _ in range(m)]
    stages = ((0,(0,)*m),*model.calendar())
    for i,o in enumerate(model.operations):
        if o.fixed is not None:
            for row in table:
                row[i] = o.fixed
            continue
        ready = tuple(max(model.release(w,i),max((row[p]+model.operations[p].duration for p in o.parents),default=0))
                      for w,row in enumerate(table))
        for k,(begin,blocks) in enumerate(stages):
            end = stages[k+1][0] if k+1<len(stages) else inf
            members = {}
            for w,block in enumerate(blocks):
                members.setdefault(block,[]).append(w)
            for group in members.values():
                if all(i in model.essential(w) for w in group):
                    start = max(begin,*(ready[w] for w in group))
                    if start<end:
                        for w in group:
                            table[w][i] = min(table[w][i],start)
    return tuple(map(tuple,table))


def record(model):
    return {"identity":model.identity,"operations":[vars(o) for o in model.operations],
            "worlds":[{"mass":w.mass,"required":sorted(w.required),"releases":w.releases} for w in model.worlds],
            "observations":[vars(x) for x in model.observations],"budget":model.budget,
            "penalty":model.penalty,"semantics":model.semantics,"information":model.information,"legality":model.legality}


def decode(data):
    def exact(v):
        return Q(v) if isinstance(v,str) else v
    operations = tuple(Operation(o["identity"],exact(o["duration"]),tuple(map(exact,o["costs"])),
                                 tuple(o.get("parents",())),exact(o.get("fixed")),tuple(o.get("adoption",())))
                       for o in data["operations"])
    worlds = tuple(World(exact(w["mass"]),frozenset(w["required"]),tuple(map(exact,w["releases"])))
                   for w in data["worlds"])
    observations = tuple(Observation(x["probe"],tuple(x["blocks"])) for x in data.get("observations",()))
    budget = data.get("budget")
    return Model(data["identity"],operations,worlds,observations,None if budget is None else tuple(map(exact,budget)),
                 exact(data.get("penalty",0)),data.get("semantics","private"),data.get("information","progressive"),
                 data.get("legality","public"))
