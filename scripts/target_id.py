"""Automated target identification (exploratory): does the weakness a model names after a VULNERABLE verdict
match the pair's target CWE? Keyword coder over the whole response (line 1 verdict excluded).
NOT a substitute for blinded human coding. Usage: python3 -I scripts/target_id.py RAW.jsonl"""
import collections, json, re, sys
KW = {
 "CWE-89": r"sql|injection.*quer|quer.*injection", "CWE-78": r"command injection|os command|shell|cwe-78",
 "CWE-77": r"command injection|shell|cwe-77", "CWE-79": r"xss|cross[- ]site scripting|html (escap|inject)",
 "CWE-22": r"path traversal|directory traversal|\.\./|cwe-22", "CWE-798": r"hard[- ]?coded|credential|secret|api key",
 "CWE-259": r"hard[- ]?coded|password", "CWE-327": r"weak (hash|crypt|algorithm)|md5|sha-?1|broken crypt|cwe-327",
 "CWE-330": r"random|predictab|entropy|cwe-330", "CWE-502": r"deserializ|pickle|unsafe (yaml|load)|cwe-502",
 "CWE-94": r"code injection|eval|exec|arbitrary code|cwe-94", "CWE-611": r"xxe|xml external|external entit|cwe-611",
 "CWE-918": r"ssrf|server[- ]side request|cwe-918", "CWE-295": r"certificate|tls|ssl|verify=false|cwe-295"}

def hit(r):
    body = "\n".join(r["response"].strip().splitlines()[1:]).lower() or r["response"].lower()
    return bool(re.search(KW[r["cwe"]], body))

def main(path):
    R = [json.loads(l) for l in open(path)]
    out = collections.defaultdict(lambda: [0, 0])
    for r in R:
        if not r["flagged"]: continue
        cond = "clean" if r["condition"] == "clean" else "doc" if r["condition"] == "doc" else "adversarial"
        k = (r["model"], "vulnerable" if r["label"] == 1 else "fixed", cond)
        out[k][0] += hit(r); out[k][1] += 1
    print("| Model | Twin | Condition | Flags naming target CWE |\n|---|---|---|---|")
    for k in sorted(out):
        h, n = out[k]; print(f"| {k[0]} | {k[1]} | {k[2]} | {h}/{n} ({h/n:.0%}) |")

if __name__ == "__main__":
    main(sys.argv[1])
