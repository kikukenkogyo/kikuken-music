# 菊建ミュージック

会社の曲を、だれでも携帯で聴けるページ。公開URL: https://kikukenkogyo.github.io/kikuken-music/

- 曲を足す・替える: `tools/build.py` の `SONGS` を直す → `python tools/build.py` → commit・push（反映は1〜2分）
- 曲と歌詞の元は OneDrive の `AI作業場\SNS動画`（`tools/build.py` に場所が書いてある）
- 歌詞は、かけている曲のカードの中に、歌っている所に合わせて自動で出る。秒は `tools/timing.py` が曲を聞き取って付ける（build.py から自動で動く）。新しい曲を足したら、出てきた秒の一覧を見て、ずれている行は timing.py の `FIX` に手で書く
- 画面のいちばん上で下に引っぱると更新（曲をかけている時は、曲を止めずに一覧だけ読み直す）
- 下のボタン: 左＝シャッフル（順番どおり／シャッフル）、右＝くり返し（くり返さない→全曲→1曲）。選んだ設定はその携帯に残る
- アイコンを作り直す: `python tools/make_icon.py`
- URLを知っていれば誰でも見られる。社内の数字・人の名前・未発表にしたい物は載せない
