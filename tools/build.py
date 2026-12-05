# 曲と歌詞を、公開用のフォルダにまとめる: python tools/build.py
# 曲を足す・替える時は SONGS を直して、もう一度動かし、commit・push する（反映は1〜2分）
import json, os, re, shutil, subprocess
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SNS = os.path.expanduser('~/OneDrive/Desktop/AI作業場/SNS動画')
A = SNS + '/第7弾_召喚（まだ実装されていません）/音楽（AI）/'
B = SNS + '/温存の曲（これから使う）/曲B_ゆったり・女性ラップ＋男の歌のサビ＋跳ねるラップ（81秒）_20261129/'
C = SNS + '/温存の曲（これから使う）/曲C_疾走メロコア・女性の歌（64秒）_20261203/'
D = SNS + '/第9弾の曲（ピアノとラップ）_20261205/試し19（ピアノのリフを録音のリズムに）/'      # 2026-12-05 第9弾（絵本「壊されるビル」）の曲。曲名は仮
# 曲名は 2026-12-03 に決定: a＝曲A（第7弾の曲）／b＝曲B／c＝曲C
# (ファイル名, 曲の名前, 説明, 元の曲, 歌詞, 色)
SONGS = [('a', 'The Work Is Real', '仕事はガチ', A + '曲A_第7弾の曲（イントロなし・止まった後から・70秒）.mp3', A + '歌詞（日本語訳つき）.txt', '#7b4dff'),
         ('b', 'Just as Planned', '計画どおり', B + '曲B_完成（止まる所2か所・81秒）.mp3', B + '歌詞（日本語訳つき）.txt', '#00a6a6'),
         ('c', 'Break It with Style', 'かっこよく壊そう', C + '曲C_完成（64秒）.mp3', C + '歌詞（日本語訳つき）.txt', '#ec2674'),
         ('d', 'I Give It Back to You', 'この青空を、きみに返すよ', D + '第9弾の曲_試し19（ピアノのリフを録音のリズムに）.mp3', D + '歌詞（日本語訳つき）.txt', '#3a8fd6')]


def lyrics(p):
    out, en = [], None
    for l in open(p, encoding='utf-8-sig').read().splitlines():
        l = re.sub(r'^\s*[\d.]+秒　', '', l).strip(' 　')
        if l.startswith('――'):
            break
        if l.startswith('【'):
            t = re.sub(r'^【[\d.〜]+秒　', '【', l) if not re.match(r'^【[\d.〜秒]+】', l) else re.sub(r'^【[^】]*】', '', l)
            out.append({'h': re.sub(r'[（(].*$', '', t.strip('【】')).split('】')[0].strip('　 '), 'l': []})
            en = None
        elif l and re.match(r"^[\x20-\x7e’…]+$", l.replace('／', ' ').replace('（2回）', '')):
            en = l.replace('（2回）', ' (x2)').replace('／', '/')
            if '/' in en:                                     # 前に出た言葉のくり返し
                out[-1]['l'].append([en, '重機はピンク、仕事はガチ ／ 計画どおり、計画どおり']); en = None
        elif l and en:
            out[-1]['l'].append([en, l]); en = None
    return [s for s in out if s['l']]


def main():
    js = []
    for k, n, d, mp3, ly, col in SONGS:
        dst = f'{HERE}/songs/{k}.mp3'
        # 音は元のまま。題名と絵だけ付ける（携帯のロック画面などに出る）
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', mp3, '-i', HERE + '/icon-512.png', '-map', '0:a', '-map', '1:v', '-c', 'copy', '-id3v2_version', '3', '-map_metadata', '-1',
                        '-metadata', f'title={n} {d}', '-metadata', 'artist=株式会社菊建興業', '-metadata', 'album=菊建ミュージック', '-disposition:v', 'attached_pic', dst], check=True)
        sec = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', dst], capture_output=True, text=True).stdout)
        js.append({'id': k, 'name': n, 'desc': d, 'sec': round(sec), 'color': col, 'size': os.path.getsize(dst), 'lyrics': lyrics(ly)})
        print(n, round(sec, 1), '秒', [(s['h'], len(s['l'])) for s in js[-1]['lyrics']])
    open(HERE + '/songs.json', 'w', encoding='utf-8').write(json.dumps(js, ensure_ascii=False, indent=1))
    # 歌詞の各行に「歌い始めの秒」を付ける（ページが、歌っている所に合わせて歌詞を出すのに使う）。新しい曲は聞き取りに数分かかる
    subprocess.run(['python', HERE + '/tools/timing.py'], check=True)


main()
