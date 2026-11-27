import pandas as pd
import pytest
from experimint.campaign import estimate, ARMS


def test_every_assigned_nonbuyer_counts():
    df = pd.DataFrame(
        {"segment": sum(([a] * 50 for a in ARMS), []), "conversion": ([1] * 10 + [0] * 40) * 3}
    )
    result = estimate(df)
    assert result["treatment"] == 100 and result["effect"] == 0
    for col, value in [("conversion", 2), ("segment", "missing")]:
        broken = df.copy()
        broken.loc[0, col] = value
        with pytest.raises(ValueError):
            estimate(broken)
