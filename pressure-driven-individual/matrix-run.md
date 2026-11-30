# ②P・③Pの全条件の年間計算

②P（床断熱）と③P（基礎断熱）を、等級4〜7と隙間倍率0・0.5・1・2・4・8の組合せで計算する。各24条件、合計48条件。気象・風圧は従来と同じ入力とし、vtsimNX [4e957e9](https://github.com/iguchi-lab/vtsimnx/tree/4e957e94f0c13f000b986178b49dee4d200942c8) を使用する。評価は各8,760時間、助走は408時間。

- 等級6・C＝0.59の2条件は[検証済みの結果](annual/README.md)を初期チェックポイントとして再利用する。
- [実行スクリプト](run_matrix.py)は完走・検証済みのケースを飛ばして再開する。計算中間ファイルは、機器別年間・時間別集計、換気量と温度統計、検証JSONを保存してから削除する。失敗時はエラーを記録し、完了として数えない。
- [集約スクリプト](collect_matrix.py)は48条件の進捗表と、完了した条件だけの集計を作る。 `--require-complete` で全48条件の完走を要求できる。

## 実行

vtsimNXのチェックアウト先とその `engine` ディレクトリを `PYTHONPATH` に設定し、同じ版の `vtsimnx_solver` を用意する。入力ファイルのハッシュは [model.py](model.py) で確認する。

```sh
python run_matrix.py 3639999.has wind_pressure.csv --solver /path/to/vtsimnx_solver --out pressure-matrix --jobs 4
python collect_matrix.py pressure-matrix --require-complete
```

既存の固定風量②・③および⑤の計算結果は上書きしない。
