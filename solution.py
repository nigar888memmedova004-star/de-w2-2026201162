from pathlib import Path
import re, json, time, statistics
import pandas as pd

SID = 2026201162
BASE = Path(__file__).resolve().parent
CUSTOMERS_FILE = BASE / f"customers_{SID}.jsonl"
ORDERS_FILE = BASE / f"orders_{SID}.csv"

def city_clean(x):
    if pd.isna(x): return pd.NA
    s = str(x).strip().casefold()
    aliases = {
        "baki":"Bakı", "baku":"Bakı",
        "gəncə":"Gəncə", "gence":"Gəncə", "ganja":"Gəncə",
        "sumqayıt":"Sumqayıt", "sumgait":"Sumqayıt",
        "lənkəran":"Lənkəran", "lankaran":"Lənkəran"
    }
    return aliases.get(s, str(x).strip())

def phone_clean(x):
    digits = re.sub(r"\D", "", str(x))
    if digits.startswith("994"): digits = digits[3:]
    return "+994" + digits if len(digits) == 9 and digits.startswith(("50","55")) else pd.NA

def main():
    log = []
    customers = pd.read_json(CUSTOMERS_FILE, lines=True)
    orders = pd.read_csv(ORDERS_FILE, dtype={"order_date":"string","status":"string"})

    # İlkin profil
    with open(BASE/"INITIAL_PROFILE.txt","w",encoding="utf-8") as f:
        f.write("MÜŞTƏRİLƏR\n")
        f.write(f"shape: {customers.shape}\n")
        f.write("info:\n"+customers.dtypes.to_string()+"\n")
        f.write("isna().sum():\n"+customers.isna().sum().to_string()+"\n")
        f.write("city.value_counts():\n"+customers.city.value_counts(dropna=False).to_string()+"\n")
        f.write("email.value_counts():\n"+customers.email.value_counts(dropna=False).head(15).to_string()+"\n\n")
        f.write("SİFARİŞLƏR\n")
        f.write(f"shape: {orders.shape}\n")
        f.write("info:\n"+orders.dtypes.to_string()+"\n")
        f.write("isna().sum():\n"+orders.isna().sum().to_string()+"\n")
        for col in ["status","order_date"]:
            f.write(f"{col}.value_counts():\n"+orders[col].value_counts(dropna=False).to_string()+"\n")

    # Müştəri cədvəli
    n0=len(customers)
    customers=customers.drop_duplicates(subset=["customer_id"],keep="first").copy()
    log.append(["Müştəri dublikatları",n0,len(customers),n0-len(customers),"customer_id unikal olmalıdır; təkrar sətrlər bir müştərini iki dəfə saydırardı."])
    customers["city"]=customers["city"].map(city_clean)
    customers["email"]=customers["email"].astype("string").str.strip().replace("",pd.NA)
    customers["phone"]=customers["phone"].map(phone_clean)

    # Sifariş cədvəli
    n0=len(orders)
    orders=orders.drop_duplicates(subset=["order_id"],keep="first").copy()
    log.append(["Sifariş dublikatları",n0,len(orders),n0-len(orders),"order_id təkrarları eyni sifarişin gəlirə iki dəfə daxil olmasına səbəb olar."])

    n0=len(orders)
    orders["amount"]=pd.to_numeric(orders["amount"],errors="coerce")
    orders=orders[orders.amount.notna()].copy()
    log.append(["Rəqəm olmayan məbləğlər",n0,len(orders),n0-len(orders),"N/A məbləği gəlir hesablamasına daxil edilə bilməz; sıfırla doldurulmadı."])

    n0=len(orders)
    orders=orders[orders.amount>0].copy()
    log.append(["Mənfi və sıfır məbləğlər",n0,len(orders),n0-len(orders),"Mənfi satış məbləği etibarsızdır; müsbət satış kimi qəbul edilmədi."])

    n0=len(orders)
    orders["order_date"]=pd.to_datetime(orders["order_date"],format="%d.%m.%Y",errors="coerce")
    orders=orders[orders.order_date.notna()].copy()
    log.append(["Oxunmayan tarixlər",n0,len(orders),n0-len(orders),"Tarix çevrilməzsə ay üzrə hesabat qurmaq mümkün deyil."])

    n0=len(orders)
    orders=orders[orders.order_date<=pd.Timestamp("2026-12-31")].copy()
    log.append(["Gələcək tarixli sifarişlər",n0,len(orders),n0-len(orders),"Tapşırığın data dövrü 2026-dır; 2027 tarixi bu dövrə aid deyil."])

    orders["status"]=orders["status"].astype("string").str.strip().str.casefold()
    orders["month"]=orders["order_date"].dt.to_period("M").astype(str)

    # Altı keyfiyyət ölçüsü üçün yoxlama və jurnal
    duplicate_customer_count = int(pd.read_json(CUSTOMERS_FILE,lines=True).duplicated("customer_id").sum())
    duplicate_order_count = int(pd.read_csv(ORDERS_FILE).duplicated("order_id").sum())
    quality = [
      ["Tamlıq","email sahəsində boş dəyərlər",int(customers.email.isna().sum()),"Boş email saxlanıldı; məcburi olmayan əlaqə məlumatıdır."],
      ["Unikallıq","təkrar customer_id (xam)",duplicate_customer_count,"Təkrar müştəri sətirləri saxlanılmadı."],
      ["Düzgünlük","mənfi/N/A məbləğ və çevrilməyən tarix", "yuxarıdakı cleaning_log.csv-də ayrıca sayılır","Etibarsız maliyyə və tarix dəyərləri çıxarıldı."],
      ["Ardıcıllıq","şəhər və status yazılış fərqləri","Bakı/BAKU/baki; completed/Completed","Şəhər və status adları vahid formaya gətirildi."],
      ["Vaxtında olma","2027-ci ilə düşən sifarişlər","yuxarıdakı cleaning_log.csv-də ayrıca sayılır","2026 dövründən sonrakı sifarişlər çıxarıldı."],
      ["Dəqiqlik","məbləğ outlier-ləri","REPORT.md-də IQR ilə hesablanır","Kəskin yüksək müsbət dəyərlər yoxlanıldı, avtomatik silinmədi."]
    ]
    pd.DataFrame(quality,columns=["keyfiyyət_ölçüsü","problem","say_və_nümunə","qərar"]).to_csv(BASE/"quality_checks.csv",index=False,encoding="utf-8-sig")
    pd.DataFrame(log,columns=["addım","əvvəl_sətir","sonra_sətir","təsir_edən_sətir","səbəb"]).to_csv(BASE/"cleaning_log.csv",index=False,encoding="utf-8-sig")

    # Birləşdirmə: müştəri cədvəlində customer_id unikal olduğuna görə many_to_one
    merged=orders.merge(customers,on="customer_id",how="left",validate="many_to_one",indicator=True)
    unmatched=merged[merged["_merge"]=="left_only"].copy()
    merged.to_csv(BASE/"merged_orders.csv",index=False,encoding="utf-8-sig")

    completed=merged[(merged.status=="completed") & (merged.city.notna())].copy()
    pivot=pd.pivot_table(completed,index="city",columns="month",values="amount",aggfunc="sum",fill_value=0)
    pivot.to_csv(BASE/"city_month_revenue.csv",encoding="utf-8-sig")

    sorted_orders=merged.sort_values(["customer_id","order_date","order_id"])
    first_two=sorted_orders.groupby("customer_id").head(2)
    gaps=first_two.groupby("customer_id")["order_date"].agg(
        lambda s: (s.iloc[1]-s.iloc[0]).days if len(s)==2 else None
    ).dropna()
    median_gap=float(gaps.median()) if len(gaps) else None

    city_month=completed.groupby(["city","month"],as_index=False)["amount"].sum()
    top=city_month.sort_values("amount",ascending=False).head(1)

    q1,q3=orders.amount.quantile([.25,.75])
    upper=q3+1.5*(q3-q1)
    outliers=int((orders.amount>upper).sum())

    with open(BASE/"REPORT.md","w",encoding="utf-8") as f:
        f.write("# Həftə 2 — Çirkli datanın təmizlənməsi\n\n")
        f.write("**Tələbə:** Nigar Məmmədova  \n**ID:** 2026201162  \n**Qrup:** M656tr1\n\n")
        f.write("## Başlanğıc və yekun sətir sayı\n")
        f.write(f"- Müştərilər: ilkin {len(pd.read_json(CUSTOMERS_FILE,lines=True))}, təmizlənmiş {len(customers)}.\n")
        f.write(f"- Sifarişlər: ilkin {sum(1 for _ in open(ORDERS_FILE,encoding='utf-8'))-1}, təmizlənmiş {len(orders)}.\n")
        f.write("- Hər təmizləmə addımının təsiri `cleaning_log.csv` faylındadır.\n\n")
        f.write("## Birləşdirmə\n")
        f.write(f"- Müştərisi tapılmayan sifariş sayı: **{len(unmatched)}**.\n")
        f.write("- Bu sifarişlər audit üçün birləşdirilmiş faylda saxlanıldı (`left_only`); şəhər gəlir pivotuna daxil edilmədi, çünki şəhər məlum deyil.\n\n")
        f.write("## Analitik nəticələr\n")
        f.write(f"- 1-ci və 2-ci sifariş arasındakı günlərin medianası: **{median_gap} gün** ({len(gaps)} müştəri).\n")
        if len(top):
            r=top.iloc[0]
            f.write(f"- Ən yüksək gəlir: **{r['month']}**, **{r['city']}**, məbləğ **{r['amount']:.2f}**.\n")
        f.write("- Şəhər × ay pivotu `city_month_revenue.csv` faylındadır (yalnız completed sifarişlər).\n\n")
        f.write("## Outlier qərarı\n")
        f.write(f"- IQR qaydasına görə yuxarı hədd: **{upper:.2f}**; bu həddi aşan sifariş sayı: **{outliers}**.\n")
        f.write("- Bu yüksək müsbət məbləğlər generator tərəfindən qəsdən yaradılıb. Mənbə təsdiqi olmadan silmək əvəzinə saxlanıldı və ayrıca qeyd edildi.\n\n")
        f.write("## Qeyd\n- Pandas/Polars müqayisəsi üçün `polars_solution.py` faylını işlədin. Polars quraşdırılmayıbsa `pip install polars` edin; ölçmələr və `explain()` çıxışı ayrıca yaradılacaq.\n")

    print("İş tamamlandı.")
    print("Müştərilər:",len(customers),"Sifarişlər:",len(orders),"Tapılmayan müştəri:",len(unmatched))
    print("1-ci və 2-ci sifariş medianası:",median_gap)
    if len(top): print("Ən yüksək gəlir ay/şəhər:",top.iloc[0]["month"],top.iloc[0]["city"],round(top.iloc[0]["amount"],2))
    print("Yaradıldı: INITIAL_PROFILE.txt, cleaning_log.csv, quality_checks.csv, merged_orders.csv, city_month_revenue.csv, REPORT.md")

if __name__=="__main__": main()
