"""Build and check the full, standalone and anonymous budgeted research archives."""

from hashlib import sha256
from pathlib import Path, PurePosixPath
from tarfile import open as tar_open
from zipfile import ZIP_DEFLATED, ZipFile
import json
import re

from gated_tail_budgeted_verify import science_identities
from openvlharness.parsec_vl.research.gated_tail_budget_certificate import canonical_json
from openvlharness.parsec_vl.research.gated_tail_budget_study import SOURCES, save, sha
from package_icaps_closeout import ROOT, add_source, source_files, verify_no_secrets, walk

DOC = ROOT/"docs/icaps2027/gated_tail_budgeted"
CORE = ROOT/"openvlharness/parsec_vl/research"
PHASES = ("witnesses","frozen_validation","dynamic_reference","scaling","workflows","capacity","unsupported","historical")
FROZEN = ("generation_manifest.json","generation_manifest.sha256","benchmark_protocol.json","benchmark_protocol.sha256",
          "preregistration.json","preregistration.sha256","source_identity.json")
PORTABLE_SCRIPTS = ("gated_tail_budgeted_verify.py","gated_tail_budgeted_audit.py","gated_tail_budgeted_cli.py")
ARCHIVES = ("source.zip","research-evidence.tar.gz","review-evidence.zip","benchmark-suite.zip","environment.json")


def bytes_json(value):
    return (canonical_json(value)+"\n").encode()


def bundle_source(files,prefix=""):
    base=prefix+"openvlharness"
    for pkg in ("","/parsec_vl","/parsec_vl/research"):
        files[base+pkg+"/__init__.py"]=b""
    files.update({base+"/parsec_vl/research/"+f:(CORE/f).read_bytes() for f in SOURCES})
    for f in PORTABLE_SCRIPTS:
        files[prefix+f]=(ROOT/"scripts"/f).read_bytes()


def schema():
    rational={"oneOf":[{"type":"integer"},{"type":"string","pattern":"^-?[0-9]+(/[1-9][0-9]*)?$"}]}
    index={"type":"integer","minimum":0}
    operation={"type":"object","required":["name","duration","charge","parents","gated","early","pool","actor"],
               "properties":{"name":{"type":"string"},"duration":rational,"charge":rational,"gated":{"type":"boolean"},
                             "early":{"type":"boolean"},"pool":index,"actor":index,
                             "parents":{"type":"array","items":index,"uniqueItems":True}}}
    world={"type":"object","required":["weight","required"],"properties":{
        "weight":rational,"required":{"type":"array","items":index,"uniqueItems":True}}}
    return {"$schema":"https://json-schema.org/draft/2020-12/schema","title":"Gated-tail instance",
            "type":"object","required":["name","operations","worlds","charge_weight","workers","capacities","budgets"],
            "properties":{"name":{"type":"string"},"operations":{"type":"array","minItems":1,"items":operation},
                          "worlds":{"type":"array","minItems":1,"items":world},"charge_weight":rational,
                          "workers":{"type":["integer","null"],"minimum":1},
                          "capacities":{"type":["array","null"],"items":{"type":"integer","minimum":1}},
                          "budgets":{"type":["array","null"],"items":rational},
                          "vectors":{"type":"array","items":{"type":"array","items":rational}}}}


def pack_zip(path,files,anonymous=False):
    checks="".join(f"{sha256(blob).hexdigest()}  {name}\n" for name,blob in sorted(files.items()))
    entries={**files,"SHA256SUMS":checks.encode()}
    with ZipFile(path,"w",ZIP_DEFLATED,compresslevel=7) as archive:
        for name,blob in sorted(entries.items()):
            if PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts:
                raise ValueError(f"Nonportable member path {name}")
            verify_no_secrets(name,blob)
            if anonymous and re.search(rb"/(?:home|Users)/|git@|/Author\s*\(|mailto:|BEGIN (?:[A-Z]+ )?PRIVATE KEY",blob):
                raise ValueError(f"Anonymous supplement has an identifying path or metadata in {name}")
            archive.writestr(name,blob)
    verify_zip(path)
    if anonymous and path.stat().st_size>100_000_000:
        raise ValueError("Anonymous supplement exceeds the conference's 100 MB limit")


