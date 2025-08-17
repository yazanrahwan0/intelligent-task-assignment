
import random, pandas as pd
from .db import tasks_col, logs_col
from .model import train_model
from .validation import validate_training_df

def _gen(n=200):
    data = []
    for _ in range(n):
        est = round(random.uniform(0.5, 40), 2)
        comp = random.randint(1, 5)
        urg = random.randint(1, 5)
        # synthetic target
        score = urg*0.5 + comp*0.3 + (1 if est < 8 else -0.2)
        priority = max(1, min(5, int(round(score))))
        data.append({"estimated_hours": est, "complexity": comp, "urgency": urg, "priority": priority})
    return pd.DataFrame(data)

def main():
    df = _gen(400)
    df = validate_training_df(df)
    # store as training set in logs
    logs_col.insert_one({"type": "seed_training_data", "rows": len(df)})
    res = train_model(df)
    # store some tasks
    docs = []
    for _, row in df.sample(40, random_state=0).iterrows():
        docs.append({
            "title": f"Task {_}",
            "description": "Auto-seeded task",
            "estimated_hours": float(row.estimated_hours),
            "complexity": int(row.complexity),
            "urgency": int(row.urgency),
            "owner": None,
            "priority": int(row.priority)
        })
    if docs:
        tasks_col.insert_many(docs)
    print("Seeded training data, model, and sample tasks.", res)

if __name__ == "__main__":
    main()
