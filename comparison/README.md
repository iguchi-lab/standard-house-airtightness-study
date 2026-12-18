# 旧研究の参考資料 ①〜⑤の全計算ケースと年間比較

**[東京・③Pと⑤Pの300条件の分析報告](tokyo-300/README.md)** ｜ [先行研究180条件](tokyo-180/README.md) ｜ [研究トップ](../README.md)

[旧研究の概要（②と⑤）](../legacy-02-05.md) · [全120条件の年間CSV](annual_results.csv)

このページは5方式の計算記録と再検証用の資料一覧です。旧研究の主分析は②の個別空調と⑤の全館空調（全熱交換換気あり）の比較に限定しています。①の全館空調（熱回収なし）および③・④は、計算済みの参考ケースです。

以前の①・⑤を併記した図も検証用に残しています。[②のC値6水準を使った比較帯](baseline-02/bands/README.md)・[②をC＝0.59に固定した比較線](baseline-02/README.md)

## 5方式の等高線図

[暖房顕熱負荷](contours/heating.png)・[冷房負荷](contours/cooling.png)・[暖冷房合計負荷](contours/total.png)・[空調消費電力量](contours/electricity.png)

各図は横軸をC値、縦軸をUA値とし、5方式で軸範囲と色尺度を共通にしています。点は実際の24計算条件、等高線は点の間の双線形補間です。計算範囲外には外挿せず、色を塗っていません。②の等級5〜7は基礎断熱方式とUA値が異なります。

![①〜⑤の年間暖冷房合計負荷の等高線図](contours/total.png)

![①〜⑤の年間空調消費電力量の等高線図](contours/electricity.png)

## 代表条件（断熱等級6、C値0.59 cm²/m²）

単位はすべて kWh/年。熱負荷と消費電力量は別の指標です。

| 方式 | ケース | 暖房顕熱負荷 | 冷房負荷 | 暖冷房合計負荷 | 空調消費電力量 |
| --- | --- | ---: | ---: | ---: | ---: |
| ① | 全館空調・基礎断熱・熱回収なし | 2,837.8 | 3,685.2 | 6,523.0 | 2,501.5 |
| ② | 個別空調・床断熱・熱回収なし | 1,542.3 | 2,263.2 | 3,805.5 | 780.8 |
| ③ | 個別空調・基礎断熱・熱回収なし | 1,678.8 | 1,932.8 | 3,611.5 | 758.8 |
| ④ | 個別空調・基礎断熱・全熱交換換気 | 961.4 | 2,179.0 | 3,140.4 | 613.2 |
| ⑤ | 全館空調・基礎断熱・全熱交換換気 | 1,811.6 | 3,531.4 | 5,343.0 | 2,196.0 |

冷房負荷は冷房顕熱と冷房潜熱の合計、暖冷房合計負荷は暖房顕熱と冷房負荷の合計です。換気ファン電力量は含めません。同一等級でも②と①③④⑤ではUA値が異なる場合があるため、CSVのUA列を併せて参照してください。

## 比較の目的に応じた組み合わせ

| 見たい違い | 方式 | 読み取り方 |
| --- | --- | --- |
| 全館空調＋全熱交換と個別空調の差 | [⑤と③の年間比較CSV](annual_05_vs_03.csv) | 基礎断熱は共通。空調・換気方式が同時に変わるため、システム全体の比較。 |
| 個別空調で換気仕様を変更したときの差 | [④と③の年間比較CSV](annual_04_vs_03.csv) | 空調・基礎断熱は共通。熱回収に加えて給排気方式の変更も含む。 |
| 全館空調で換気仕様を変更したときの差 | ⑤と① | 全館空調・基礎断熱は共通。同じ等級・C値の行で比較。 |
| 全熱交換を共通条件とした空調方式の差 | ⑤と④ | 基礎断熱、全熱交換の設定風量と効率は共通。空調・室間通気モデルは異なる。 |
| 個別空調で床断熱と基礎断熱を比較 | ②と③ | 同じ等級でもUA値が異なる場合がある。 |

最寒週・最暑週の室別温湿度とデータは、下表の各方式の閲覧用ZIPを参照してください。

## ①〜⑤の計算条件と資料一覧

| 方式 | 空調 | 断熱 | 換気の熱回収 | 年間計算 | 条件・資料 | 年間集計 | 年間・週間の閲覧 |
| --- | --- | --- | --- | ---: | --- | --- | --- |
| ① | 全館 | 基礎 | なし | 24/24 | [条件・資料](../central-ac-foundation/README.md) | [年間CSV](../central-ac-foundation/annual_results.csv) | [閲覧用ZIP](../reports/standard_house_reports.zip?raw=true) |
| ② | 個別 | 床 | なし | 24/24 | [条件・資料](../individual-ac/README.md) | [年間CSV](../individual-ac/annual_results.csv) | [閲覧用ZIP](../individual-ac/individual_ac_reports.zip?raw=true) |
| ③ | 個別 | 基礎 | なし | 24/24 | [条件・資料](../individual-ac-foundation/README.md) | [年間CSV](../individual-ac-foundation/annual_results.csv) | [閲覧用ZIP](../individual-ac-foundation/individual_ac_foundation_reports.zip?raw=true) |
| ④ | 個別 | 基礎 | 全熱交換 | 24/24 | [条件・資料](../individual-ac-foundation-erv/README.md) | [年間CSV](../individual-ac-foundation-erv/annual_results.csv) | [閲覧用ZIP](../individual-ac-foundation-erv/foundation_erv_results.zip?raw=true) |
| ⑤ | 全館 | 基礎 | 全熱交換 | 24/24 | [条件・資料](../central-ac-foundation-erv/README.md) | [年間CSV](../central-ac-foundation-erv/annual_results.csv) | [閲覧用ZIP](../central-ac-foundation-erv/central_erv_vs_individual_results.zip?raw=true) |

各ZIPは展開してHTMLをブラウザで開きます。①の[主要8室の週間箱ひげ図](../reports/weekly_room_boxplots.zip?raw=true)は別ZIPです。

### 各方式の年間等高線図と共通尺度

各方式の詳細図も、下表から直接開けます。負荷・電力量の数値軸は0を起点とし、等高線図の色尺度も指標ごとに0からの共通尺度を使います。C値・UA値の軸は実際の計算範囲に合わせています。

| 方式 | 暖房・冷房・暖冷房合計負荷 | 空調消費電力量 |
| --- | --- | --- |
| ① 全館・基礎・熱回収なし | [負荷](../reports/annual_load_contours_grid.png) | [電力量](../reports/electricity_contours.png) |
| ② 個別・床・熱回収なし | [負荷](../individual-ac/annual_load_contours.png) | [電力量](../individual-ac/annual_electricity_contours.png) |
| ③ 個別・基礎・熱回収なし | [負荷](../individual-ac-foundation/annual_load_contours.png) | [電力量](../individual-ac-foundation/annual_electricity_contours.png) |
| ④ 個別・基礎・全熱交換 | [負荷](../individual-ac-foundation-erv/annual_load_contours.png) | [電力量](../individual-ac-foundation-erv/annual_electricity_contours.png) |
| ⑤ 全館・基礎・全熱交換 | [負荷](../central-ac-foundation-erv/annual_load_contours.png) | [電力量](../central-ac-foundation-erv/annual_electricity_contours.png) |

[作図コード](../scripts/plot_annual_contours.py)は[年間集計CSV](annual_results.csv)から図を生成します。追加のシミュレーションは行っていません。