def verify_zip(path):
    with ZipFile(path) as archive:
        if (bad:=archive.testzip()) is not None:
            raise ValueError(f"ZIP corruption in {bad}")
        listed={}
        for row in archive.read("SHA256SUMS").decode().splitlines():
            expected,name=row.split("  ",1)
            listed[name]=expected
        if set(listed)|{"SHA256SUMS"}!=set(archive.namelist()):
            raise ValueError("Archive member coverage differs from checksum manifest")
        for name,expected in listed.items():
            if sha256(archive.read(name)).hexdigest()!=expected:
                raise ValueError(f"Checksum differs for {name}")


BENCHMARK_README = """# Exact budgeted single-reveal scheduling benchmark

This standalone artifact uses synthetic scheduling graphs and no credentials or dataset assets. Install Python 3.11 and the included comparator lock file. Set PYTHONPATH to include generator-source, and append any separately installed comparator location. Matplotlib is only needed for publication figures in the repository.

Run `sha256sum -c SHA256SUMS` from the extracted root. Then run the following commands.

```sh
export PYTHONPATH="generator-source:${PYTHONPATH:-}"
python -m openvlharness.parsec_vl.research.gated_tail_budget_study freeze --protocol benchmark_protocol.json --out reproduced
python -m openvlharness.parsec_vl.research.gated_tail_budget_study witnesses --protocol benchmark_protocol.json --out reproduced
python generator-source/gated_tail_budgeted_verify.py reproduced
python -m openvlharness.parsec_vl.research.gated_tail_budget_study primary --protocol benchmark_protocol.json --out reproduced
python generator-source/gated_tail_budgeted_verify.py reproduced --reference-primary reference-results/frozen_validation/results.json
```

The first three commands are the smoke reproduction. The final two reproduce and compare all 5,376 exact objectives and 384 matched budget-intervention rows. Add `dynamic`, `scaling`, `controls`, or `workflows` as the study stage in place of `primary` to repeat the supporting benchmarks. Run `historical --history reference-results/historical/attempt1-reference.json` for the frozen archival records. The generated protocol and identity manifests follow the original artifact. Runtime-dependent time limits may vary with the machine. Use the independent audits and stop statuses when interpreting timing results.
"""


def portable_base(run, prefix):
    files={}
    bundle_source(files,prefix)
    files.update({f:(run/f).read_bytes() for f in FROZEN})
    files["requirements-comparator.txt"]=(DOC/"requirements-comparator.txt").read_bytes()
    files["THEORY.md"]=(DOC/"THEORY.md").read_bytes()
    files["ATTEMPT1_FOUNDATIONS.md"]=(DOC.parent/"gated_tail_closure/THEORY.md").read_bytes()
    files["benchmark-specification.md"]=(DOC/"BENCHMARK_SPECIFICATION.md").read_bytes()
    files["instance-schema.json"]=bytes_json(schema())
    files["benchmark-manifest.json"]=(run/"generation_manifest.json").read_bytes()
    readme = BENCHMARK_README
    if not prefix:
        readme = readme.replace("generator-source/", "").replace("generator-source:", ".:")
        readme = readme.replace("include generator-source", "include the extraction root")
    files["README.md"]=readme.encode()
    files["LICENSE"]=(ROOT/"LICENSE").read_bytes()
    for phase in PHASES:
        p=run/phase/"results.json"
        files[f"reference-results/{phase}/results.json"]=p.read_bytes()
    return files


