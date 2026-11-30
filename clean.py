# Self-assessment
# 1. Filling a missing quantity feels most ambiguous. I would check the original
#    invoice and typical order size for that product before estimating units.
# 2. The comments explain which fields identify an order, how missing counts
#    are estimated, and why returns and placeholder quantities are treated differently.
# 3. The median order was only three units, yet one quantity reached 9,999.
#    A few placeholder entries can make normal orders look much larger on average.

from pathlib import Path
import pandas as pd

data = Path(__file__).resolve().parent / "data"

# 1. Of 4,800 rows, 31 lack an order ID and 25 lack an order date.
#    Quantity Sold is missing in 94 rows. Unit Price contains currency text
#    and needs a numeric type before it can be used to calculate revenue.
df = pd.read_csv(data / "messy_sales.csv")
df.info()
print(df.isnull().sum())

# 2. Consistent names make column selections easier to repeat.
df.columns = df.columns.str.lower().str.replace(" ", "_", regex=False)
print(df.columns.tolist())

# 3. Without an ID or date, a sale cannot be traced to an order and period.
print("Before dropping missing identifiers", df.shape)
df = df.dropna(subset=["order_id", "order_date"]).copy()
print("After dropping missing identifiers", df.shape)
# Estimate the few missing counts using the mean of recorded, plausible counts.
# Exclude the known placeholder from the estimate and round to whole units.
qty = df["quantity_sold"]
df["quantity_sold"] = qty.fillna(round(qty[qty != 9999].mean()))
# Unknown customers and regions stay missing so no sale is attributed by guesswork.
print(df.isnull().sum())

# 4. Report what default date parsing misses. Recover valid alternate formats
#    before dropping entries whose date still cannot identify a sales period.
dates = pd.to_datetime(df["order_date"], errors="coerce")
print("Dates coerced to NaT on first pass", dates.isna().sum())
dates = dates.fillna(pd.to_datetime(df["order_date"][dates.isna()], format="mixed", errors="coerce"))
df["order_date"] = dates
print("Unusable dates", dates.isna().sum())
df = df.dropna(subset=["order_date"]).copy()
df["unit_price"] = df["unit_price"].str.replace(r"[$,]", "", regex=True).astype(float)
df["quantity_sold"] = df["quantity_sold"].astype(int)
df["revenue"] = (df["unit_price"] * df["quantity_sold"]).round(2)
print(df.dtypes)

# 5. Counting the same transaction twice would overstate sales.
print("Duplicate rows", df.duplicated().sum())
df = df.drop_duplicates()
print("After removing duplicates", df.shape)

# 6. A maximum of 9,999 units versus a median of three points to a data-entry
#    placeholder. Negative revenue represents refunds and belongs in net sales.
print(df.describe())
df = df.loc[df["quantity_sold"] != 9999]

# 7. CSV stores dates as text, so Lab 15 needs parse_dates when loading sales.
output = data / "clean_sales.csv"
df.to_csv(output, index=False)
pd.read_csv(output).info()
clean = pd.read_csv(output, parse_dates=["order_date"])
clean.info()
print("Final shape", clean.shape)
