# Minecraft Modeling Skill

[![リリース](https://img.shields.io/github/v/release/NPJigaK/minecraft-modeling-skill?label=release)](https://github.com/NPJigaK/minecraft-modeling-skill/releases/latest)
[![独自ライセンス](https://img.shields.io/badge/license-Custom-blue)](LICENSE.ja.md)
[![SkillSpectorスキャン](https://github.com/NPJigaK/minecraft-modeling-skill/actions/workflows/skillspector.yml/badge.svg?branch=main)](https://github.com/NPJigaK/minecraft-modeling-skill/actions/workflows/skillspector.yml?query=branch%3Amain)

[English](README.md)

参考画像・3Dファイル・文章から、編集できるMinecraftモデルとテクスチャを作るAgent Skillです。Java版向けのアイテム、ブロック、可動モブ、装備を制作でき、既存MODの描画方式にも合わせられます。

| 野外用かばんのアイコン | 草原の滑空生物 | RX-78-2 シールド |
|---|---|---|
| ![野外用かばんと16×16のインベントリアイコン](assets/examples/field-satchel/inventory-icon-preview.png) | ![翼を広げた草原の滑空生物](assets/examples/grassland-creature-two-clients/fold-study/final-open.png) | ![4方向から見たRX-78-2のシールド](assets/examples/rx78-shield/preview.png) |
| [作例](docs/examples.ja.md#野外用かばんのモデルとインベントリアイコン)・[編集用PNG](assets/examples/field-satchel/inventory-icon.png) | [作例](docs/examples.ja.md#可動生物の完成見本)・[Blockbenchモデル](assets/examples/grassland-creature-two-clients/fold-study/tucked-wingtip.bbmodel) | [作例](docs/examples.ja.md#装備の完成見本)・[Blockbenchモデル](assets/examples/rx78-shield/rx78-shield.bbmodel) |

[ほかの作例を見る](docs/examples.ja.md)

## Quick Start

1. **ワークスペースに導入します。** プロジェクトを開き、使いたいエージェントに次の文を貼り付けます。

   > [minecraft-modeling-skill v0.1.0](https://github.com/NPJigaK/minecraft-modeling-skill/tree/v0.1.0) を、このワークスペースで使えるようにインストールしてください。

   複数のワークスペースで使いたい場合は、**グローバルに導入**します。

   > [minecraft-modeling-skill v0.1.0](https://github.com/NPJigaK/minecraft-modeling-skill/tree/v0.1.0) を、このエージェントでユーザー全体から使えるSkillとしてインストールしてください。

   手動で入れる場合は `git clone --branch v0.1.0 https://github.com/NPJigaK/minecraft-modeling-skill.git` で対象の版を取得し、エージェントのSkill設定からクローンしたフォルダーを登録します。

2. **[野外用かばんの参考画像](assets/examples/field-satchel/comparison.png)を添付し**、次の文を送ります。

   > minecraft-modeling-skill を使って、画像の「Finished model」にある野外用かばんをMinecraft Java版の手持ちアイテムにしてください。持ち手の穴、オレンジのワッペン、真鍮のバックルを残してください。編集できるBlockbenchモデル、PNGテクスチャ、完成プレビューを納品してください。

   納品された `.bbmodel` とPNGを一緒にBlockbenchで開くと、見た目を確認して手直しできます。

**更新する場合**も、[GitHub Releases](https://github.com/NPJigaK/minecraft-modeling-skill/releases)で使いたい版を選び、そのリンクをエージェントに渡して、導入済みのSkillを更新するよう頼みます。

## 入力素材の対応表

| 入力 | 確認した範囲 |
|---|---|
| 画像・設定画 | CodexとGitHub Copilotで、テクスチャ付きで編集できる[ランタン](assets/examples/lantern-two-clients/left-clasp/fresh-sessions/README.ja.md)と[可動生物](assets/examples/grassland-creature-two-clients/README.ja.md)を制作。 |
| 文章 | 文章と側面ラフをもとに[小型整備アーム](docs/examples.ja.md#据え置きの可動機械の完成見本)を制作。 |
| Blockbench（`.bbmodel`＋PNG） | 両エージェントで既存の[生物モデルとテクスチャ](assets/examples/grassland-creature-two-clients/README.ja.md#引き継ぎで維持できたもの)を修正。 |
| glTF 2.0（`.gltf`） | [鳥型メカのglTF](assets/examples/wing-mech/bird.gltf)から[編集用モデル](assets/examples/wing-mech/bird-mech.bbmodel)を制作。 |
| Unreal Engine | UE 4.27のCook済みメッシュとテクスチャから[編集用アイテム](assets/examples/rx78-beam-rifle-model-comparison/README.ja.md#unreal-engineのアセットから仕上げる)を制作。 |
| GLB・FBX・Unity | 読み込み可否はプロジェクトやツールに依存。これらを入力とする一連の制作は未検証。 |

## 出力・導入先の対応表

| 導入先 | 確認した範囲 |
|---|---|
| Java版リソースパック | [Java版1.21.1](assets/examples/java-1.21.1/lantern-placed.png)で設置型ランタンと手持ちの望遠鏡を確認。 |
| Java版MOD・NeoForge | Java版1.21.1とNeoForge 21.1.265で[滑空生物の翼の動き](assets/examples/grassland-creature-two-clients/README.ja.md#ゲーム内での翼の動き)を確認。 |
| Java版MOD・Fabric | Java版1.21.1とFabricで[鳥型メカの翼の開閉](references/use-cases.ja.md#可動モブ)を確認。 |
| Java版MOD・Forgeなど | 導入先の描画方式とアセット構成に合わせる。実機確認はプロジェクトごとに行う。 |
| 編集用モデル | Blockbenchの `.bbmodel`、PNGテクスチャ、プレビュー。[保存モデルの検査](references/finish-quality.ja.md#保存したモデルを検査する)を参照。 |
| 統合版アドオン | 指定のアドオンの仕様に合わせる。ゲーム内表示は未検証。 |

[検証記録](docs/verification.ja.md)・[モデリング手順](SKILL.ja.md)・[造形と着用時のプリセット](docs/examples.ja.md#造形の細かさ)

## フィードバック

うまく作れなかった題材や手直しが必要だった箇所があれば、[Issueでお知らせください](https://github.com/NPJigaK/minecraft-modeling-skill/issues/new)。[改善への協力](CONTRIBUTING.ja.md)

## ライセンス

作品の公開・配布・納品時のクレジット表記と文例は、[利用条件](LICENSE.ja.md)にあります。
