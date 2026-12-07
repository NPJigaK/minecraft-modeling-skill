# 制作判断の根拠と適用範囲

[English](modeling-decisions.md)

以下は、迷った特徴から引ける作例。各項の前段は原典で確認できること、後段はこのSkillで採用する判断を示す。

## 比較相手を選ぶ

ウマの開発談でJens Bergenstenは、当時のウマは周囲の動物より細かく、形を簡略化したいと説明している。Java版スナップショット17w45aには新モデルの導入記録がある。制作者Athina Lauは、物を横に並べてモデルの大きさを見積もると話している。Cobblemonの制作Wikiも、ボーンを組む際に似た体形の既存モデルを参照する方法を紹介している。[ウマの制作談](https://www.minecraft.net/en-us/article/meet-horse)・[17w45a](https://www.minecraft.net/en-us/article/minecraft-snapshot-17w45a)・[Lauのインタビュー](https://www.minecraft.net/en-us/article/everyday-genius)・[Cobblemonの制作ガイド・Step 4](https://wiki.cobblemon.com/index.php/Tutorials/Creating_A_Model)

**採用する判断**　制作前に比較用の完成モデルを一つ見る。プロジェクト内の作例が比較に十分でない場合や見つからない場合は外部も探し、役割、形、表示距離、作風が最も近いものを選ぶ。細部を詰める前に、初稿と作例を想定縮尺で並べ、大きさ、輪郭、色、描き込みの密度を比べる。識別点は題材そのものの参照資料から取る。

ギャラリーでは周囲と並んだ完成時の見え方を比べる。親子関係・UV・動作・描画の仕組みは、参照した版のモデル、テクスチャ、動作ファイル、描画処理で該当箇所を確かめる。作例の手法を対象プロジェクトで採用する前に、想定の大きさと関係する向きや状態で試す。[用途別の参照先](use-cases.ja.md)

## ゲーム内での大きさを決める

カエルの初期モデルは、ゲームに入れるとスイレンの葉に収まらなかった。制作陣は大きな目を残して体を縮めた。ウーパールーパーの担当者は、実物より大きくした理由に、個性の出しやすさとタッチ画面での操作のしやすさを挙げている。[カエルの制作談](https://www.minecraft.net/en-us/article/mob-menagerie--frog)・[ウーパールーパーの開発者Q&A](https://www.minecraft.net/en-us/article/caves---cliffs--part-i--dev-q-a)

**採用する判断**　大きさを試すときは「何に対して、どう見えればよいか」を決める。例えば偵察ドローンなら、プレイヤーの肩と並べて小型機らしさと翼の見え方を確かめ、全幅も翼の厚みも調整できる。全幅に指定があればそれを保ち、翼の厚みや胴との色差で輪郭を読ませる。

## 原作らしさを残す

4J Studiosの制作者は、スター・ウォーズの異星人は大きな輪郭が読めるように組み、カイロ・レンではわずかなピクセルで口元を表したと説明している。対象はコラボ用スキン。[4J Studiosの制作インタビュー](https://www.starwars.com/news/minecraft-artists-on-creating-53-new-character-designs-for-the-star-wars-sequel-skin-pack)

**採用する判断**　体格が決め手なら横顔や斜めの輪郭で確認する。顔や配色が決め手なら主要色を戻した状態で確認する。単色のシルエットだけで評価を終えると、顔で見分ける対象を取りこぼす。

## 作風と再現度を判定する

4J Studiosは制作前に各キャラクターの特徴と配色、パック全体の作風を決め、担当者ごとに工程が違っても、完成時には参照資料・色・作風・造形などを照合した。ウマの開発談でも、周囲の動物と並べたときの細かさがモデルを見直す理由になっている。[4J Studiosの制作工程](https://www.starwars.com/news/minecraft-artists-on-creating-53-new-character-designs-for-the-star-wars-sequel-skin-pack)・[ウマの制作談](https://www.minecraft.net/en-us/article/meet-horse)

**採用する判断**　同じ題材の案を比べるときは、同じ参照素材、作風の見本、視点と表示寸法を使う。例えば青緑のレンズ、段付きの真鍮筒、革の握りが特徴の望遠鏡なら、手元でその配置が読め、横から筒の段差が見え、隣の道具と描き込みの密度がなじむかを見る。細い継ぎ目を立体で作った案と絵で描いた案は、どちらもこの条件を満たし得る。段差が消えて棒に見える案や、写実的な細かい反射がちらついてレンズより目立つ案は、その箇所を直す。

連作や一括制作では、対象プロジェクトの比率・ドット密度・命名・書き出し・レビューに関する規約に従う。新しい手順を繰り返し使う前に、代表となる一体を想定の大きさで確認する。保存したモデルと、依頼に含まれる場合はゲーム用の出力を、それぞれ実際に使う経路で読み込む。確認した結果をもとに、どの判断をほかのモデルにも適用するか決める。[4J Studiosの制作工程](https://www.starwars.com/news/minecraft-artists-on-creating-53-new-character-designs-for-the-star-wars-sequel-skin-pack)・[色違いの編集](finish-quality.ja.md#色違いを編集できる形で保つ)

## 突起と平たい部品を作り分ける

Cobblemonのポリゴン２の固定版では、くちばしは幅4・高さ2・奥行き5の直方体。左右の目、瞳、閉じ目用の部品はそれぞれ一軸の厚さがゼロで、親子関係を持つ。バニラ由来の統合版エンダードラゴンにも、厚い翼骨と厚さゼロの翼膜が共存する。[ポリゴン２のモデル定義](https://gitlab.com/cable-mc/cobblemon/-/raw/b2167a99028f940acdbfa99be7e12d4faa5d902b/common/src/main/resources/assets/cobblemon/bedrock/pokemon/models/0233_porygon2/porygon2.geo.json)・[エンダードラゴンのモデル定義](https://github.com/Mojang/bedrock-samples/blob/15701fa9c13923f12662984c32c124327e40e3d3/resource_pack/models/entity/ender_dragon.geo.json)

**採用する判断**　厚みで輪郭が決まるところ、薄くても独立した状態が必要なところ、表面の色だけで済むところを見分ける。目の表現を選ぶときは、閉じたり視線を変えたりする要件も見る。ここで参照しているのは完成した部品構成であり、各制作者がその構成を選んだ動機はモデル定義からは分からない。

## 関節とポーズを確認する

Microsoftのロボット教材は、動く部位ごとにどこを中心に回るかを考え、ボーンの回転中心を置く工程を示す。Cobblemonの制作Wikiでも、ジュカインの腕を例に親子関係を説明している。[Microsoftのロボット教材](https://learn.microsoft.com/ja-jp/minecraft/creator/documents/entitymodelingandanimation?view=minecraft-bedrock-stable)・[Cobblemonの制作ガイド・Step 4](https://wiki.cobblemon.com/index.php/Tutorials/Creating_A_Model)

**採用する判断**　モデルの可動性は、一つの編集ファイルで代表ポーズを再現して確かめる。動く軌道が分かるなら、可動モデルだけを納品する場合も、途中の姿勢で部品の外れ、めり込み、新しく見える面の塗り残しを確認する。再生を依頼された場合は、実際の再生経路で動く順序と速度も確認する。

自由にポーズを付けるモデルでは、同じ翼を動かして開閉する方法を優先する。滑空生物の作例では、設定画で左右の翼裏に淡い帯が二本ずつある。広げた翼を上と下から確認し、それから横から見ながら畳む。途中で裏面がこちらを向いていれば帯が見えてよい。その面が体側に畳み込まれるにつれて帯が隠れるかを見る。広げた翼の上面にも帯があれば、塗りと面のUVを確認する。開いた状態では裏だけに帯があるのに畳むと外を向くなら、肩と手首の回し方を確かめる。どちらも[滑空生物の試作](../assets/examples/grassland-creature-two-clients/README.ja.md#参照する作例を指定した結果)で実際に起きた。

設定画と同じ視点から、畳んだ翼端が尻に対してどこまで伸びるかを見比べる。ポーズを保存できる形式なら、次のエージェントが編集用モデルから「翼を畳む」「翼を広げる」を呼び出せるかも確かめる。開翼・閉翼を別々の静止した展示物として依頼された場合は、それぞれの姿勢に合う造形にしてよい。

## 試作で残すものを変える

ファントムの開発者は、試作の口がゲーム内で人形のように見え、ゲーム上の役割もなかったため外したと語っている。胴や翼の節も減らした一方、怖さを出すために骨格を見せた。[ファントムの新旧モデルと制作談](https://www.minecraft.net/en-us/article/meet-phantom)

**採用する判断**　動かした結果が意図とずれたら、その部品が何を伝えるはずだったかを見直す。特徴を損ねる細部は省略できる。逆に、識別やキャラクター性が失われたら、色や部位を戻して比較する。

形を部分修正したら、普段のプレイ距離で輪郭全体を見る。翼の中央を広げる作例では、肩の取り付け位置、翼端、帯の位置を保つ。段差があっても先細りの一枚の翼に見えれば、その段差を残す。中央だけ別の板を足したように見えるときは、翼の一部に見えるところまで隣り合う縁を少し整える。開いた翼を修正前後で裏から見比べ、輪郭と二本の帯の位置を確かめる。[翼幅を広げた修正前後の比較](../assets/examples/grassland-creature-two-clients/README.ja.md#引き継ぎで維持できたもの)

### 既存作品を移すときの追加と新しいデザインの追加

4J Studiosは『スター・ウォーズ』の異星人をスキンに移す際、原作の輪郭を読み取れるようにするため追加の立体を使えたと説明している。『Ben 10』の制作陣は、ケビンの錠と鎖の首飾りを描き分けるためにテクスチャの解像度を上げた。どちらも参照元の具体的な特徴と、Minecraft上で選んだ表現を対応させられる。ファントムで怖さを増す骨格表現が加わったのは、開発者が新しいモブそのものを設計し直す場面だった。[4J Studiosの制作談](https://www.starwars.com/news/minecraft-artists-on-creating-53-new-character-designs-for-the-star-wars-sequel-skin-pack)・[Ben 10の制作談](https://www.minecraft.net/en-us/article/ben-10-dlc--dev-q-a)・[ファントムの制作談](https://www.minecraft.net/en-us/article/meet-phantom)

子ヒツジの試作では、毛が多い案は実際にはできない毛刈りができそうに見えることも理由となり、採用されなかった。見た目に追加した特徴からプレイヤーが何を期待するかを確かめられる例である。[子ヒツジの担当アーティストによる説明](https://www.minecraft.net/ja-jp/article/first-features-minecraft-cutest-drop-yet-jp)

**採用する判断**　元資料に見えるアンテナがゲーム内で消えるなら、太くしたり表現用の直方体を足したりする。既存の鳥型デザインにくちばしや着陸脚を足すには、その部位が元資料にあるか、デザイン変更の依頼が必要になる。器官や装備に見えるテクスチャの描き込みも同じように判断する。

### 描画の軽量化を頼まれた場合

描画負荷を下げたいという依頼があるときだけ行う。まず、必要なすべての姿勢で隠れる面を整理するなど、選ばれた見た目と動きを保てる箇所から手を入れる。さらに手を入れると普段のプレイ距離でも見た目が変わる場合は、その大きさと同じ視点で前後を見せ、採用するか確認する。描画負荷の低下を報告するのは、ゲーム内で変更前後を同じ個数・シーン・視点・描画設定で実測し、改善を確認できた場合に限る。実測できなければ、確認できたアセットの変更内容を伝える。

## 解像度と寸法を決める

固定版のガストには、72×72の面へ16×16のUV領域を対応させる定義がある。Cobblemonの制作WikiのStep 6は、ヒトカゲの例でテクスチャの作成手順と対象プロジェクト用の密度設定を説明している。Blockbenchのスタイルガイドでは、部位ごとのドットの大きさがずれる例やUVの伸びを図で確認できる。[ガストのモデル定義](https://github.com/Mojang/bedrock-samples/blob/15701fa9c13923f12662984c32c124327e40e3d3/resource_pack/models/entity/ghast.geo.json)・[Cobblemonの制作ガイド・Step 6](https://wiki.cobblemon.com/index.php/Tutorials/Creating_A_Model)・[Blockbenchの図解](https://www.blockbench.net/wiki/guides/minecraft-style-guide/)

**採用する判断**　画像全体の解像度、面ごとのUV、ゲーム内で見えるドットの大きさを区別する。依頼に指定されたドット密度を使い、指定がなければ導入先で使われている密度に合わせる。命名と書き出しはプロジェクトの規約に従う。解像度を見直す前に、選んだ密度で見え方を確かめる。[基準のドット密度の決め方](finish-quality.ja.md#基準のドット密度で描く)

## 編集形式を選ぶ

Blockbenchの形式比較表では、Java Block/Item、Bedrock Model、Generic Modelなどが共通して `.bbmodel` で編集内容を保存できる。Generic Modelの形式IDは `free`。Blockbench 5.2.4の実装では直方体の回転、ボーン、アニメーションに対応している。[公式の形式比較](https://blockbench.net/wiki/blockbench/formats/)・[Generic Modelの定義（5.2.4）](https://github.com/JannisX11/blockbench/blob/v5.2.4/js/formats/generic.ts)

**採用する判断**　導入先が決まっていない新作の編集用原本には、これらの機能を備えたGeneric Modelを使う。用途が判明している新作は、初めからその形式の回転・可動・UVの制約内で設計する。形式比較表が示すのは用途と機能であり、この既定値の根拠も用途への適合性に置く。

## ゲーム用の出力を照合する

Blockbenchは編集プロジェクトを `.bbmodel` で保存する。Fabricのモブ作例ではモデルクラス、描画クラス、PNGとその登録までをたどれる。NeoForgeにもエンティティの描画経路と登録の解説がある。統合版の公式チュートリアルでは、ロボットの形状とPNGをクライアント側のエンティティ定義から参照する。[Blockbenchの保存形式](https://blockbench.net/wiki/docs/bbmodel/)・[Fabricのモブ作例](https://docs.fabricmc.net/develop/entities/first-entity)・[NeoForgeの描画ガイド](https://docs.neoforged.net/docs/entities/renderer/)・[統合版のロボット作例](https://learn.microsoft.com/ja-jp/minecraft/creator/documents/introductiontoaddentity)

**採用する判断**　編集用モデルの保存と、ゲームが読み取るモデルへの書き出し・接続は、別々に確かめる。既存MODでは対象版と依存を先に特定し、資料の版を合わせる。プロジェクトが独自の読み込み方式を持つ場合は、実際に使われている同種のモデルの経路を優先する。

## 開発環境で検証する

`.bbmodel` はJSONで、Blockbenchの公式文書には保存形式の版によってグループの格納方法や回転キーの向きが変わった例がある。検査や描画には納品ファイルが宣言する形式・版を使う。[Blockbenchの保存形式と変更履歴](https://blockbench.net/wiki/docs/bbmodel/)

保存したファイルを、Blockbenchなしで再検証できる方法を使う。エディターの指定がある依頼では、求められた挙動をその環境でも確認する。

- **データの整合性**　使われている面からテクスチャが解決できるか、階層が実在する部位を参照しているかを読む。動きがあるなら、回転中心や開始・終了姿勢、再生時間を元資料と照合する。一般のJSON・画像ライブラリでも確認できる。
- **見た目**　実際に保存した形、UV、テクスチャ、親子の変換を使って描画する。途中で別の形式を使う場合は、比較したい部位・ポーズ・材質が変換後にも残っているかを確かめる。使った描画手段で扱えない機能が見え方に影響するなら、その範囲を示す。
- **導入先での動作**　エディターで再生する依頼には対象エディター、既存MODで表示する依頼にはプロジェクトの開発クライアントが適する。実行できた範囲に合わせて、データ照合・プレビュー・実際の読み込みや再生のどこまで確認したかを報告する。

