# 一枚の設定画から作る草原の滑空生物

[English](README.md)

2026年12月7日、Codex CLIとGitHub Copilot CLIに同じオリジナルの四面設定画を渡し、テクスチャ付きで後から編集できるMinecraftのモブを一体ずつ制作してもらいました。どちらにも動かせる翼があります。初稿で左右の翼裏の淡い帯を二本ずつ再現し、畳んだときに隠せたのはCodexでした。体側に沿って後ろへ長く伸びる、畳んだ翼の輪郭は両者とも再現しきれませんでした。[元の設定画](reference.png)

![左から設定画、Codex、Copilot。上段は翼を畳んだ側面、下段は広げた翼を下から見た図。](first-drafts.png)

## 各クライアントに渡したもの

英語の依頼文には用途と納品物を書き、生物の識別点と関節は設定画から読み取ってもらいました。各クライアントは独立した新規の作業場所で、同じSkill・画像・任意で参照できるバニラの作例を使用しました。両者とも体つきにはキツネ、翼にはコウモリを選びました。採点の10項目は試験前に定め、両者には伏せました。設定画はこの試験用に制作したもので、同じオリジナル生物を四つの姿勢・視点で描いています。[依頼文](request.txt) · [作業環境の指示](harness.txt) · [事前に固定した採点基準](criteria.ja.md) · [初回のSkill各ファイルのハッシュ](snapshot.json)

