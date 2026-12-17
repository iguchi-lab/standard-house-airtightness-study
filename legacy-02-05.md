# 旧研究｜全館空調に必要な断熱・気密性能の検討

[今回の研究（③P・⑤P、東京180条件）](comparison/tokyo-180/README.md)とは計算条件が異なる。以下は従来の②・⑤の研究記録である。

vtsimNXの標準住宅を用い、**全熱交換換気を併用する全館空調⑤**を、**個別空調・床断熱②**と比較します。全熱交換換気を用いない全館空調①は、主分析の対象外です。

## 主な結果

②と⑤をともに C＝0.59 cm²/m²で比較すると、②の年間暖冷房合計負荷以下となる⑤のUA値の上限は次のとおりです。UA値は⑤の計算点間の補間値です。

| 比較基準の② | ⑤のUA値の上限 [W/(m²·K)] |
| --- | ---: |
| 等級4 | 0.502 |
| 等級5 | 0.419 |
| 等級6 | 計算範囲内に該当なし |

②の等級6は、②のC値が0.59の場合、⑤のC値を6水準すべて動かしても該当しません。一方、②のC値を2.37、4.74とした場合は、⑤にも同じ負荷になる条件があります。年間負荷の評価と、最寒週における最低室温・室間温度差の評価は分けて扱います。

## ②と⑤の計算条件と結果

| 方式 | 条件と結果 | 年間集計 | 最寒週・最暑週 |
| --- | --- | --- | --- |
| ② 個別空調4台・床断熱・熱回収なし | [方式別資料](individual-ac/README.md) | [年間CSV](individual-ac/annual_results.csv) | [閲覧用ZIP](individual-ac/individual_ac_reports.zip?raw=true) |
| ⑤ 全館空調・基礎断熱・全熱交換換気 | [方式別資料](central-ac-foundation-erv/README.md) | [年間CSV](central-ac-foundation-erv/annual_results.csv) | [閲覧用ZIP](central-ac-foundation-erv/central_erv_vs_individual_results.zip?raw=true) |

ZIPを展開してHTMLを開きます。⑤のZIPの比較相手は③です。②との比較には本ページと上表の年間CSVを参照してください。

## 年間負荷・消費電力量の等高線図

| 指標 | ② 個別空調 | ⑤ 全館空調＋全熱交換 |
| --- | --- | --- |
| 暖房・冷房・暖冷房合計負荷 | [等高線図](individual-ac/annual_load_contours.png) | [等高線図](central-ac-foundation-erv/annual_load_contours.png) |
| 空調消費電力量 | [等高線図](individual-ac/annual_electricity_contours.png) | [等高線図](central-ac-foundation-erv/annual_electricity_contours.png) |

負荷・電力量の数値軸と等高線図の色尺度は0始まりです。等高線図の横軸はC値、縦軸はUA値です。

## 比較条件と注意点

- ②・⑤は各24条件で、断熱等級4〜7と公称C値6水準（0.00、0.30、0.59、1.19、2.37、4.74 cm²/m²）を組み合わせ、各8,760時間を計算しました。同じ等級でも、床断熱②と基礎断熱⑤ではUA値が異なる場合があります。
- ⑤は全館の給気・排気を各160 m³/h、温度交換効率75%、湿度交換効率65%としました。
- ②と⑤は機器の定格COP、空調範囲、運転条件が異なります。消費電力量はこれらを含むシステム全体の比較であり、換気ファン電力量は含めていません。

## 参考資料と再検証用データ

[②P・③Pの圧力連動型第3種換気](pressure-driven-individual/README.md)は、固定風量版とは別の追加検討です。代表条件（等級6・C＝0.59）の[年間連成計算結果](pressure-driven-individual/annual/README.md)を掲載しました。上の固定風量版の年間結果は更新していません。

[①〜⑤の全計算ケース一覧](comparison/README.md)に、全120条件の年間CSV、方式別ZIP、5方式の等高線図、以前の比較資料をまとめています。
