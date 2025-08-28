# Jigsaw Generator for Blender

![アドオンで生成したジグソーパズルの画像](hero_image.png)

Blenderでジグソーパズルのピースを生成するためのアドオンです。GUIパネルからパラメータを調整し、リアルタイムで形状を確認しながら作成できます。

## 使い方

1.  3Dビューポートで `N` キーを押してサイドバーを表示します。
2.  `Jigsaw` という名前のタブが追加されているので、それをクリックします。
3.  表示されたパネルで、好みのパラメータに設定します。
4.  `Auto Update` が有効の場合、パラメータを変更するとプレビューが更新されます。無効の場合は `Generate` ボタンを押すと生成されます。

![アドオンのUIパネルのスクリーンショット](ui_panel.png)

---

## インストール方法

1.  このリポジトリの [**Releasesページ**](https://github.com/kame404/JigsawGenerator-for-Blender/releases/) から、最新版の `JigsawGenerator.zip` をダウンロードします。
2.  Blenderを開き、`編集` > `プリファレンス` > `アドオン` > `インストール...` からダウンロードしたzipファイルを選択します。
3.  インストールされた「JigsawGenerator」にチェックを入れて有効化します。

---

## 主な設定項目

### General Settings (一般設定)
*   **Collection Name:** 生成されたジグソーパズルのピースが格納されるコレクションの名前です。
*   **Width / Height:** パズル全体の幅と高さを指定します。
*   **Pieces (X) / (Y):** 横方向（X）と縦方向（Y）のピース数を指定します。

### Shape (形状の設定)
*   **Seed:** ピースの形状を決める乱数のシード値です。値を変えるとタブの形状がランダムに変化します。
*   **Tab Size:** ピースの凸部分（タブ）の大きさをパーセンテージで指定します。
*   **Jitter:** 形状の「揺らぎ」の度合いです。値を大きくすると、よりいびつで有機的な形状になります。

### Quality & Style (品質とスタイル)
*   **Corner Radius:** パズル外周の角の丸みを指定します。
*   **Resolution:** 曲線の滑らかさです。値を大きくすると、より高品質になりますが、頂点数が増加します。
*   **Gap:** 生成される各ピース間の隙間を指定します。

---

## クレジット

このアドオンの根幹となるジグソーパズル生成アルゴリズムは、 **Draradech** 氏によって開発されたものをベースにしています。

*   **GitHub Repository:** [Draradech/jigsaw](https://github.com/Draradech/jigsaw)
*   **Live Demo:** [Jigsaw puzzle generator](https://draradech.github.io/jigsaw/index.html)

Draradech氏は、このアルゴリズムをパブリックドメイン（CC0）として公開しています。氏の寛大な貢献に深く感謝します。

## ライセンス


このアドオンのソースコードは [MITライセンス](LICENSE) とします。
