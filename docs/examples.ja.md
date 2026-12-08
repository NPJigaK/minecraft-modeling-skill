# モデリングの作例

[English](examples.md)・[README](../README.ja.md)

## 野外用かばんのモデルとインベントリアイコン

[野外用かばんの比較図](../assets/examples/field-satchel/comparison.png)の **Finished model** は、布のかぶせ、革の持ち手、真鍮のバックルを描き分けた小物の完成見本です。モデルとテクスチャを一緒に開くと、持ち手の取り付け位置や、バックルの塗りとUVの対応を確認できます。[編集用Blockbenchモデル](../assets/examples/field-satchel/satchel.bbmodel)・[テクスチャPNG](../assets/examples/field-satchel/satchel.png)

インベントリアイコンでは、Astraが右側面を細く残してかばんの厚みを表しました。16×16の原寸でも持ち手の穴が抜けて見え、左のオレンジのワッペンと右の真鍮のバックルを見分けられます。この原寸PNGがアイコンの編集元です。[16×16アイコン](../assets/examples/field-satchel/inventory-icon.png)

![野外用かばんの完成モデルと、インベントリアイコンの原寸・8倍表示](../assets/examples/field-satchel/inventory-icon-preview.png)

## 置けるオブジェクトの完成見本

Astraが制作した卓上ランタンは、取っ手を起こすと全高約13.5単位です。16×16単位の天板に対して、脚が占める広さは約7×6単位です。正面と斜めから見比べると、ガラスの奥の柔らかな琥珀色の灯りに、手前の真鍮枠がどう重なるかが分かります。編集用モデルはBlockbenchで開き、取っ手を起こした状態から倒すまでの動きを確認しました。[編集用Blockbenchモデル](../assets/examples/tabletop-lantern/lantern.bbmodel)・[テクスチャPNG](../assets/examples/tabletop-lantern/lantern.png)

![1ブロックの天板に置いた卓上ランタンと、真鍮の取っ手と琥珀色の灯りを正面・斜めから見た様子](../assets/examples/tabletop-lantern/preview.png)

## 可動生物の完成見本

