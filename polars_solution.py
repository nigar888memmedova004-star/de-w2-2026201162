# Pandas ilə eyni təmizləmə + şəhər/ay gəlir pivotu: Polars Lazy API
from pathlib import Path
import time, statistics
import polars as pl

SID=2026201162
BASE=Path(__file__).resolve().parent
C=BASE/f"customers_{SID}.jsonl"
O=BASE/f"orders_{SID}.csv"

def run():
    cust=(pl.scan_ndjson(C)
      .unique(subset=["customer_id"],keep="first")
      .with_columns([
        pl.col("city").str.strip_chars().str.to_lowercase().replace({
          "baki":"Bakı","baku":"Bakı","gəncə":"Gəncə","gence":"Gəncə","ganja":"Gəncə",
          "sumqayıt":"Sumqayıt","sumgait":"Sumqayıt","lənkəran":"Lənkəran","lankaran":"Lənkəran"
        }).alias("city")
      ]))
    ords=(pl.scan_csv(O, infer_schema_length=10000)
      .unique(subset=["order_id"],keep="first")
      .with_columns([
        pl.col("amount").cast(pl.Float64,strict=False),
        pl.col("order_date").str.strptime(pl.Date,"%d.%m.%Y",strict=False),
        pl.col("status").str.to_lowercase().str.strip_chars()
      ])
      .filter(pl.col("amount").is_not_null() & (pl.col("amount")>0))
      .filter(pl.col("order_date").is_not_null())
      .filter(pl.col("order_date")<=pl.date(2026,12,31))
    )
    query=(ords.join(cust,on="customer_id",how="left",validate="m:1")
      .filter(pl.col("status")=="completed")
      .with_columns(pl.col("order_date").dt.strftime("%Y-%m").alias("month"))
      .group_by(["city","month"])
      .agg(pl.col("amount").sum().alias("revenue"))
      .sort(["city","month"]))
    return query

if __name__=="__main__":
    q=run()
    print("Optimized lazy plan:")
    plan=q.explain(optimized=True)
    print(plan)
    (BASE/"polars_explain.txt").write_text(plan,encoding="utf-8")
    times=[]
    result=None
    for _ in range(3):
        t=time.perf_counter()
        result=q.collect()
        times.append(time.perf_counter()-t)
    result.write_csv(BASE/"polars_city_month_revenue.csv")
    avg=statistics.mean(times)
    (BASE/"polars_timing.txt").write_text(
      "3 ölçmə (saniyə): "+", ".join(f"{x:.6f}" for x in times)+
      f"\nOrta: {avg:.6f}\n",encoding="utf-8")
    print("3 ölçmə:",times,"Orta:",avg)
    print(result)
