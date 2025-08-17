import pandera as pa
import pandas as pd

# Use DataFrameSchema for broad compatibility
schema = pa.DataFrameSchema(
    {
        "estimated_hours": pa.Column(float, checks=pa.Check.ge(0)),
        "complexity": pa.Column(int, checks=[pa.Check.ge(1), pa.Check.le(5)]),
        "urgency": pa.Column(int, checks=[pa.Check.ge(1), pa.Check.le(5)]),
        "priority": pa.Column(int, checks=[pa.Check.ge(1), pa.Check.le(5)]),
    },
    strict=True,
)

def validate_training_df(df: pd.DataFrame) -> pd.DataFrame:
    return schema.validate(df, lazy=True)