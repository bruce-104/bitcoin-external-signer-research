"""Check the disclosed aggregate results using only the Python standard library."""
import csv
import hashlib
from collections import Counter
from pathlib import Path

root = Path(__file__).resolve().parent
data = root / "results"

def check(cond, reason):
    if not cond:
        raise ValueError(reason)

def table(prefix, count):
    path, = data.glob(prefix + "-*.csv")
    with path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    check(len(rows)==count, prefix)
    return rows

def alternate(row):
    return {row["route"],row["restart"]}=={"ipc","command"}

for item in (root/"SHA256SUMS").read_text().splitlines():
    digest, name = item.split("  ", 1)
    path = (root/name).resolve()
    check(path.is_relative_to(root) and hashlib.sha256(path.read_bytes()).hexdigest()==digest, name)

rows = table("01",135)
check(all(x["result"]=="PASS" for x in rows),"discovery summary")
for route in ("command","ipc"):
    cases = {r["case"]:r for r in rows if r["group"]=="new" and r["route"]==route}
    check(len(cases)==32,route)
    for key in ("mixed","mixed-reversed"):
        check(cases[key]["discovery"]=="incomplete" and cases[key]["visible"]=="1",key)
    for key,code in [("partial-create","-1"),("partial-display","-1"),("partial-sign","-25")]:
        check(cases[key]["rpc_error"]==code and cases[key]["device_calls"]=="0",key)
    check(cases["explicit-sign-after-rescan"]["device_calls"]=="1","rescan")
print("135 wallet/discovery checks. All six partial operations stopped. Both fresh signing controls ran.")

sign = table("02",40)
check(Counter(r["scenario"] for r in sign)==dict.fromkeys(["success","decline","before","after"],10),"groups")
for r in sign:
    if r["scenario"] in ("before","after"):
        check(r["sign_requests"]=="1" and r["restart_sign_calls"]=="0","dispatch count")
        check(r["signature_produced"]==str(r["scenario"]=="after"),"device state")
        check(r["returned_to_wallet"]=="False" and "outcome unknown" in r["outcome"],"unknown")
print("20 lost signer replies. 10 signed fixture responses produced, 0 automatic signing requests on restart.")

receipts = table("03",28)
miss = [r for r in receipts if "unread" in r["case"]]
check(len(miss)==8,"client loss")
for r in miss:
    normal, = [x for x in receipts if x["route"]==r["route"] and x["case"]==r["case"][:2]+"-normal"]
    check(alternate(r) and r["requests"]=="1" and r["result_sha256"] and
          r["result_sha256"]==normal["result_sha256"],"receipt parity")
print("Eight unread client replies matched the normal result digests with one request per case.")

wallet = table("04",36)
check(all(x["repeat"]==x["alternate_encoding"]=="held" for x in wallet),"wallet repeats")
check(sum(x["client"]=="older_than_retirement" and x["wallet_receipt"]=="complete" for x in wallet)==4,"retired")
paired = table("05",32)
stale = [r for r in paired if int(r["saved"])<int(r["current"])]
check(len(stale)==20 and all(r["decision"]=="hold" and r["receipt_reads"]=="0" for r in stale),"stale")
print("Four older backups returned retired results. All 20 stale paired checks stopped before receipt lookup.")

delay = table("06",16)
check(Counter(x["decision"] for x in delay)=={"hold":8,"recovered":8},"delayed outcomes")
check(all(alternate(x) and x["recovery_provider_calls"]==x["service_restarts"]=="0" and
          x["receipt_before_reply"]==x["receipt_after_reply"] for x in delay),"delay parity")
print("16 delays. Eight holds, eight recoveries, no change after delivery.")

withdraw = table("07",8)
check(Counter(x["stop"] for x in withdraw)=={"reservation":4,"completion":4},"stop points")
for r in withdraw:
    check(alternate(r) and r["service_restarts"]==r["repeat_signer_calls"]==r["signer_calls_during_withdrawal"]=="0","withdrawal")
    check(r["epoch_before"]==r["epoch_after_withdrawal"] and r["repeat_encodings_held"]=="2","position")
    check(int(r["initial_signing_before_stop"])+int(r["explicit_new_submission"])==1,"total requests")
for name,n in (("unit",26),("live",8),("intent",14)):
    log = (data/(name+".log")).read_text()
    check(f"Ran {n} tests" in log and log.strip().endswith("OK"),name)
print("Eight withdrawals. Zero repeat calls. 48 local test results recorded.")
