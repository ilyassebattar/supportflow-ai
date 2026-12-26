"""Independent synthetic holdout. No tuning on these results."""

import json, time, platform, statistics
import numpy as np
from sklearn.metrics import f1_score, confusion_matrix
from sklearn.linear_model import LogisticRegression
import intelligence as ia
from corpus import TEST, VAL, FAQ, CASES, CATS


def evaluate():
    test = [s for group in TEST for s in group]
    labels = [i for i, g in enumerate(TEST) for _ in g]
    assert len(set(map(ia.norm, ia.X + VAL + test))) == len(ia.X + VAL + test)
    info = {
        "machine": platform.processor(),
        "encoder": ia.VERSION,
        "train": len(ia.X),
        "validation": len(VAL),
        "test": len(test),
        "classes": CATS,
    }
    compact = LogisticRegression(C=15, class_weight="balanced").fit(
        [ia.embed(x) for x in ia.X], ia.Y
    )
    for name, fn in [
        ("TF-IDF", ia.clf.predict),
        (ia.VERSION, lambda xx: compact.predict([ia.embed(x) for x in xx])),
    ]:
        pred = fn(test)
        info[name] = {
            "validation_correct": int(sum(fn(VAL) == np.arange(5))),
            "macro_f1": round(f1_score(labels, pred, average="macro"), 4),
            "matrix": confusion_matrix(labels, pred).tolist(),
            "errors": [
                dict(text=t, expected=CATS[y], predicted=CATS[p])
                for t, y, p in zip(test, labels, pred)
                if y != p
            ],
        }
    rows = [
        dict(
            id=i,
            title=t,
            passage=p,
            visibility="Public",
            version=1,
            encoder=ia.VERSION,
            embedding=json.dumps(ia.embed(t + " " + p).tolist()),
        )
        for i, (t, p) in enumerate(FAQ[:-1])
    ]
    cases = []
    for q, i in CASES:
        tic = time.perf_counter()
        ans, refs = ia.draft(q, rows)
        ms = round(1000 * (time.perf_counter() - tic), 2)
        found = refs[0]["id"] if ans else None
        cases.append(
            dict(
                question=q,
                expected=i,
                result=found,
                correct=found == i,
                ms=ms,
                answer=ans,
            )
        )
    info["retrieval_correct"] = sum(v["correct"] for v in cases)
    info["p90_ms"] = round(float(np.percentile([v["ms"] for v in cases], 90)), 2)
    info["cases"] = cases
    return info


if __name__ == "__main__":
    result = evaluate()
    with open("docs/evaluation.json", "w", encoding="utf8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    print({k: v for k, v in result.items() if k != "cases"})
    print([(q["expected"], q["result"]) for q in result["cases"]])
