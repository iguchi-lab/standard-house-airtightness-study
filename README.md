# 標準住宅の断熱・気密性能と空調・換気方式の比較

vtsimNXで、空調・断熱・換気の組み合わせ5方式を比較しました。各方式は断熱等級4〜7 × 公称C値6水準の24条件、全体で120条件です。

- **年間性能を比べる** — [5方式の等高線図・代表条件の比較表](comparison/README.md)
- **②を基準に全館空調を評価する** — [C値6水準の比較帯](comparison/baseline-02/bands/README.md)・[C＝0.59の比較線](comparison/baseline-02/README.md)
- **表計算で確認する** — [全120条件の年間集計CSV](comparison/annual_results.csv)・[④と③の比較CSV](comparison/annual_04_vs_03.csv)・[⑤と③の比較CSV](comparison/annual_05_vs_03.csv)
- **各室の温湿度を見る** — 下の「閲覧用ZIP」から、各方式の最寒週・最暑週の結果を開けます。

## ①〜⑤の計算条件・資料

| 方式 | 空調 | 断熱 | 換気の熱回収 | 年間計算 | 条件・資料 | 年間集計 | 年間・週間の閲覧 |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| ① | 全館 | 基礎 | なし | 24/24 | [条件・資料](central-ac-foundation/README.md) | [年間CSV](central-ac-foundation/annual_results.csv) | [閲覧用ZIP](reports/standard_house_reports.zip?raw=true) |
| ② | 個別 | 床 | なし | 24/24 | [条件・資料](individual-ac/README.md) | [年間CSV](individual-ac/annual_results.csv) | [閲覧用ZIP](individual-ac/individual_ac_reports.zip?raw=true) |
| ③ | 個別 | 基礎 | なし | 24/24 | [条件・資料](individual-ac-foundation/README.md) | [年間CSV](individual-ac-foundation/annual_results.csv) | [閲覧用ZIP](individual-ac-foundation/individual_ac_foundation_reports.zip?raw=true) |
| ④ | 個別 | 基礎 | 全熱交換 | 24/24 | [条件・資料](individual-ac-foundation-erv/README.md) | [年間CSV](individual-ac-foundation-erv/annual_results.csv) | [閲覧用ZIP](individual-ac-foundation-erv/foundation_erv_results.zip?raw=true) |
| ⑤ | 全館 | 基礎 | 全熱交換 | 24/24 | [条件・資料](central-ac-foundation-erv/README.md) | [年間CSV](central-ac-foundation-erv/annual_results.csv) | [閲覧用ZIP](central-ac-foundation-erv/central_erv_vs_individual_results.zip?raw=true) |

各ZIPは展開してHTMLをブラウザで開きます。①の[主要8室の週間箱ひげ図](reports/weekly_room_boxplots.zip?raw=true)は別ZIPです。

## 年間負荷・消費電力量の等高線図

方式間を比べるときは、C値・UA値の軸と指標ごとの色尺度をそろえた図を使ってください。[暖房顕熱負荷](comparison/contours/heating.png)・[冷房負荷](comparison/contours/cooling.png)・[暖冷房合計負荷](comparison/contours/total.png)・[空調消費電力量](comparison/contours/electricity.png)

各方式の詳細図も、下表から直接開けます。負荷・電力量の数値軸は0を起点とし、等高線図の色尺度も指標ごとに0からの共通尺度を使います。C値・UA値の軸は実際の計算範囲に合わせています。

| 方式 | 暖房・冷房・暖冷房合計負荷 | 空調消費電力量 |
| --- | --- | --- |
| ① 全館・基礎・熱回収なし | [負荷](reports/annual_load_contours_grid.png) | [電力量](reports/electricity_contours.png) |
| ② 個別・床・熱回収なし | [負荷](individual-ac/annual_load_contours.png) | [電力量](individual-ac/annual_electricity_contours.png) |
| ③ 個別・基礎・熱回収なし | [負荷](individual-ac-foundation/annual_load_contours.png) | [電力量](individual-ac-foundation/annual_electricity_contours.png) |
| ④ 個別・基礎・全熱交換 | [負荷](individual-ac-foundation-erv/annual_load_contours.png) | [電力量](individual-ac-foundation-erv/annual_electricity_contours.png) |
| ⑤ 全館・基礎・全熱交換 | [負荷](central-ac-foundation-erv/annual_load_contours.png) | [電力量](central-ac-foundation-erv/annual_electricity_contours.png) |

## 共通条件と比較上の注意

- 公称C値は 0.00 / 0.30 / 0.59 / 1.19 / 2.37 / 4.74 cm²/m²。年間評価時間は各8,760時間、最寒週（2月19〜25日）・最暑週（7月27日〜8月2日）は各168時間です。
- 等級4〜7のUA値は、基礎断熱（①③④⑤）が 0.89 / 0.65 / 0.50 / 0.39 W/(m²·K)、床断熱（②）が 0.89 / 0.62 / 0.46 / 0.34 W/(m²·K)。②と基礎断熱方式を同じ等級で比較しても、等級5〜7ではUA値が異なります。
- ④⑤の全熱交換換気は全館の給気・排気をそれぞれ160 m³/h、温度交換効率75%、湿度交換効率65%としました。換気ファン電力量は比較に算入していません。
- ③対⑤では、個別／全館空調と熱回収なし／全熱交換換気が同時に変わります。この差はシステム全体の差であり、熱回収単独の効果ではありません。
