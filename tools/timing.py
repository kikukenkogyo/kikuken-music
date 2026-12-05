# 歌詞の各行に「何秒目から歌うか」を付ける: python tools/timing.py
# 公開ページの曲（songs/*.mp3）を聞き取り（faster-whisper）、songs.json の歌詞の行と言葉を照らし合わせて、
# 各行の3つ目に「歌い始めの秒の一覧」（2回歌う行は2つ）、4つ目に 1（ほかの声と重ねて歌う行）を書き込む。
# ページは、この秒を見て、今歌っている行を大きく出す。
# 曲を足したら build.py のあとにこれを動かし、出てきた秒の一覧を見て、おかしい所は FIX に書く。
# 聞き取りの結果は tools/_words_*.json に残す（gitに上げない。--again で聞き取り直す）
import json, os, re, sys
from difflib import SequenceMatcher

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
norm = lambda w: re.sub(r"[^a-z0-9]", "", w.lower())

# 聞き取りでは取れない所を手で決める。{曲: {行の番号(0から): ([秒, ...], 重ねる=1)}}
# a: 女性の歌うサビは、サビのラップと同時に歌う（第7弾_女性ラップ版の字幕の秒から、この曲の頭の位置へ 31.3秒ずらした）
# b: 48.2秒からのコーラスに重ねた跳ねるラップは聞き取れないので、元の歌詞ファイルの区切り（50.4〜68.6秒）を行の数で等分
# c: 元の歌詞ファイル（曲C の歌詞（日本語訳つき））に行ごとの秒が書いてあるので、それを使う
FIX = {
    # a: 「Scaffold」は「Skippled」と聞こえて当たらないので、聞き取りの位置を手で入れた
    'a': {8: ([33.8, 47.6], 1), 9: ([40.6, 54.4], 1), 11: ([37.8, 51.7], 0)},
    # d: 「I'm home」はほかの行の中にもあるので、ひとり立ちの所だけ。くり返しの行は、歌詞に2回書いてあるので1つずつ
    'd': {19: ([63.2], 0), 21: ([69.7], 0), 22: ([74.3], 0), 23: ([76.8], 0), 24: ([79.6], 0), 33: ([105.9], 0), 34: ([109.8], 0), 35: ([112.2], 0), 36: ([115.7], 0)},
    'b': {14: ([48.2], 1), **{15 + i: ([round(50.4 + i * 2.6, 1)], 0) for i in range(7)}, 22: ([68.6], 0)},
    'c': {i: ([t], 0) for i, t in enumerate([1.2, 3.9, 5.9, 8.7, 10.7, 13.4, 15.4, 20.7, 25.4, 30.2, 35.0, 39.6, 42.3, 44.3, 47.1, 49.1, 51.8, 53.8])},
}


def words_of(sid):
    cache = f'{HERE}/tools/_words_{sid}.json'
    if os.path.exists(cache) and '--again' not in sys.argv:
        return json.load(open(cache, encoding='utf-8'))
    from faster_whisper import WhisperModel
    global MODEL
    if 'MODEL' not in globals():
        MODEL = WhisperModel('mobiuslabsgmbh/faster-whisper-large-v3-turbo', device='cpu', compute_type='int8')   # GPU用の部品が無いPCでも動くようにCPUで
    segs, _ = MODEL.transcribe(f'{HERE}/songs/{sid}.mp3', language='en', word_timestamps=True, vad_filter=False, condition_on_previous_text=False)
    out = [[round(w.start, 2), round(w.end, 2), w.word.strip()] for s in segs for w in s.words if norm(w.word)]
    json.dump(out, open(cache, 'w', encoding='utf-8'), ensure_ascii=False)
    return out


def occ(en, words, W):
    """その行が聞き取りの中に出てくる位置を、全部拾う（よく似ている所だけ）"""
    toks = [norm(t) for t in en.replace('(x2)', '').split() if norm(t)]
    if not toks:
        return []
    want, n, hits = ''.join(toks), len(toks), []
    for i in range(len(W)):
        sc = SequenceMatcher(None, want, ''.join(W[i:i + n])).ratio()
        if sc >= 0.8 and SequenceMatcher(None, toks[0], W[i]).ratio() > 0.6:
            hits.append((i, sc))
    out = []                                  # 近い所で何度も当たったら、いちばん似ている所だけ残す
    for i, sc in hits:
        if out and i - out[-1][0] < n:
            if sc > out[-1][1]:
                out[-1] = (i, sc)
        else:
            out.append((i, sc))
    return [words[i][0] for i, _ in out]


def main():
    js = json.load(open(f'{HERE}/songs.json', encoding='utf-8'))
    for s in js:
        words = words_of(s['id']); W = [norm(w[2]) for w in words]
        flat = [l for sec in s['lyrics'] for l in sec['l']]
        fix = FIX.get(s['id'], {})
        res = []
        for i, l in enumerate(flat):
            res.append(fix[i] if i in fix else (occ(l[0], words, W), 0))
        for i, (ts, ov) in enumerate(res):          # 見つからない行は、前後の行の間に置く
            if not ts:
                a = next((res[j][0][0] for j in range(i - 1, -1, -1) if res[j][0]), 0.0)
                b = next((res[j][0][0] for j in range(i + 1, len(res)) if res[j][0]), a + 6)
                res[i] = ([round((a + b) / 2, 1)], ov)
        for l, (ts, ov) in zip(flat, res):
            l[2:] = [ts] + ([1] if ov else [])
        print('=====', s['name'], f"{s['sec']}秒")
        for i, (l, (ts, ov)) in enumerate(zip(flat, res)):
            print(f"  {i:2d} {'重' if ov else '  '} {','.join(f'{t:.1f}' for t in ts):>14}  {l[0]}")
    open(f'{HERE}/songs.json', 'w', encoding='utf-8').write(json.dumps(js, ensure_ascii=False, indent=1))


main()