Codex CLI `0.174.0-alpha.17` のモデルは `gpt-6.2-sol`、GitHub Copilot CLI `1.0.121` は `gpt-6-luna` でした。初稿と引き継ぎにはSkillの `a824700`、追加比較には `a50face` を使いました。全6セッションの実行記録に完全なコミットID、入力と納品ファイルのSHA-256を収録しています。バニラの作例にはMinecraft公式の[キツネ](https://www.minecraft.net/en-us/article/mob-menagerie--fox)、[コウモリ](https://www.minecraft.net/en-us/article/bat)、[オウム](https://www.minecraft.net/en-us/article/parrot)の記事を使いました。[実行記録](runs.json)

## 初稿に残った特徴

設定画を基準に各項目を0〜2点で評価しました。1点は特徴の一部が読めるか、見た目に大きな食い違いがある場合です。全10項目を観察できました。四面図は保存モデルとPNGを読み直して描画し、保存姿勢・作者がプレビュー用に動かした姿勢・評価者が作った姿勢の別を各図に示しています。図ごとに枠に収まる大きさで表示しています。設定画から判断できる大きさは各部の比率までです。[Codexの四面図](views/codex-first.png) · [Copilotの四面図](views/copilot-first.png) · [計測値と採点根拠](pose-evidence.json)

| 項目 | Codex | Copilot | 図から読み取れること |
|---|---:|---:|---|
| 体つきと姿勢 | 2 | 2 | どちらも頭が高く、脚が短く四本あり、後肢が太い。 |
| 頭部の輪郭 | 1 | 1 | 立ち耳と突き出た口先はどちらでも読める。耳の先端は角ばって平ら。 |
| 毛の色分け | 2 | 1 | Codexは赤褐色の喉、淡い腹、茶色の背を塗り分けた。Copilotは喉と背の色が近い。 |
| 畳んだ翼の輪郭 | 1 | 1 | Codexの保存姿勢では翼が足元に向く。Copilotの納品姿勢は開翼。評価者が後ろへ畳んでも輪郭が幅広い。 |
| 展開中の付け根 | 1 | 1 | 観察した姿勢では左右の肩はつながっている。中間姿勢で、設定画のように弧を描いて持ち上がる翼は両者とも見られない。 |
| 広げた翼の形 | 2 | 1 | Codexの翼は連続して先細りする。Copilotは翼端が平らで、前縁の骨組みが輪郭から突き出す。 |
| 翼の外面 | 2 | 2 | どちらも落ち着いた青緑の面に、翼に沿う暗い筋がある。 |
| 翼裏の帯 | 2 | 0 | Codexの翼裏には横切る帯が二本ずつある。Copilotにはない。 |
| 畳んだときの帯 | 2 | 0 | Codexでは広げた翼を下から見たときだけ帯が見える。Copilotには開いたときに現れる腹面の模様がない。 |
| 尾 | 2 | 1 | どちらも青緑の部分と淡い先端がある。Codexの尾は上に反り、Copilotの尾はほぼ直線。 |
| **設定画との一致** | **17/20** | **10/20** | 設定画一枚につき、各クライアントの制作一回を評価。 |

## 引き継ぎで維持できたもの

新規セッションで、相手が通常の納品物として提出した三ファイルだけを交換しました。元の設定画、生成コード、評価メモは渡していません。修正依頼は共通で、肩の取り付け位置・翼端・翼裏の二本の帯を保ったまま、両翼の中央を少し広げるという内容です。表の幅は、肩から翼端までの中間地点で、見えている翼面を前縁から後縁まで測った値です。単位はモデル内の長さです。[修正依頼文](handoff-request.txt)

![両方の引き継ぎについて、翼を開いた腹面を修正前後で比較。](handoffs.png)

| 元の作者 → 修正者 | 左右それぞれの翼幅 | 保存ファイルで確認できた変更 |
|---|---|---|
| Codex → Copilot | 8.00 → 9.33 | 二本の帯は元の位置を維持。元の全23要素のIDと全12グループが残った。Copilotは翼膜を分割した。アトラスの画素はすべて同一。 |
| Copilot → Codex | 8.10 → 8.85 | Codexが変更したのは翼の四要素。残り55要素と全8グループを維持した。変化した216画素は翼のUVが使う範囲内。両翼の裏の帯は修正前後とも0本。Codexは二本を維持したと報告した。 |

両方の修正で、計測した肩と翼端の位置は保たれました。二つ目の引き継ぎでは、元の設定画が手元になくても、受け取ったモデルの腹面を見れば、依頼と実物の食い違いを確認できました。[Copilotが修正したCodexのモデル](views/copilot-edit.png) · [Codexが修正したCopilotのモデル](views/codex-edit.png)

## 参照する作例を指定した結果

さらに二つの新規セッションに同じ設定画と制作依頼を渡し、全体の主な作例をバニラのキツネ、翼の作例をバニラのコウモリに指定しました。初回からこの間にSkillの文面も改訂しています。この二体で確認できるのは改訂した指示と作例指定を組み合わせた結果で、それぞれの変更の効果は切り分けられません。[作例を指定した指示](fixed-comparisons/harness.txt) · [改訂後のSkill各ファイルのハッシュ](fixed-comparisons/snapshot.json)

| クライアント | 広げた翼を下から見たとき | 翼を畳んだとき |
|---|---|---|
| Codex | 各翼に帯が二本あり、上面にはない。 | 作者がプレビューで使った肩と手首の回転を再現すると、翼は後ろに向くが、帯のある裏面が外を向く。この軌道上で調べた17姿勢すべてで左右の肩はつながっていた。[四面図](views/codex-fixed.png) |
| Copilot | 各翼に帯が二本あり、上面にも同じ帯がある。 | 納品プレビューは開翼姿勢。保存モデルの関節を評価者が畳んでも帯が見える。[四面図](views/copilot-fixed.png) |

## 成果物と検証範囲

各行に、そのクライアントが納品した三ファイルを掲載しています。モデルとPNGを同じフォルダーに置いて開けます。「プレビュー」は作者が提出した画像です。

| 試行 | 編集用モデル | テクスチャ | プレビュー |
|---|---|---|---|
| Codex初稿 | [.bbmodel](codex/meadow_glider.bbmodel) | [PNG](codex/meadow_glider.png) | [プレビュー](codex/meadow_glider_preview.png) |
| Copilot初稿 | [.bbmodel](copilot/grassland_glider.bbmodel) | [PNG](copilot/grassland_glider.png) | [プレビュー](copilot/grassland_glider_preview.png) |
| CopilotがCodex製を修正 | [.bbmodel](copilot-edits-codex/meadow_glider.bbmodel) | [PNG](copilot-edits-codex/meadow_glider.png) | [プレビュー](copilot-edits-codex/meadow_glider_preview.png) |
| CodexがCopilot製を修正 | [.bbmodel](codex-edits-copilot/grassland_glider.bbmodel) | [PNG](codex-edits-copilot/grassland_glider.png) | [プレビュー](codex-edits-copilot/grassland_glider_preview.png) |
| Codex、作例を指定 | [.bbmodel](fixed-comparisons/codex/meadow-glider.bbmodel) | [PNG](fixed-comparisons/codex/meadow-glider.png) | [プレビュー](fixed-comparisons/codex/meadow-glider-preview.png) |
| Copilot、作例を指定 | [.bbmodel](fixed-comparisons/copilot/dunewing.bbmodel) | [PNG](fixed-comparisons/copilot/dunewing.png) | [プレビュー](fixed-comparisons/copilot/dunewing-preview.png) |

全6体について、編集用モデルと外部PNGだけを新しいフォルダーに移し、Blockbenchデスクトップ版5.2.4で開き直しました。いずれも移動先のPNGを読み込み、画像をデコードした全画素のRGBA、モデルのグループ階層、ピボットが元ファイルと一致しました。描画対象の面にテクスチャの参照漏れはありませんでした。Copilotは一部のセッションで付属Pythonをサンドボックス内で実行できず、構造確認にJavaScriptを使いました。付属の検査スクリプトは、Copilot初稿の上下の座標が逆順になったひげ二つを計測対象外とします。独立した読み戻しでは座標の向きを保って扱い、Blockbenchでも両方のひげを読み込めました。[Blockbenchでの読み戻し結果](blockbench-readback.json) · [独立した計測結果](pose-evidence.json)

今回の納品物は単体で編集するためのモデルです。全6体に姿勢を付けられるグループがあり、保存済みのアニメーションクリップは0件です。調べた各姿勢で、関節を動かしてどこまで形を再現できるかを確認しました。初稿の途中姿勢では他の部位との干渉も見つかりました。軌道全体を通した無干渉、実際のゲーム内寸法での見え方、Minecraftでの動作は未検証です。

## Codex初稿の翼を畳み直す

左右の翼裏にすでに淡い帯が二本ずつあるCodex初稿を使いました。初稿は片側につき一枚の翼膜を肩で回す構造です。最初の比較では肩の回転だけを変えました。設定画を描いたときと同じ側面のカメラ方向を使い、モデル同士はカメラと縮尺を固定しています。

![設定画、元の保存姿勢、既存の肩だけで畳み直した姿](fold-study/joints-only.png)

肩を回すと、翼端が腰の後ろまで届き、後ろ足が見えるようになりました。一方、翼の中央は背中より上に盛り上がります。この姿勢で不透明な翼膜の上下幅は6.72モデル単位あります。翼全体を回して体側へ寄せると、側面から見た上下幅がさらに大きくなります。この案では元の形状・支点・UV・テクスチャを保っています。モデルとPNGを同じフォルダーに置き、Blockbenchで `open`、`folded`、または1秒の開閉動作 `fold_trial` を選べます。[肩だけで畳んだ編集モデル](fold-study/shoulders-only.bbmodel)・[テクスチャ](fold-study/meadow_glider.png)
