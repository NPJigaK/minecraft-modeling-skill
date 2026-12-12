# はじめて使う方へ

Minecraft Modeling Skill は、スケッチや文章などをもとに、主に Minecraft Java Edition 向けの編集可能なモデルとテクスチャを作るための Agent Skill です。依頼は日本語で書けます。

## インストールと読み込みの確認

**インストール前に**、SkillSpector の v0.2.0 スキャン結果を確認してください。対象の 98.0% を解析した結果、High 7 件、Medium 11 件、Critical 0 件が報告され、総合判定は `DO_NOT_INSTALL` でした。CI のチェックに合格していても、確認中の High 指摘が残ることがあります。[v0.2.0 のスキャン](https://github.com/NPJigaK/minecraft-modeling-skill/actions/runs/48195314923) · [未解決の指摘](https://github.com/NPJigaK/minecraft-modeling-skill/issues/1) · [現行のスキャン確認手順](scan-review.md#reviewing-changes-on-main)

1. 結果を確認したうえで導入する場合は、プロジェクトを開いて、使うエージェントに [v0.2.0 の配布元](https://github.com/NPJigaK/minecraft-modeling-skill/tree/v0.2.0) を渡し、このプロジェクトで使えるようにインストールを依頼します。複数のプロジェクトで共用する場合は、ユーザー単位での登録を指定します。手動で登録する場合も `SKILL.md` のあるフォルダー一式を使います。[英語版のインストール手順](../README.md#quick-start)
2. 新しいセッションで、読み込んだ `SKILL.md` の場所と「Deliver and Verify」にある確認項目を一つ尋ね、意図したコピーが選ばれたか確かめます。手動でクローンしたフォルダーでは `git describe --tags --exact-match HEAD` が `v0.2.0` を返すことを確認できます。[インストール済みの版の確認](updating.md#inspect-the-active-copy)

同じ名前のコピーが複数あると、CLI によって選び方が異なります。[Codex CLI と GitHub Copilot CLI で確認した配置先と選択結果](installation-checks.md)も参照してください。

## 最初の依頼

> minecraft-modeling-skill を使って、Minecraft Java Edition 向けに、青緑の鉱石がのぞく手持ちの標本ケースを作ってください。持ち手の穴と銅色の留め金が、ゲーム内で手に持つ大きさでも見えるようにしてください。形状の細かさは medium で、編集できる Blockbench モデル、PNG テクスチャ、完成プレビューをください。

自分のスケッチがあれば添えます。同梱例は手元で試せます。その例や改変版を公開・再配布・納品する場合は、ライセンスで許可されている範囲を確認してください。[同梱例の利用条件](../LICENSE#L38)

## 形状の細かさと装着時の輪郭

- **形状の細かさ（shape detail）**は、曲面やくぼみをどこまで作り込むかの指定です。新規モデルは既定で high です。medium は大きな面や段差で形を表し、low は特徴が伝わる最小限の形にまとめます。[Shape detail](examples.md#shape-detail)
- **装着時の輪郭（worn silhouette）**は、防具などで装着者の外形がどれだけ変わるかの指定です。防具に「low で」とだけ指定すると、該当部位のバニラ防具と同じ形と大きさになります。既定の medium は肩当てなどの小さな張り出しを許容し、high は外形を大きく変えられます。体格と関節位置は共通で、形状の細かさは別に指定できます。[Wearable silhouette](examples.md#wearable-silhouette)

## 受け取ったモデルを確認する

- **Blockbench で開き直す。** 保存された `.bbmodel` と PNG を受け取ったときの配置で開き、プレビューと同じ角度から、色、輪郭、持ち手の穴などを確認します。プレビューで見えるのは、その角度と姿勢での仕上がりです。[Check the saved model](../references/finish-quality.md#check-the-saved-model)
- **数値を読む。** 付属チェッカーは、保存した姿勢で部品の接触と UV のテクセル密度を測ります。`complete` でも、測定対象外の部品や、確認が必要な隙間・密度の外れ値があり得ます。直方体の Box UV とメッシュの測定、`scope`、`--delivery` は v0.2.0 より後に追加されました。[チェッカーの使い方と対応範囲](model-checks.md)
- **組み込み先で試す。** ゲームで使う場合は、対象の版や MOD で書き出し後の表示を確認します。動きが必要なら、途中の姿勢も含めて再生を確認します。公開事例の結果は、記録された Skill の版と試験条件に対応します。[検証記録](verification.md#verification-summary)

依頼を受けた作品の制作・修正にこの Skill を使った場合は、有償・無償を問わず納品時にクレジットを 1 行添えます。自分の作品や、確認・プレビューだけに使った場合は任意です。[日英の記載例と利用条件](../README.md#license)

## 用語

- **編集用モデル（editable model）**は、部品やテクスチャを後から直せる Blockbench の `.bbmodel` です。ゲーム用の書き出し形式は対象によって決まります。[Choose an editable format](../references/modeling-decisions.md#choose-an-editable-format)
- **プレイ時の大きさ（play size）**は、通常のプレイ距離や視点で見える大きさです。その大きさで模様や隙間が見分けられるかを確認します。[Decide what the player should see](../references/finish-quality.md#decide-what-the-player-should-see)
- **テクセル密度（texel density）**は、モデルの長さ 1 単位に割り当てられるテクスチャの画素数です。面と画像の対応を示す UV の縦横それぞれで確認します。[Choose texture resolution and dimensions](../references/modeling-decisions.md#choose-texture-resolution-and-dimensions)
