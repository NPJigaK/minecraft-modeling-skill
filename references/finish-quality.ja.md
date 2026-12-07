# プレイ時の大きさでモデルを仕上げる

[English](finish-quality.md)

## プレイヤーに何が見えるべきかを決める

縮尺と描き込みを比較できる実在の作例を選ぶ。何を残せば原作らしく見えるかは依頼に添えられた資料から取る。くちばしの長い生き物なら、斜めの輪郭でも突き出た長さが見えるか。目元の模様で見分ける生き物なら、その形と位置がプレイ時の大きさでも読めるか。握りが片側に張り出した道具なら、外形と、握りの奥に空く穴を見比べる。細部を詰める前に、保存したモデルを参考画像と同じ向きから描画し、比率を確かめる。

Cobblemonのポリゴン２は具体例になる。突き出たくちばしは4 × 2 × 5の立体で、目・瞳・閉じ目の部品には板を使っている。別の作品で固定の模様を表現するなら、胴体に直接描く方法もある。何を突き出させるか、動かすか、表情で切り替えるかによって表現を選ぶ。Cobblemonのヒトカゲの教材ではテクスチャ作成時にドット密度を16×に設定する。これは同プロジェクトでの制作手順である。[固定版のポリゴン２のモデル](https://gitlab.com/cable-mc/cobblemon/-/raw/b2167a99028f940acdbfa99be7e12d4faa5d902b/common/src/main/resources/assets/cobblemon/bedrock/pokemon/models/0233_porygon2/porygon2.geo.json)・[Cobblemonの制作教材・Step 4と6](https://wiki.cobblemon.com/index.php/Tutorials/Creating_A_Model)

## 基準のドット密度で描く

指定されたドット密度を使う。指定がなければ、同じ縮尺で並べた比較相手の密度に合わせる。その密度で輪郭と主な色面を作り、想定の表示サイズで見る。その面の密度に指定がなく、形や色を調整しても識別点や材質の手掛かりが消えるときは、該当する面のドットを細かくした案を比べる。『ベン10』の錠と鎖は、これで描き分けられた原作の細部の例。[Blockbenchのスタイルガイド](https://www.blockbench.net/wiki/guides/minecraft-style-guide/)・[『ベン10』の開発者Q&A](https://www.minecraft.net/en-us/article/ben-10-dlc--dev-q-a)

仕上げと同じ照明で小さな範囲を試し塗りする。金属なら、縁に沿って短く段のついたハイライトを置くと面の折れを読ませられる。染めた布なら、暗いドットのまとまりを折り目や重なりに置く。発光素材なら光の芯をつくり、周縁を一段暗くして枠を読みやすくする。広い面には描き込まない余白も残せる。縮小しても見せたいアクセントを見つけられるか、隣の面につながる光や縫い目の位置が合うかを確かめる。形と材質に応じてドットの置き方を変える。本編のキツネ担当者はドットをまとめて描く方法を、Athina Lauは小さな特徴に色で視線を導く方法を説明している。[キツネ担当者への取材](https://www.minecraft.net/en-us/article/foxes--suspicious-stew--and-more-bedrock0)・[Lauへの取材](https://www.minecraft.net/en-us/article/everyday-genius)・[Blockbenchのスタイルガイド](https://www.blockbench.net/wiki/guides/minecraft-style-guide/)

写真を使うときは、材質や形に沿う色の変化と、撮影時の照明や周囲の映り込みを見分ける。描いたハイライトを別の角度と完成時の照明で見直す。中身の見えるガラスは、表示サイズをそろえて正面と斜めから比べる。外枠や縁に内側の面や芯が隠れる範囲と、広い明部や縁の反射でガラスに見える部分を確かめる。各面の中央に明るい印を置くと、描かれた紋章にも見える。材質や光源が読み取りづらい箇所は、部品の重なり、形、塗りを見直す。[ランタンのモデル比較](../assets/examples/lantern-two-clients/retest/README.ja.md)

元の題材で光る部位があり、導入先が発光描画に対応しているなら、既存のレイヤー、材質、マスクを使う。該当する状態を同じ照明で比べ、どこからどこまで光るかを確かめる。周囲を照らす処理などゲーム上の挙動は、依頼とプロジェクトの既存仕様に従う。[OritechのAssemblerの発光マスク](https://github.com/Rearth/Oritech/blob/bc305674d0356791a4002db2449314afb2c11c41/src/main/resources/assets/oritech/textures/models/assembler_glowmask.png)・[Tremorzillaの描画処理](https://github.com/AlexModGuy/AlexsCaves/blob/4718f4287c65b810aecb211789b45f54d405a94d/src/main/java/com/github/alexmodguy/alexscaves/client/render/entity/TremorzillaRenderer.java)

下の野外用かばんでは、かぶせの折り返しが布地に暗い帯を落とし、短いハイライトが真鍮のバックルの角を回る。高さ32ピクセルでも小さな暖色のワッペンを目印にできる。拡大した部分のドット密度は本体と同じ。[編集用のかばん](../assets/examples/field-satchel/satchel.bbmodel)と[描画済みアトラス](../assets/examples/field-satchel/satchel.png)を一緒に開くと、持ち手の両端と台座の接し方も確かめられる。

![同じかばんの概形と完成品、高さ32ピクセルでの姿、布地とバックルのドットを拡大した比較](../assets/examples/field-satchel/comparison.png)

## 色違いを編集できる形で保つ

同じ輪郭の色違いは、一つの編集用形状を保ち、該当するテクスチャや材質スロットを置き換える。片側だけの紋章や汚れなど、別に描きたい箇所には独立したUV領域を割り当てる。形や位置が異なる箇所は、独立して編集できる部品にする。各色と左右を同じ照明・想定サイズで比べ、共通の特徴が読めることと、非対称の細部が意図した側にあることを確かめる。[Handcraftedの椅子の共通モデル](https://github.com/terrarium-earth/Handcrafted/blob/8d21d1665916850c3fa3bdaf1370c50ec2ca7035/common/src/main/resources/assets/handcrafted/models/block/chair/chair.json)・[オークと赤い座面の指定](https://github.com/terrarium-earth/Handcrafted/blob/8d21d1665916850c3fa3bdaf1370c50ec2ca7035/common/src/main/generated/resources/assets/handcrafted/models/block/oak_chair_red.json)

## 保存したモデルを検査する

インストールしたSkillと保存したモデルのパスに合わせる。`--target` の例の値を、モデル1単位あたりの基準ピクセル数に置き換える。検査にはPythonの標準ライブラリを使う。

```sh
python path/to/skill/scripts/check_model.py model.bbmodel --target 1
```

- **本来の取り付け先を確かめる。** 翼の付け根と肩、ストラップの端と留め金、車輪のハブと車軸など、重要な部品とその支持部を具体的に挙げる。回転中心と親の変換を適用した姿勢で、接合部を横切る方向からも見る。隣の飾りに触れた部品は、一続きと判定されても本来の支持部から浮くことがある。角の一点だけで接していても、支えが見えにくい。ストラップなら両端、可動関節なら可動域の端でも確かめる。浮遊エフェクト、輪の開口、表面から少し離した描画用レイヤーなど、意図した空間は保つ。外れていれば、付け根を移動する、台座の形を直す、回転中心を関節に合わせるといった方法で修正する。
- **見える面ごとにドットの大きさを測る。** 物理PNG上で使うピクセル幅を、描画したモデル上の対応する辺の長さで割り、UとVそれぞれで求める。論理UVから実画像のピクセルに換算し、必要に応じて90度単位のUV回転、表示倍率、アニメーションのフレームも考慮する。幅64ピクセルのPNGを論理幅32のUVで使う場合、UVの4単位は8ピクセルに相当する。幅8モデル単位の面に貼れば1単位あたり1ピクセルになる。細い縁に同じ矩形を使い回すと、その部分だけ細かく見えたり伸びたりする。UV領域を取り直す、塗りを整理する、識別できる太さにするといった方法を試す。アトラス全体を大きくしても面ごとのドット密度は保てる。
- **数値は最終視点で解釈する。** 各面の測定値は `--json`、指名した2部品の接合は `--pair` で確認できる。既定の±20%は調べる面を拾うための幅。プロジェクトに合わせて `--relative-tolerance` で変更できる。極端に細かい面・粗い面・UとVでドットの大きさが違う面を調べる。単色の面では多くのピクセルを割り当てても見た目に差が出ない場合がある。例外はテクスチャを貼ったプレビューで再確認し、輪郭・材質・ドットの配置もそこで評価する。[UVとドットの大きさの混在](https://www.blockbench.net/wiki/guides/minecraft-style-guide/)

同梱の形状検査は、面ごとのUVを持つGeneric Model v5の直方体を保存時の静止姿勢で扱う。メッシュでは変換後の三角形で接合部を調べ、表面に沿って長さを測る。アニメーションやゲーム内での使用がある場合は、必要なポーズ・表示変換でも外観を確認する。検査スクリプトの範囲外の機能は、その機能を描画できるローカル環境で確かめる。
