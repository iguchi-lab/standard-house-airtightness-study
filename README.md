# 標準住宅の断熱・気密性能と空調・換気方式の比較

vtsimNXで標準住宅の5方式を比較しました。各方式は断熱等級4〜7 × 公称C値6水準の年間24条件、全体で120条件です。

| 方式 | 空調 | 断熱 | 換気の熱回収 | 年間計算 | 条件・資料 | 年間集計 | 年間・週間の閲覧 |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| ① | 全館 | 基礎 | なし | 24/24 | [条件・資料](central-ac-foundation/README.md) | [年間CSV](central-ac-foundation/annual_results.csv) | [閲覧用ZIP](reports/standard_house_reports.zip?raw=true) |
| ② | 個別 | 床 | なし | 24/24 | [条件・資料](individual-ac/README.md) | [年間CSV](individual-ac/annual_results.csv) | [閲覧用ZIP](individual-ac/individual_ac_reports.zip?raw=true) |
| ③ | 個別 | 基礎 | なし | 24/24 | [条件・資料](individual-ac-foundation/README.md) | [年間CSV](individual-ac-foundation/annual_results.csv) | [閲覧用ZIP](individual-ac-foundation/individual_ac_foundation_reports.zip?raw=true) |
| ④ | 個別 | 基礎 | 全熱交換 | 24/24 | [条件・資料](individual-ac-foundation-erv/README.md) | [年間CSV](individual-ac-foundation-erv/annual_results.csv) | [閲覧用ZIP](individual-ac-foundation-erv/foundation_erv_results.zip?raw=true) |
| ⑤ | 全館 | 基礎 | 全熱交換 | 24/24 | [条件・資料](central-ac-foundation-erv/README.md) | [年間CSV](central-ac-foundation-erv/annual_results.csv) | [閲覧用ZIP](central-ac-foundation-erv/central_erv_vs_individual_results.zip?raw=true) |

各ZIPは展開してHTMLをブラウザで開きます。①の[主要8室の週間箱ひげ図](reports/weekly_room_boxplots.zip?raw=true)は別ZIPです。

## 年間負荷・消費電力量の等高線図

横軸・縦軸はC値とUA値です。元の画像は各方式の資料にも残しています。

| 方式 | 暖房・冷房・暖冷房合計負荷 | 空調消費電力量 |
| --- | --- | --- |
| ① 全館空調・基礎断熱 | [負荷の等高線図](reports/annual_load_contours_grid.png) | [消費電力量の等高線図](reports/electricity_contours.png) |
| ② 個別空調・床断熱 | [負荷の等高線図](individual-ac/annual_load_contours.png) | [消費電力量の等高線図](individual-ac/annual_electricity_contours.png) |
| ③ 個別空調・基礎断熱 | [負荷の等高線図](individual-ac-foundation/annual_load_contours.png) | [消費電力量の等高線図](individual-ac-foundation/annual_electricity_contours.png) |
| ④ 個別空調・基礎断熱・全熱交換換気 | 未掲載 | 未掲載 |
| ⑤ 全館空調・基礎断熱・全熱交換換気 | 未掲載 | 未掲載 |

## 5方式を横並びで比較

[全120条件の年間CSV（共通形式）](comparison/annual_results.csv)では、断熱等級・C値ごとに①〜⑤を並べています。暖房顕熱、冷房顕熱・潜熱、暖冷房合計負荷と空調消費電力量を同じ列で比較できます。

[代表条件の比較表と指標の定義](comparison/README.md) · [④と③の年間比較CSV](comparison/annual_04_vs_03.csv) · [⑤と③の年間比較CSV](comparison/annual_05_vs_03.csv)

## 共通条件と比較上の注意

- 公称C値は 0.00 / 0.30 / 0.59 / 1.19 / 2.37 / 4.74 cm²/m²。年間評価時間は各8,760時間、最寒週（2月19〜25日）・最暑週（7月27日〜8月2日）は各168時間です。
- 等級4〜7のUA値は、基礎断熱（①③④⑤）が 0.89 / 0.65 / 0.50 / 0.39 W/(m²·K)、床断熱（②）が 0.89 / 0.62 / 0.46 / 0.34 W/(m²·K)。②と基礎断熱方式を同じ等級で比較しても、等級5〜7ではUA値が異なります。
- ④⑤の全熱交換換気は全館の給気・排気をそれぞれ160 m³/h、温度交換効率75%、湿度交換効率65%としました。換気ファン電力量は比較に算入していません。
- ③対⑤では、個別／全館空調と熱回収なし／全熱交換換気が同時に変わります。この差はシステム全体の差であり、熱回収単独の効果ではありません。
