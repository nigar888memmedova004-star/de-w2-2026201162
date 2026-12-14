# Həftə 2 — Çirkli datanın təmizlənməsi

**Tələbə:** Nigar Məmmədova  
**ID:** 2026201162  
**Qrup:** M656tr1

## Başlanğıc və yekun sətir sayı
- Müştərilər: ilkin 2182, təmizlənmiş 2162.
- Sifarişlər: ilkin 61517, təmizlənmiş 60580.
- Hər təmizləmə addımının təsiri `cleaning_log.csv` faylındadır.

## Birləşdirmə
- Müştərisi tapılmayan sifariş sayı: **828**.
- Bu sifarişlər audit üçün birləşdirilmiş faylda saxlanıldı (`left_only`); şəhər gəlir pivotuna daxil edilmədi, çünki şəhər məlum deyil.

## Analitik nəticələr
- 1-ci və 2-ci sifariş arasındakı günlərin medianası: **9.0 gün** (2192 müştəri).
- Ən yüksək gəlir: **2026-03**, **Sumqayıt**, məbləğ **196415.64**.
- Şəhər × ay pivotu `city_month_revenue.csv` faylındadır (yalnız completed sifarişlər).

## Outlier qərarı
- IQR qaydasına görə yuxarı hədd: **112.82**; bu həddi aşan sifariş sayı: **3822**.
- Bu yüksək müsbət məbləğlər generator tərəfindən qəsdən yaradılıb. Mənbə təsdiqi olmadan silmək əvəzinə saxlanıldı və ayrıca qeyd edildi.

## Qeyd
- Pandas/Polars müqayisəsi üçün `polars_solution.py` faylını işlədin. Polars quraşdırılmayıbsa `pip install polars` edin; ölçmələr və `explain()` çıxışı ayrıca yaradılacaq.
