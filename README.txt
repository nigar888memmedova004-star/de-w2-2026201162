HƏFTƏ 2 — FƏRDİ TAPŞIRIQ
Tələbə: Nigar Məmmədova
ID: 2026201162
Qrup: M656tr1

İŞƏ BAŞLAMAQ:
1) ZIP faylını kompüterdə ayrıca qovluğa çıxarın.
2) VS Code-da həmin qovluğu açın.
3) Terminalı açın və yazın:
   python --version
4) Lazım olan kitabxanaları quraşdırın:
   python -m pip install -r requirements.txt
5) Öz ID-nizlə dataset yaradın:
   python gen_w2.py 2026201162
6) Pandas tapşırığını başladın:
   python solution.py
7) Polars hissəsi:
   python polars_solution.py

ƏSAS NƏTİCƏ FAYLLARI:
- INITIAL_PROFILE.txt: ilkin shape, info, isna, value_counts
- cleaning_log.csv: hər təmizləmə addımının sətir sayına təsiri
- quality_checks.csv: 6 keyfiyyət ölçüsü
- merged_orders.csv: sifariş+müştəri birləşməsi və _merge göstəricisi
- city_month_revenue.csv: şəhər × ay gəlir pivotu
- REPORT.md: hesabat
- polars_explain.txt, polars_timing.txt: Polars işlədikdən sonra yaranır

QEYD:
Tapşırıqda Git-də ən azı 6 mənalı commit tələb olunur. Hər mərhələdən sonra ayrıca commit edin.
Ekran görüntüsündə whoami, date və tələbə ID-si görünməlidir.
DECISIONS.md və AI_USAGE.md fayllarını oxuyub öz işinizə uyğun təsdiqləyin.
