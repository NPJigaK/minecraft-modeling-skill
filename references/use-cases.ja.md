# 用途別の作り方と作例

[English](use-cases.md)

ウマの開発談では、ほかの動物と並べたときの細かさが見直しの基準になった。制作者Athina Lauは、小物や機械も手がけ、隣に物を置いて大きさを合わせることや、遠くから読ませたい細部の色差について説明している。そこで、モブは似た体格の一体、設置物は支持面と隣のブロック、手持ち品は持つ手を比較相手にする。この置き換えは、制作証言を各用途に応用した本Skillの判断である。[ウマの制作談](https://www.minecraft.net/en-us/article/meet-horse)・[Lauの制作例](https://www.minecraft.net/en-us/article/everyday-genius)・[ほかの制作判断と根拠](modeling-decisions.ja.md)

## 可動モブ

似た役割のモブと比べて、ゲーム内での大きさ、特徴が読める角度、必要な可動域を決める。元のモデルから可動部を読み取り、付け根の位置を保って先端がどう動くかを見る。試験用のポーズは編集時に関節に与えられる。

他作品の生き物を移すときは、同じ体高・姿勢にそろえ、真横か斜めから比較する。くちばしの張り出しや、畳んだ翼と胴の間に見える空間など、見分ける決め手になる比率を確かめる。くちばしの張り出しにはCobblemonのポリゴン２、既存の動きを調べるには同プロジェクトのアニメーションガイドが参考になる。同じカメラから展開時と折り畳み時を見比べ、動きの途中で付け根から浮く箇所や、新しく見える面の塗り残しも確かめる。[固定版のポリゴン２のモデル](https://gitlab.com/cable-mc/cobblemon/-/raw/b2167a99028f940acdbfa99be7e12d4faa5d902b/common/src/main/resources/assets/cobblemon/bedrock/pokemon/models/0233_porygon2/porygon2.geo.json)・[Cobblemonのアニメーションガイド](https://wiki.cobblemon.com/index.php?title=Tutorials/Animation_Replacement)

鳥型メカの作例には、青緑の胴と左右のオレンジの翼がある。翼は各グループのY回転を左−70度・右＋70度にすると畳める。芯となる輪郭と色の配置は元の3Dデータに合わせている。テクスチャだけを編集したい場合は同梱のPNGを使う。[元のglTF](../assets/examples/wing-mech/bird.gltf)・[編集用モデル](../assets/examples/wing-mech/bird-mech.bbmodel)・[テクスチャ](../assets/examples/wing-mech/bird-mech.png)・[2姿勢の比較](../assets/examples/wing-mech/bird-mech-preview.png)

Java版での接続例には、既存のオウムの「座る」という状態を使った。通常は翼を広げ、座ると左右の翼を1秒で畳む。編集用原本には関節があり、時間をかけて姿勢を変える処理はレンダラー側にある。Java 1.21.1、Fabric Loader 0.20.1、Fabric API 0.116.18+1.21.1、Mojangマッピングを使うテスト用のクライアント実装である。[クライアント登録](../assets/examples/java-1.21.1/wing-mech-fabric/src/trial/birdmech/BirdMechClient.java)・[状態と翼の角度の対応](../assets/examples/java-1.21.1/wing-mech-fabric/src/trial/birdmech/BirdMechModel.java)

この作例の形状を再生成するには、`wing-mech-fabric` で `python generate.py ../../wing-mech` を実行する（Python 3.11以降）。この鳥の胴と翼の編集データ、元のglTFの回転、同梱PNGから、サンプルのJava頂点データとテクスチャを書き出す。参考にする箇所は、自分のプロジェクトがモデルをどの形式で読み込むかに合わせて選ぶ。[この鳥の変換コード](../assets/examples/java-1.21.1/wing-mech-fabric/generate.py)

ゲーム画面では、左の個体を座らせたまま、右の個体を同じカメラから撮影した。右の個体を見ると、広げていた両翼が根元を保ったまま回転し、左の個体と同じ姿勢に畳まれる。動かない胴体と床の模様が比較の目印になる。[展開](../assets/examples/java-1.21.1/wing-mech-open.png)・[途中](../assets/examples/java-1.21.1/wing-mech-folding.png)・[折り畳み](../assets/examples/java-1.21.1/wing-mech-folded.png)

## 設置ブロック

1. 実際に接する床・壁・天井のどれを基準にするか決める。卓上ランタンなら、底面を天板に合わせ、持ち手の穴が斜めからも読めるようにする。留め具や金属の縁は、まず少数の色で描き分ける。
2. 対象版の同種ブロックで、ブロック状態からモデル・面・テクスチャをたどる。面を省略する設定は、隣接ブロックに本当に隠れる面に使う。内側の柱や天板から浮いた細部に設定すると、隣にブロックを置いたときに見えるべき面が消えることがある。
3. 作業用のワールドで実際に置く。接地を横や斜めから見て、机や隣のブロックに対する大きさ、視点を変えたときに消える面やちらつく模様を確認する。吊り下げ・方角・点灯など依頼対象の状態を切り替えて見る。輪郭が変わるなら、既存の選択枠や当たり判定との関係も確かめる。

家具や小物は、想定する設置高さで周囲の家具と比べる。Handcraftedの椅子は共通モデルに木枠と座面のテクスチャを別々に指定する。部屋の反対側から木と布を見分けられるか、脚が床に接するかを確かめる。動く小物では、Supplementariesの地球儀が、四角い形でも台座と傾いた軸での回転から用途が伝わる例になる。斜めから、静止時と可動中の輪郭と接合部を見る。[Handcraftedの椅子のバリエーション指定](https://github.com/terrarium-earth/Handcrafted/blob/8d21d1665916850c3fa3bdaf1370c50ec2ca7035/common/src/main/generated/resources/assets/handcrafted/models/block/oak_chair_red.json)・[Supplementariesの地球儀の描画処理](https://github.com/MehVahdJukaar/Supplementaries/blob/2270969c3d27a4789eaf26a1eeeb5b812a3593f1/common/src/main/java/net/mehvahdjukaar/supplementaries/client/renderers/tiles/GlobeBlockTileRenderer.java)

Java 1.21.1ではブロック状態がモデルを参照し、モデルが面やテクスチャを指定する。別版・カスタム描画ではプロジェクトが実際に読む入口を使う。[NeoForge 1.21.1のモデル・ブロック状態の解説](https://docs.neoforged.net/docs/1.21.1/resources/client/models/)

卓上ランタンの作例を試すには、同梱の `mariner-pack` フォルダーをJava 1.21.1のテスト用ゲームディレクトリの `resourcepacks` に置き、ゲーム内で有効にする。通常のランタンを床や机の上に設置すると、銅の台座、琥珀色の灯室、緑青の屋根が表示される。底面の高さをモデルで調べ、ゲーム画面で台座が天板に接することと、持ち手の穴が残ることを確かめた。対象は地上設置の状態（`hanging=false`）。[パック定義](../assets/examples/java-1.21.1/mariner-pack/pack.mcmeta)・[編集できるモデルJSON](../assets/examples/java-1.21.1/mariner-pack/assets/minecraft/models/block/lantern.json)・[テクスチャ](../assets/examples/java-1.21.1/mariner-pack/assets/mariner/textures/block/harbor_lantern.png)・[設置したゲーム画面](../assets/examples/java-1.21.1/lantern-placed.png)

統合版が対象なら、ブロック定義の `minecraft:geometry` とリソースパック内の形状の識別子を照合する。[Microsoftのブロック形状リファレンス](https://learn.microsoft.com/en-us/minecraft/creator/reference/content/blockreference/examples/blockcomponents/minecraftblock_geometry?view=minecraft-bedrock-stable)

## 手持ち3Dアイテム

手持ちモデルの単体制作では通常、編集用モデル、PNGテクスチャ、完成プレビュー一つを渡す。ゲームで使えるアイテムまで頼まれたときは、手に持った姿とアイテム欄の両方を仕上げる。アイコンの絵柄や形式に指定があれば、それに従う。

1. 先端・握り・向きがどこで読めるかを決める。望遠鏡なら、段のある筒、対物レンズの色、握る部分の太さを先に作る。細かい刻みは、プレイ距離で材質を伝えるものを残す。
2. 対象アイテムが通常時・使用中・インベントリでどのモデルを読むか調べる。手に対する回転・移動・倍率は表示場面に合わせて調整する。手で隠れる模様や握りから手が離れる問題は、モデル全体を作り直す前に、その場面の持たせ方を変えて見比べる。
3. 通常の一人称では、その品を見分けられ、どちらに向けて持っているかが分かり、前方も見えていれば、握りの端が少し画面外に出てもよい。識別に必要な特徴が隠れたら、一人称での持たせ方を調整し、画面を見直す。三人称では手と握りの位置、筒の向き、胴体への食い込みを見る。左右で形や握りが変わる品は反対の手も試す。使用中に画面表示が切り替わる品は、通常の手持ちと別に確認する。
4. 現在のアイテム欄を実際の枠の大きさで確認する。専用アイコンがあるなら、修正後もそのアイテムだと見分けられる限り引き継ぐ。色や輪郭が別物に見えるようになった場合は、アイコンと枠サイズに縮めた修正版を並べて見せ、描き直すか確認する。枠内に3Dモデルを表示するアイテムでは、角度と倍率を調整し、隣の道具と見比べる。棒に見える望遠鏡ならレンズと段のある側面が一緒に見える角度を試す。それでも識別しにくく、同種の道具が専用アイコンを使っていれば、プロジェクトの方式でアイコンを描いて組み込み、手には引き続き3Dモデルが表示されることも確かめる。

小型の道具では、Exposureのカメラが手に持つときの位置・角度と、アイテム欄用モデルを用意している。手元では握りとレンズの張り出しを確認し、アイテム欄では枠の大きさで特徴的な形を読み取れるか確かめる。[Exposureのカメラの表示設定](https://github.com/mortuusars/Exposure/blob/6b757575c097165fd7526185c86c8b4ba71b6391/common/src/main/resources/assets/exposure/models/item/camera.json)・[Exposureのアイテム欄用モデル](https://github.com/mortuusars/Exposure/blob/6b757575c097165fd7526185c86c8b4ba71b6391/common/src/main/resources/assets/exposure/models/item/camera_gui.json)

Java 1.21.1では同じ望遠鏡でも通常のアイテムモデルと手に持ったときの専用モデルがある。さらにJava 1.21.4ではクライアント側のアイテム定義に新しい仕組みが入った。サンプルのファイル配置を別版で使うときは対象版の入口から確認する。[NeoForge 1.21.1のモデル解説](https://docs.neoforged.net/docs/1.21.1/resources/client/models/)・[Java 1.21.4の公式変更記録](https://www.minecraft.net/en-us/article/minecraft-java-edition-1-21-4)

卓上ランタンと同じパックを有効にして、通常の望遠鏡を右手に持つ。2つの入口が、同じ真鍮の筒と革巻きのモデルを参照する。一人称の初稿では握りが画面の端で切れたため、手持ち時の角度と縮尺を調整した。右手の通常時は、一人称でレンズと革巻きが見え、三人称で手が握りに重なることを確認した。[アイテムの入口](../assets/examples/java-1.21.1/mariner-pack/assets/minecraft/models/item/spyglass.json)・[手持ちの入口](../assets/examples/java-1.21.1/mariner-pack/assets/minecraft/models/item/spyglass_in_hand.json)・[形状と表示設定](../assets/examples/java-1.21.1/mariner-pack/assets/mariner/models/item/soundings_glass.json)・[テクスチャ](../assets/examples/java-1.21.1/mariner-pack/assets/mariner/textures/item/soundings_glass.png)・[一人称](../assets/examples/java-1.21.1/spyglass-first-person.png)・[三人称](../assets/examples/java-1.21.1/spyglass-third-person.png)

統合版で装備時の3D形状を作る場合は、既存のattachableが形状・材質と一人称／三人称の姿勢をどう結んでいるかをたどる。[Microsoftの装着モデル作例](https://learn.microsoft.com/en-us/minecraft/creator/documents/attachables?view=minecraft-bedrock-stable)

## 身につける装備

着用状態を正面と側面から確認する。つばの広い帽子なら、Iron’s Spells ’n SpellbooksのPyromancer Armorを参考に、つばの張り出しと先端の折れ方を見る。関節にかかる装甲は、何に取り付くかをたどる。CataclysmのIgnitium Armorは上腕への取り付け例になる。自然に立った姿勢と、腕を上げるなど装備の形に関わる動作を比べ、装甲が取り付け先と一緒に動き、体や隣の装備にめり込まないかを見る。ゲームに組み込む場合は、対象の装備時の描画経路で確かめる。[Pyromancer Armorのモデル](https://github.com/iron431/irons-spells-n-spellbooks/blob/3d6165c75f374e2924016201699f4aa1f573baea/src/main/resources/assets/irons_spellbooks/geo/pyromancer_armor.geo.json)・[Ignitium Armorのモデル](https://github.com/lender544/new1.20.1/blob/819937203e22b4fa72fdeccc6c56ad415d65eeef/src/main/java/com/github/L_Ender/cataclysm/client/model/armor/Ignitium_Armor_Model.java)

## 機械・乗り物

資料にブースト中の機体が写っている場合は、依頼文から作る状態を選ぶ。

| 依頼 | 作るものと確認する点 |
| --- | --- |
| 「この機体をモデルにして」 | 噴射口まで作る。ブースト演出があるMODに組み込む場合は、ゲーム内で静止時とブースト時を見比べ、既存の炎が噴射口の開口部から、その口が向く方向へ出るかを確かめる。 |
| 「ブースト中の姿で飾りたい」 | 指定のポーズで見える噴射炎も含める。展示モデルを横から見て、炎の根元が噴射口につながり、向きが合っているかを確かめる。 |
| 「噴射の動きも作って」 | 動きの資料や導入先の既存演出を基に、点火、噴射中の様子、炎が消えるまでを作る。最後まで再生し、炎が見えている間は根元と向きが噴射口に合っているかを確かめる。 |

- 関節のある機械はCreateのMechanical Armを開き、どの部品が分かれているかを見る。関節が見える角度から台座・腕・先端を見比べ、作業に使う可動域で接合が保たれるか確かめる。[Mechanical Armの部品](https://github.com/Creators-of-Create/Create/tree/37ea4afcfe5bf85875d4b0749798a45330070a1f/src/main/resources/assets/create/models/block/mechanical_arm)
- 筐体内で動く機械はOritechのAssemblerのモデルと動作を開き、状態ごとにどの部品が動くかを見る。待機時と稼働時などプレイ中に現れる状態を同じ角度から比較し、筐体越しに可動部を追えるか、発光する部位が光源として読み取れるかを確かめる。[Assemblerのモデル](https://github.com/Rearth/Oritech/blob/bc305674d0356791a4002db2449314afb2c11c41/src/main/resources/assets/oritech/geckolib/models/block/models/assembler.geo.json)・[Assemblerの動作](https://github.com/Rearth/Oritech/blob/bc305674d0356791a4002db2449314afb2c11c41/src/main/resources/assets/oritech/geckolib/animations/block/models/assembler.animation.json)
- 脚や装備が動く乗り物では、Armisticeの脚部と胴体の原本を開き、脚の階層と装備の取り付け位置を見る。普段のプレイ距離で静止姿勢と代表動作を比べる。部品の重なりを避けた横や斜めから、どの部品が関節に追従し、どの装備が胴に固定されるかを確かめる。[Sahelanthの脚部原本](https://github.com/SpiritGameStudios/Armistice/blob/79832039d0e1911990bfaed4dccea2e248fe35c0/src/main/resources/assets/armistice/mecha_models/chassis/sahelanth.bbmodel)・[Observationの胴体原本](https://github.com/SpiritGameStudios/Armistice/blob/79832039d0e1911990bfaed4dccea2e248fe35c0/src/main/resources/assets/armistice/mecha_models/hull/observation.bbmodel)