def portable_archives(run,dest):
    benchmark=portable_base(run,"generator-source/")
    benchmark["reference-results/historical/attempt1-reference.json"]=(ROOT/
        "outputs/parsec_vl/icaps2027-closure/attempt1-20261202/historical/results.json").read_bytes()
    manifest=json.loads(benchmark["benchmark-manifest.json"])
    for name,cohorts in {
        "analytical-witnesses":("B1",),"frozen-instances":("B2",),"stress-instances":("B3",),
        "scaling-instances":("B5",),"workflow-instances":("B7",),"unsupported-instances":("capacity",),
    }.items():
        benchmark[f"{name}/index.json"]=bytes_json(
            {k:[{"name":r["instance"]["name"],"sha256":r["sha256"]} for r in manifest["populations"][k]] for k in cohorts})
    benchmark["unsupported-instances/controls.json"]=bytes_json(manifest["unsupported_controls"])
    for name in ("independent_audit.json","certificate_verification.json"):
        benchmark[f"verification/{name}"]=(run/name).read_bytes()
    pack_zip(dest/"benchmark-suite.zip",benchmark)

    review=portable_base(run,"")
    review["LITERATURE_MATRIX.md"]=(DOC/"LITERATURE_MATRIX.md").read_bytes()
    del review["reference-results/historical/results.json"]
    review["README.md"]=review["README.md"].replace(
        b"Run `historical --history reference-results/historical/attempt1-reference.json` for the frozen archival records. ",b"")
    for name in ("independent_audit.json","certificate_verification.json"):
        review[f"verification/{name}"]=(run/name).read_bytes()
    for p in (run/"figures").glob("*.pdf"):
        review[f"figures/{p.name}"]=p.read_bytes()
    for p in (run/"tables").glob("*.csv"):
        if "historical" not in p.name:
            review[f"tables/{p.name}"]=p.read_bytes()
    pack_zip(dest/"review-evidence.zip",review,anonymous=True)


def package(run, *, portable_only=False):
    run=run.resolve()
    science_identities(run)
    dest=run/"delivery"
    dest.mkdir(exist_ok=True)
    portable_archives(run,dest)
    if portable_only:
        return dest
    for name in ("REPORT.md","GATE_B.json","CLAIMS.json","REQUIREMENTS_ACCEPTANCE.json","NUMBERS_FREEZE.json","VERIFICATION.md"):
        if not (run/name).is_file():
            raise ValueError(f"Run requires completed publication evidence {name}")
    sources=source_files()
    add_source(dest/"source.zip",sources)
    source_paths=walk(run,("delivery",".matplotlib","provenance"))
    source_paths.extend(walk(DOC))
    source_paths.extend([
        ROOT/"docs/ICAPS2027_BUDGETED_CLOSURE_RESEARCH_REPORT.md",
        ROOT/"outputs/parsec_vl/icaps2027-closure/attempt1-20261202/historical/results.json",
        ROOT/"outputs/parsec_vl/icaps2027-closeout/run-20261202/tables/instance_certificates.csv",
    ])
    for path in sorted(set(source_paths)):
        if path.suffix in (".py",".sh",".log",".md",".json",".csv",".txt"):
            verify_no_secrets(str(path.name),path.read_bytes())
    with tar_open(dest/"research-evidence.tar.gz","w:gz",compresslevel=6) as tf:
        for path in sorted(set(source_paths)):
            tf.add(path,arcname=path.relative_to(ROOT),recursive=False,
                   filter=lambda info: normalize_owner(info))
    with tar_open(dest/"research-evidence.tar.gz","r:gz") as tf:
        names=tf.getnames()
        if len(names)!=len(set(names)) or any(PurePosixPath(x).is_absolute() for x in names):
            raise ValueError("Evidence archive has duplicate or unsafe names")
    save(dest/"environment.json",json.loads((run/"environment.json").read_text()))
    (dest/"SHA256SUMS").write_text("".join(f"{sha(dest/name)}  {name}\n" for name in ARCHIVES))
    print(f"Packaged {len(sources)} source files and {len(set(source_paths))} research evidence members",flush=True)
    return dest


def normalize_owner(info):
    info.uid=info.gid=0
    info.uname=info.gname=""
    return info


if __name__=="__main__":
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run",type=Path)
    parser.add_argument("--portable-only",action="store_true")
    args=parser.parse_args()
    package(args.run,portable_only=args.portable_only)