草原の滑空生物は翼端を体側に沿わせて畳みます。開くと翼が外へ広がり、いったん持ち上がってから水平な滑空姿勢に落ち着きます。横からは輪郭の変化を、斜め後ろからは左右の翼端と翼の付け根を見比べられます。どちらもMinecraft Java版1.21.1とNeoForge 21.1.265で、6ブロック離れた位置から撮影しました。[編集モデル](../assets/examples/grassland-creature-two-clients/fold-study/tucked-wingtip.bbmodel)・[テクスチャ](../assets/examples/grassland-creature-two-clients/fold-study/meadow_glider.png)・[ゲーム画面全体の映像と再生方法](../assets/examples/grassland-creature-two-clients/README.ja.md#ゲーム内での翼の動き)

![Minecraft内で滑空生物が1秒かけて翼を広げる様子を、側面と斜め後ろから同時に見る](../assets/examples/grassland-creature-two-clients/fold-study/glide-in-game.gif)

## 装備の完成見本

Astraが『GUNDAM EVOLUTION』のRX-78-2シールドを制作しました。見た目の参考に使ったのは、原作のUnreal Engineのメッシュとベースカラーテクスチャだけです。くすんだ赤の表板、淡い灰緑の縁、下寄りの金色の十字をドットで描き分け、上下にすぼまる縦長の輪郭、横長に抜けたのぞき穴、背面の握りを立体で表現しました。[編集用Blockbenchモデル](../assets/examples/rx78-shield/rx78-shield.bbmodel)・[テクスチャPNG](../assets/examples/rx78-shield/rx78-shield.png)・[盾単体の4方向図](../assets/examples/rx78-shield/preview.png)

装着プレビューでは、身長32単位のプレイヤーが左手で盾を持っています。左図は下げた姿、右図は前に構えた姿で、盾の高さはどちらも約25単位です。下げたときは下端が床から浮き、構えたときは左目から前方への水平線がのぞき穴を通ります。両方の姿勢で手に重なるのは握りだけです。テクスチャ付きのモデルはBlockbench 5.2.4で開き直し、2つの装着姿勢はゲーム外で確認しました。ゲーム内での装着は未検証です。

![同じ縮尺で、プレイヤーがRX-78-2の盾を左手で下げて持つ姿と、のぞき穴を左目に合わせて構えた姿](../assets/examples/rx78-shield/left-hand-fit.png)

<a name="着用装備の初稿"></a>

## 着用装備の完成見本

Astraが『GUNDAM EVOLUTION』の同じRX-78-2の原作Unreal Engineメッシュと地色をもとに、身長32単位のMinecraftのクラシック体型に合わせて3段階の着用装備を制作しました。この3点が着用時の輪郭「低・中・高」の完成見本です。肩幅や装甲の厚みなどの細部は、題材と利用者の依頼に合わせて調整します。横に見比べると、同じ縮尺で装備の輪郭の違いが分かります。縦に見比べると、両腕を前へ80度上げたときの肩と胸の黄色いダクトの見え方を確認できます。

![同じ体格に着せたRX-78-2の低・中・高を左から比較。上段は両腕を下ろした姿、下段は前に上げた姿。](../assets/examples/rx78-wearable/preset-poses.png)

| 着用時の輪郭 | 見比べるところ | 編集用ファイル |
|---|---|---|
| **低** | 着用時の形と開口はJava版1.21.1の鉄防具に合わせています。兜から着用者の顔が見え、装甲面にRX-78-2の配色と模様を描いています。 | [Blockbenchモデル](../assets/examples/rx78-wearable/low/rx78-armor-low.bbmodel)・[テクスチャ](../assets/examples/rx78-wearable/low/rx78-armor-low.png) |
| **中**（既定） | 肩先が上腕より少し外へ出て、首元に向かって薄くなります。腕を上げても顔と胸の左右のダクトが見えます。 | [Blockbenchモデル](../assets/examples/rx78-wearable/rx78-armor.bbmodel)・[テクスチャ](../assets/examples/rx78-wearable/rx78-armor.png)・[肩を大きく見られる比較図](../assets/examples/rx78-wearable/shoulder-poses.png) |
| **高** | 正面では広い肩装甲が輪郭を変え、横からは前にせり出す胸板と背中のランドセルが厚みを作ります。 | [Blockbenchモデル](../assets/examples/rx78-wearable/high/rx78-armor-high.bbmodel)・[テクスチャ](../assets/examples/rx78-wearable/high/rx78-armor-high.png) |

各ファイルとも、Blockbenchのアニメーションタブで `arms_down` と `arms_forward` を選ぶと同じポーズを呼び出せます。低では `mannequin` を非表示にすると、防具だけを確認できます。低の4つの装備枠は、両ポーズを8方向から照合し、Java版1.21.1の鉄防具と表示される輪郭が一致しました。腕を下ろしたときの両肩の幅は、中で18.4モデル単位、高で24.0モデル単位です。3モデルともBlockbench 5.2.4で開き直して確認しました。ゲーム内での装着は未検証です。

<a name="作業台脇の小型整備アームの初稿"></a>

## 据え置きの可動機械の完成見本

Astraが制作した作業台脇の小型整備アームは、据え置きの可動機械の完成見本です。中央と右のコマを見比べると、灰色の爪先が銅色の継手の両脇に下り、継手を挟んで4分の1ブロック持ち上げる様子が分かります。プレビューに添えた高さ1ブロックの作業台は、床から腕がどこまで届くかの目安です。

編集用モデルにはアームと継手が入っています。`pick_and_lift` を再生すると、両方の爪先が継手に触れる瞬間と、継手が天板を離れる瞬間を確認できます。Blockbench 5.2.4で再生を確認しました。ゲーム内表示は未検証です。[編集用モデル](../assets/examples/workbench-service-arm/service-arm.bbmodel)・[ドットテクスチャ](../assets/examples/workbench-service-arm/service-arm.png)

![床置きの整備アームが待機する姿、爪を開いて部品の両側に下ろす姿、部品を作業台から持ち上げた姿を同じ縮尺で比較](../assets/examples/workbench-service-arm/service-arm-poses.png)

## 動きのあるエフェクトの完成見本

『GUNDAM EVOLUTION』のRX-78-2がハイパー・ハンマーを金属床に当てたときの白い筋を、Astraが再現しました。3コマは同じ衝撃波の20・154・321ミリ秒の姿です。数本の細い筋が着弾点で合流し、大きく広がった瞬間にも太い筋の間から床の継ぎ目が見えます。手元のブラウザで再生すると、向き・伸び・消えるまでの時間を変えて試せます。[オフライン再生と編集方法](../assets/examples/rx78-hammer-shockwave/README.ja.md)・[白い筋の透過PNG](../assets/examples/rx78-hammer-shockwave/air-streaks.png)・[動きの設定](../assets/examples/rx78-hammer-shockwave/shockwave.js)

![タイル床の上に白い筋が現れ、筋の間に隙間を残して広がり、消えていく3コマ](../assets/examples/rx78-hammer-shockwave/preview.png)

## 制作に使うAIモデルの選び方

見た目の再現度を重視する制作では、画像の読み取りや立体の位置関係を捉えるのが得意な上位のAIモデルを選ぶと、仕上がりの向上が期待できます。たとえば、設定画に描かれた生き物の輪郭を捉える作業や、翼が体に沿って自然に畳まれる形を作る作業です。利用するエージェントで選択できる場合は、GPT-6.2 Astraも候補の一つです。[OpenAIによる3D制作の作例](https://openai.com/index/introducing-gpt-6-2-astra-sol/)

RX-78-2 ビーム・ライフルを同じ条件で1回ずつ作ると、GPT-6.2 AstraとSolのどちらも、上に出た照準器と下側の2つの持ち手の位置を再現しました。Astraは奥まった銀色の部品の立体感を拾い、Solは少ない直方体で大きな形を読み取りやすくまとめました。左列は次の工程で原作の3Dデータを使って仕上げた採用候補です。同じ入力から作った初稿は中央と右の2列です。[モデル・テクスチャ・比較条件](../assets/examples/rx78-beam-rifle-model-comparison/README.ja.md)

![仕上げた採用候補・Astra初稿・Sol初稿を、共通の側面・斜め前のカメラで比較](../assets/examples/rx78-beam-rifle-model-comparison/finished-and-first-drafts.png)

## 造形の細かさ

依頼文で造形の細かさを **低・中・高** から選べます。たとえば「この生き物を造形の細かさは中で作って。翼の広い面と、裏側の帯模様は残して」と頼めます。想定の表示サイズで、どこまで形を立体で表現するかの指定です。「中」では表面の塗り方も指定します。

| プリセット | 仕上がりの目安 |
|---|---|
| **高**（新規制作の既定） | 特徴的な曲面、先細り、くぼみを、見て分かる範囲できめ細かく拾います。今回仕上げたRX-78-2の手持ちモデルが一例です。レンズは丸く見え、前方の筒は先端に向かって徐々に細くなります。 |
| **中** | 曲面は広い面とはっきりした段差で表し、明暗はプレイ時にも読めるドットのまとまりで描きます。Astra初稿なら、レンズ枠の段と、レンズ面に置いた黄色のかたまりが目安です。 |
| **低** | 主要な部位を、それぞれ見分けがつく最も単純な立体にまとめます。ランタンの吊り輪なら、穴が開いたままで同じように起こせて、そのランタンだと分かるなら四角い輪にできます。丸さがその型の目印なら、少し角を落として丸い輪郭を残します。副次的な細部は面に描いて表現できます。 |

RX-78-2のライフル2点は、プリセット導入前の作例を見た目の目安として選んだものです。実制作では題材と周囲の世界観に合う作例を参照します。どの段階でも、テクスチャ・部品の接続・必要な動作・保存ファイルには同じ確認を行います。ドット密度は依頼の明示指定を優先し、指定がなければ導入先MODの同種の作例に合わせます。密度が高い場合は、隣り合う複数のドットをまとめて一つのハイライトにできます。[中と高を、形状のみ・テクスチャ付きで見比べる](../assets/examples/rx78-beam-rifle-model-comparison/shape-detail.png)

プリセット名を使わずに手直しを頼めます。**高** の初稿を見て「もう少しマイクラっぽく」と伝えると、エージェントはAstra初稿くらいの **中** を目安に、造形と塗りを手直しします。色、部品の位置、ドット密度は変更を頼んだものだけ変えます。

## 着用時の輪郭

防具など身につける装備では、着たときにプレイヤーの輪郭がどのくらい変わるかを選べます。「これを着られる装備にして」なら **中** から始めます。「この防具を低で」のように段階だけを伝えると、着用時の輪郭に適用します。造形の細かさやドット密度は個別に指定できます。

| プリセット | 着用したときの見え方 |
|---|---|
| **低** | 対象バージョン・装備枠に対応するバニラ防具を着けたときと、形も大きさも同じにします。その面に題材の配色・ダクト・模様を描きます。たとえばRX-78-2のヘルメットなら、額のV字を模様として描きます。 |
| **中**（既定） | プレイヤー本来の体格が読み取れる範囲で、肩当てなど、その装備を見分ける部分を少し張り出させます。AstraのRX-78-2では、肩先が上腕より外へ出ていても、腕を前に上げたときに顔と胸のダクトが見えます。[編集用モデル](../assets/examples/rx78-wearable/rx78-armor.bbmodel)・[同じ角度でのポーズ比較](../assets/examples/rx78-wearable/shoulder-poses.png) |
| **高** | 普段のプレイ距離でも、装備によって着用者の横幅・高さ・奥行きがひと回り大きく見えるところまで、特徴的な部位に量感を持たせられます。CataclysmのIgnitium Armorは、胴の重ね装甲、兜の角、肩当ての突起で各部の輪郭を変える作例です。[作者の防具モデル](https://github.com/lender544/new1.20.1/blob/819937203e22b4fa72fdeccc6c56ad415d65eeef/src/main/java/com/github/L_Ender/cataclysm/client/model/armor/Ignitium_Armor_Model.java) |

どの段階も、着用者の体格と関節位置は共通です。たとえば「着用時の輪郭は低、造形の細かさは高」なら、バニラの兜の形を保ち、細部をテクスチャに描き込みます。手持ちの盾や武器には、通常の造形の細かさを使います。[RX-78-2の3つの装着モデルとテクスチャを見比べる](#着用装備の完成見本)
