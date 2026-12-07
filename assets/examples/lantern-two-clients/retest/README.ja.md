# モデリングSkillを改訂してランタンを再検証

[English](README.md)

2026年12月7日、両クライアントで同じ[参考画像](../reference.png)・[英語の依頼文](../request.txt)・[試験手順](../harness.txt)を使い、新規セッションで2回ずつ制作しました。最終試験では、どちらも外装金具が接続し、モデル内のドット密度が揃いました。選んだ全体寸法・密度と、塗りで琥珀色の光を見せる方法には差がありました。

![改訂前と最終版を、原画と同じワールド縮尺のバニラのランタンに並べた比較](before-after.png)

## Skillをどう変えたか

[1段階目](https://github.com/NPJigaK/minecraft-modeling-skill/tree/99eae0da4ee04c88efe5cf68af4e54a14054ff56)では、Python標準ライブラリの[直方体検査](../../../../scripts/check_model.py)、支持部ごとの取り付けとUV両軸の測定、[野外用かばんの作例](../../field-satchel/comparison.png)を加えました。かばんの全126面は、U・Vともにモデル1単位に実画像の1ピクセルを使います。既存の鳥型メカも全18面が同じ密度でした。回転・接触・テクスチャ寸法・UV回転・未対応または読み出せない入力を8件の回帰テストで確認しました。

[最初の再試験](first-pass/before-after.png)では金具の浮きは直りましたが、比率やガラスに描いた光には差がありました。[最終改訂](https://github.com/NPJigaK/minecraft-modeling-skill/tree/6f6f6c5593612d8fe4878829cb355b79d5b98135)では、被写体の高さを揃えて原画と見比べ、重要な開口と支持部の比率を確かめ、最終表示サイズで材質を見直す工程を加えました。[仕上げのガイド](../../../../references/finish-quality.ja.md)には、Cobblemonのポリゴン２の実データやヒトカゲのテクスチャ教材を含む出典があります。

## 保存したモデルから分かったこと

面数には最終視点で隠れる面も含みます。共通の比較帯は、U・Vともにモデル1単位あたり実画像の1ピクセルの±20%に収まる範囲です。1ブロックはモデルの16単位です。

| Skillとクライアント | 共通の比較帯に入った面 | 保存モデルで確認した形状 |
|---|---:|---|
| 改訂前・Codex | 0 / 324 | 全体が一つにつながる。小さい金具にも大きなUV矩形を使い回していた。 |
| 改訂前・Copilot | 0 / 192 | 持ち手は最短0.20単位、留め具は最短0.55単位、本体から浮いていた。 |
| 1段階目・Codex | 204 / 240 | 左右の蝶番と留め具が接続。密度差が大きく残ったのは小さい金具。 |
| 1段階目・Copilot | 312 / 312 | 左右の持ち手の台座が屋根に接続。留め具は蝶番とねじを介して接続。 |
| 最終版・Codex | 0 / 372 | 全372面が両軸とも**2ピクセル／単位**。持ち手の両端と留め具の板は本来の支持部に面で接する。高さ**13.5単位（0.84ブロック）**。 |
| 最終版・Copilot | 330 / 330 | 全330面が両軸とも**1ピクセル／単位**。持ち手は蝶番に、留め具は右側のガラス面に接する。板と手前の角柱には4単位の距離がある。内部の芯と発光部は底の受けから1単位離れ、制作者は意図した配置と報告。高さ**30単位（1.88ブロック）**。 |

検査ではモデル内の均一性と比較相手からのずれを別々に測れます。最終Codex版はモデル内部で差がなく、全体がバニラの比較相手の2倍の密度です。部品を指名した接触判定と、離れている場合の分離軸方向の隙間も記録しました。[全6モデルの測定結果](measurements.json)

![原画と両モデルの被写体の高さを揃えた比較](matched-height.png)

高さを揃えると、Codex版は持ち手の開口、屋根の通気口、明るい灯室、角柱際の赤い留め具を読めます。広く淡い中心部は光に見えますが、原画のガラスが持つ奥行きは弱くなりました。Copilot版は紺・琥珀・真鍮・赤の配色を保っていますが、太い金具と暗い灯室がハイライトと競合します。この視点では、中心の黄色がパネルに描いた印にも見えます。ワールド内の縮尺を揃えると、一方は高さ1ブロックを下回り、もう一方は上回ります。この題材で編集用ファイルの納品と二つの不具合の改善を確認できました。クライアントをまたいで作風まで安定するかは未決です。

## 成果物と再現手順

| 最終クライアント | 保存ファイル | 制作時のビュー | 独立したエディター確認 |
|---|---|---|---|
| Codex CLI `0.174.0-alpha.17`、`gpt-6.2-sol` | [モデル](codex/lantern.bbmodel)・[PNG](codex/lantern.png) | [卓上](codex/lantern-table.png)・[詳細](codex/lantern-detail.png) | [Blockbenchデスクトップ版5.2.4](codex/blockbench.png) |
| GitHub Copilot CLI `1.0.121`、`gpt-6-luna` | [モデル](copilot/harbor_lantern.bbmodel)・[PNG](copilot/harbor_lantern.png) | [卓上](copilot/lantern-table-preview.png)・[背面](copilot/lantern-table-rear-preview.png) | [Blockbenchデスクトップ版5.2.4](copilot/blockbench.png) |

各クライアントが他方と分けた作業場所で、自分のファイルを制作して描画しました。最終試験はどちらも元の依頼だけで完了しました。Copilotの1段階目だけ[実行方法に限った追記](first-pass/copilot-recovery.txt)を要しました。最終試験では作業環境内でツール確認用コマンドを承認できる設定を使いました。それぞれの回で、2環境に渡したSkillの実行用ファイルは同一です。以前のランタンの解答例とテストは除き、READMEは結果を載せる前のものを両方に渡しました。[1段階目のファイルハッシュ](first-pass/snapshot.sha256)・[最終版のファイルハッシュ](snapshot.sha256)・[1段階目のCodexモデル](first-pass/codex/amber-lantern.bbmodel)・[1段階目のCopilotモデル](first-pass/copilot/harbor-lantern.bbmodel)

制作場所から別のフォルダーにモデルとPNGを移し、Blockbenchデスクトップ版5.2.4で開きました。改訂後の4モデルとも同梱の外部PNGを参照し、読み込んだRGBAの全画素が一致しました。比較図は保存ファイルを別のレンダラーで描画しています。オークの板と地上設置のランタンには照合済みのJava版1.21.1クライアントJARの素材を使いました。1枚目の3D部分はすべてカメラ・照明・ワールド縮尺が同じで、2枚目は画面上の被写体の高さを揃えています。単体モデルのMinecraft実機への組み込みは今回の試験範囲外です。

このディレクトリで次を実行します。検査にはPython、比較図には追加でPillow・NumPyと手元のJava版1.21.1クライアントJARを使います。`--first-pass` を加えると1段階目を描画できます。

```sh
python ../../../../scripts/check_model.py codex/lantern.bbmodel --target 1
python ../../../../scripts/check_model.py copilot/harbor_lantern.bbmodel --target 1
python -B compare.py path/to/1.21.1-client.jar --out comparison.png --matched equal-height.png
```
