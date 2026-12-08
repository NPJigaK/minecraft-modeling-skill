# 卓上ランタンの初稿と修正版

[English](README.md) · [初稿の納品物と参考写真](../README.ja.md)

比較画像は左が保存された初稿、右が修正版です。どちらもBlockbenchデスクトップ版5.2.4で開き直しました。上段は元写真と同じ向き、下段は赤い留め具が付いた左手前の支柱を見る向きです。全コマで正投影の縮尺とカメラの注視点をそろえ、16×16モデル単位の天板に置いています。

## Codex CLIのガラス越しの灯り

![元写真の向きと左手前から見たCodexの初稿と修正版](codex-comparison.png)

初稿ではガラスに琥珀色が付いていても、灯室の中央は空に見えました。Codexは3回の調整で、ガラスの原点と透過率を見直し、奥の光源に発光用テクスチャを、周囲に淡く広がる光に別のテクスチャを割り当てました。どちらの向きでも、台座の上に淡黄色の芯が見え、その周囲が琥珀色に明るくなります。

ガラスを残して内部の灯りを隠すと、左手前のビューで変化した画素は初稿の0画素から修正版の3,534画素になりました。芯の20×30画素を測ると、点灯時は実際に明るくなっています。外枠、持ち手、足、留め具の位置は初稿と同じです。納品プレビューも修正版をBlockbenchで開き直して撮影しました。

[修正版の編集モデル](codex/amber_lantern.bbmodel)・[本体・ガラスのPNG](codex/amber_lantern.png)・[光源のPNG](codex/amber_lantern_opal_emissive.png)・[周囲に広がる光のPNG](codex/amber_lantern_falloff_additive.png)・[修正版のプレビュー](codex/amber_lantern_preview.png)

## GitHub Copilot CLIの部品名と納品プレビュー

![元写真の向きと左手前から見たGitHub Copilotの初稿と修正版](copilot-comparison.png)

左右でランタンの姿は同じです。Copilotは部品名73件とグループ名1件の区切り文字を直しました。例えば `Flame · ember heel` と `Bail handle · rotate X` です。元の見本のUUIDで名前を照合しました。保存モデルは初稿の該当74か所を置換したファイルとバイト単位で一致し、外部テクスチャも初稿と同じです。

初回の納品プレビューは見本の画像を左右反転したものでした。今回はCopilotが修正版のモデルとテクスチャのハッシュを指定し、検証側がその組み合わせをBlockbenchで開いて2方向から撮影しました。Copilotが受け取った2枚を等倍で並べ、納品プレビューの両コマが撮影画像と一致することを確認しました。

[修正版の編集モデル](copilot/lantern.bbmodel)・[外部テクスチャ](copilot/lantern.png)・[撮り直したプレビュー](copilot/preview.png)・[初回の納品プレビュー](../copilot/preview.png)

## 検証範囲

両方の修正版をそれぞれ外部PNGと一緒に別フォルダーへコピーし、Blockbenchで開き直しました。Codex版は3枚、Copilot版は1枚の外部PNGをコピー先から読み込み、すべて画素の一致を確認しました。赤い留め具の取り付け板は左手前の支柱に接し、足の底は天板と同じY=0です。持ち手を起こした全高は初稿と同じで、Codex版が15.4単位、Copilot版が13.5単位です。

使用したのはCodex CLI `0.174.0-alpha.17`（`gpt-6.2-sol`、推論強度high）とGitHub Copilot CLI `1.0.121`（Autoで `gpt-6-luna`）です。Codexは初稿のセッションを再開しました。Copilotには新規セッションで初稿のコピーを渡し、そのセッションを再開してプレビューを仕上げました。確認範囲はBlockbenchの編集モデルまでで、Minecraft内での描画は未検証です。[測定値とSHA-256](measurements.json)
