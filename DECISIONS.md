# Qərar jurnalı

1. **Təkrar customer_id:** ilk sətri saxlayıb eyni ID-li təkrarları sildim. Alternativ: hamısını saxlamaq; rədd etdim, çünki müştəri sayını və join nəticəsini şişirdər.
2. **Təkrar order_id:** ilk sətri saxladım. Alternativ: təkrarları ayrıca sifariş saymaq; rədd etdim, çünki generator təkrar sətir yaradır və gəlir iki dəfə hesablana bilər.
3. **Boş email:** boş email-ləri saxladım. Alternativ: müştərini silmək; rədd etdim, çünki email əsas açar deyil və digər müştəri məlumatı yararlıdır.
4. **N/A və mənfi məbləğ:** rəqəmə çevrilməyən və müsbət olmayan məbləğli sifarişləri gəlir analizindən çıxardım. Alternativ: N/A-nı 0 yazmaq; rədd etdim, çünki naməlum məbləğ sıfır satış demək deyil.
5. **Şəhər/status yazılışı:** eyni şəhər adlarını və statusları vahid formaya gətirdim. Alternativ: fərqli yazılışları ayrı kateqoriya saxlamaq; rədd etdim, çünki hesabat parçalanar.
6. **Yüksək məbləğlər (outlier):** IQR ilə işarələdim, amma avtomatik silmədim. Alternativ: hamısını silmək; rədd etdim, çünki böyük məbləğ real sifariş də ola bilər və mənbə təsdiqi yoxdur.
