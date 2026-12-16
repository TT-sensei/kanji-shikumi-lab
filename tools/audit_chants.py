# 唱え歌と分解データの照合スクリプト（誤検出を減らした診断版）
# 部品名が唱え方に明示されているかを調べる補助ツール。
# 位置・形・意味による説明は機械判定できないため、「不一致＝誤り」と断定しない。
# 使い方: python3 tools/audit_chants.py
import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parent.parent

NAME_MAP = {
 "口":["くち"], "一":["いち"], "木":["き"], "日":["ひ"], "人":["ひと"], "イ":["ひと","にんべん"],
 "ノ":["の","ノ"], "土":["つち"], "氵":["さんずい"], "糸":["いと"], "言":["こと","げん","ごん","ごんべん"],
 "宀":["うかんむり"], "艹":["くさ","くさかんむり"], "十":["じゅう"], "ハ":["ハ","は","はち"],
 "ム":["む","ム"], "二":["に"], "貝":["かい"], "心":["こころ","したごころ"], "丨":["ぼう","たてぼう","たて"],
 "丶":["てん"], "冖":["わかんむり"], "辶":["しんにょう"], "ソ":["ソ","そ","ちょんちょん"], "力":["ちから"],
 "冂":["どうがまえ","まわり","まきがまえ"], "田":["た","たんぼ"], "リ":["リ","り","りっとう"], "扌":["て","てへん"], "亠":["なべぶた"],
 "夂":["ふゆがしら"], "月":["つき"], "にくづき":["にくづき"], "ル":["ル","る","あし"],
 "又":["また"], "大":["だい","おお"], "ク":["ク","く"], "攵":["ぼくにょう","のぶん"],
 "女":["おんな"], "寸":["すん"], "禾":["のぎ","のぎへん"], "ヒ":["さじ","ヒ","ひ"],
 "立":["たつ"], "厂":["がんだれ"], "巾":["はば"], "彳":["ぎょうにんべん"], "目":["め"],
 "ツ":["ツ","つ"], "囗":["くにがまえ","かこみ","しかく"], "小":["ちいさい","しょう"], "白":["しろ"],
 "广":["まだれ"], "竹":["たけ"], "刀":["かたな","りっとう"], "メ":["ばつ","メ","め"],
 "王":["おう"], "丁":["ちょう"], "夕":["ゆう","ゆ"], "灬":["れっか","よつてん"], "ヨ":["ヨ","よ"],
 "隹":["ふるとり"], "戈":["ほこ"], "子":["こ"], "山":["やま"], "幺":["いとがしら","いと","よう"],
 "頁":["おおがい"], "羊":["ひつじ"], "止":["とめる","とまる","し"], "火":["ひ"], "米":["こめ"],
 "士":["さむらい","し"], "車":["くるま"], "夫":["おっと"], "工":["こう"], "弓":["ゆみ"],
 "門":["もん"], "己":["おのれ"], "廿":["にじゅう"], "冫":["にすい"], "乚":["おつ","おと"],
 "マ":["マ","ま"], "尸":["しかばね","やね"], "金":["かね","きん"], "亅":["はねぼう","かぎ"],
 "卩":["ふしづえ","ふしづ","わりふ"], "衣":["ころも"], "牛":["うし"], "斤":["おの"], "示":["しめす"],
 "爫":["つめ","つめかんむり"], "方":["ほう"], "耳":["みみ"], "水":["みず"], "虫":["むし"],
 "自":["みずから","じ"], "欠":["あくび"], "耂":["おいかんむり","ろう"], "由":["ゆう","よし","ゆ"],
 "里":["さと"], "矢":["や"], "ネ":["ネ","ね","しめす","しめすへん"], "見":["みる"], "皿":["さら"],
 "艮":["こん","うしとら"], "反":["たん","そる"], "ナ":["ナ","な"], "三":["さん"],
 "九":["きゅう"], "石":["いし"], "才":["さい"], "寺":["てら"], "罒":["あみめ","め","あみがしら"],
 "音":["おと"], "古":["ふるい"], "殳":["るまた","ほこづくり"], "勿":["なかれ"], "聿":["ふで"],
 "西":["にし"], "青":["あお"], "食":["しょく"], "干":["かん","ほす"], "共":["きょう","とも"],
 "弋":["しきがまえ","よく"], "廴":["えんにょう"], "中":["なか"], "雨":["あめ"], "ト":["ト","と","ぼく"],
 "勹":["つつみがまえ","ク","く"], "凵":["うけばこ","うつわ"], "阝":[],  # 位置で変わる（下の names_for）
}

# よく使われる部品名の読み・子ども向けの呼び方を追加。
# 未確認の字形は推測で埋めず、辞書未登録として残す。
EXTRA_NAME_MAP = {
    "化": ["ばけ"], "气": ["きがまえ", "き"], "穴": ["あな"],
    "交": ["まじわる"], "早": ["はや", "はやい"], "可": ["か"],
    "斗": ["と"], "豕": ["ぶた"], "毎": ["まい"], "舌": ["した"],
    "彦": ["ひこ"], "孝": ["こう"], "廾": ["ふたつのて"],
    "市": ["いち"], "氏": ["うじ"], "至": ["いたる"],
    "巴": ["ともえ"], "良": ["よい"], "用": ["よう"],
    "合": ["あう"], "豆": ["まめ"], "兄": ["あに"],
    "主": ["ぬし"], "百": ["ひゃく"], "首": ["くび"],
    "舟": ["ふね"], "井": ["いど"], "衤": ["ころもへん"],
    "忄": ["りっしんべん"], "氺": ["したみず"],
    "犭": ["けものへん"], "丬": ["しょうへん"],
    "匚": ["はこがまえ"], "癶": ["はつがしら"],
    "亍": ["ちょく"], "丷": ["ハ"], "几": ["つくえ"],
    "少": ["すこし"], "尺": ["しゃく"], "云": ["うん"],
    "元": ["もと"], "北": ["きた"], "羽": ["はね"],
    "生": ["うまれる"], "曲": ["まがる"], "正": ["ただしい"],
    "直": ["なおす"], "重": ["おもい"], "川": ["かわ"],
    "支": ["ささえる"], "成": ["なる"], "丸": ["まる"],
    "谷": ["たに"], "冊": ["さつ"], "臣": ["しん"],
    "千": ["せん"], "売": ["うる"], "楽": ["たのしい"],
    "足": ["あし"], "本": ["ほん"], "手": ["て"],
    "文": ["ぶん"], "四": ["よん"], "右": ["みぎ"],
    "左": ["ひだり"], "入": ["いる"], "魚": ["さかな", "うお"],
    "酉": ["とり"], "馬": ["うま"], "母": ["はは"],
    "巳": ["へび"], "走": ["はしる"], "及": ["およぶ"],
    "求": ["もとめる"], "与": ["あたえる"], "者": ["もの"],
    "束": ["たば"], "長": ["ながい"], "皮": ["かわ"],
    "疒": ["やまいだれ"], "央": ["なか"], "友": ["とも"],
    "臼": ["うす"], "我": ["われ"], "了": ["おわる"],
    "京": ["きょう"], "祭": ["まつり"], "広": ["ひろい"],
    "再": ["ふたたび"], "同": ["おなじ"], "司": ["つかさ"],
    "身": ["み"], "爿": ["しょうへん"], "商": ["あきなう"],
    "卯": ["う"], "品": ["しな"], "必": ["かならず"],
    "従": ["したがう"], "倉": ["くら"], "朝": ["あさ"],
    "不": ["ふ"], "表": ["おもて"], "垂": ["たれる"],
    "立": ["たちあがって"], "灬": ["ちいさい"], "日": ["おひさま"],
    "夕": ["ゆうがた"], "頁": ["ページ"], "己": ["じぶん"],
    "廾": ["ふたつの", "にじゅうあし"], "食": ["たべる", "しょくへん"],
    "良": ["よいもの"], "舟": ["ふねへん"], "乚": ["ぐいっ"],
    "罒": ["あみ"], "丬": ["ひだりむき"], "隹": ["ふるどり"],
    "求": ["もとめ"], "反": ["はん"], "少": ["すくない"],
    "楽": ["らく"], "央": ["まんなか"], "了": ["りょう"],
    "生": ["せい"], "井": ["い"], "商": ["あきない"],
    "束": ["たばねて"], "王": ["おうさま"], "工": ["こうさく"],
    "ノ": ["ひとしずく"], "者": ["もの"], "气": ["いき"],
    "力": ["ちからもち"], "亍": ["ちょくちょく"],
    "直": ["ただしい"], "一": ["よこぼう"], "土": ["つちへん"],
    "龶": ["つちの"],
    # 既存の唱え方で実際に使われている部品の呼び名を追加
    "丰": ["ほう"], "且": ["かつ"], "疋": ["ひき"], "犬": ["いぬ"],
    "ミ": ["ミ", "み"], "也": ["なり"], "比": ["ならぶ"], "其": ["その"],
    "戸": ["と"], "壬": ["にん"], "非": ["ひ"], "天": ["てん"],
    "ケ": ["ケ", "け"], "丂": ["まげて", "ひねり"], "玉": ["たま"],
    "乍": ["さ", "たちまち"], "周": ["まわる"], "易": ["えき"],
    "七": ["なな"], "占": ["うらない"], "釆": ["のごめ"], "未": ["み"],
    "鳥": ["とり"], "予": ["よ"], "亜": ["あく"], "黄": ["きいろ"],
    "冬": ["ふゆ"], "申": ["もうす"], "具": ["ぐ"], "失": ["うしなう"],
    "辰": ["たつ"], "世": ["よ"], "彔": ["ろく"], "柬": ["かん"],
    "爪": ["つめ"], "果": ["はたす"], "牙": ["きば"], "君": ["きみ"],
    "フ": ["フ", "ふ"], "皀": ["きゅう"], "甫": ["ほ"], "万": ["まん"],
    "今": ["いま"], "去": ["さる"], "両": ["りょう"], "辛": ["からい"],
    "多": ["おおい"], "韋": ["なめしがわ"], "夜": ["よる"], "角": ["つの"],
    "毋": ["つらぬく"], "屰": ["さかさ"], "午": ["うま"], "耒": ["すき"],
    "制": ["せい"], "色": ["いろ"], "龶": ["つちのかんむり"], "象": ["ぞう"],
    "凡": ["ぼん"], "道": ["みち"], "片": ["かた"], "幸": ["さいわい"],
    "矛": ["ほこ"], "虍": ["とらかんむり"], "乎": ["こ"], "岡": ["おか"],
    "亥": ["い"], "斉": ["そろう"], "丩": ["からまる"], "血": ["ち"],
    "屯": ["たむろ"], "丞": ["たすける"], "先": ["さき"], "蔵": ["くら"],
    "凶": ["きょう"], "会": ["あう"], "开": ["ひらく"], "五": ["ご"],
    "六": ["ろく"], "ラ": ["ラ", "ら"], "コ": ["コ", "こ"], "レ": ["レ", "れ"],
    "官": ["かん"], "夭": ["よう"], "尹": ["いん"], "戊": ["ぼ"],
    "亡": ["なき"], "冎": ["ほね"], "巛": ["まがりがわ"]
}
for label, aliases in EXTRA_NAME_MAP.items():
    NAME_MAP.setdefault(label, []).extend(aliases)

# 子ども向けの言い換え。元の部品名と意味・形が対応する表現だけを追加する。
NAME_MAP["一"] = list(dict.fromkeys(NAME_MAP["一"] + ["よこ"]))
NAME_MAP["冖"] = list(dict.fromkeys(NAME_MAP["冖"] + ["ぼうし"]))
NAME_MAP["大"] = list(dict.fromkeys(NAME_MAP["大"] + ["おおきな"]))

PARTICLES = ["", "に", "が", "の", "と", "で", "は", "も", "へ", "から", "や", "ので", "を", "には", "では", "て"]
EXTRA_ENDINGS = {"おお": {"きな", "きく", "きい"}, "おおきな": {""}}
REPEAT_COUNTS = {"ふたつずつ": 2, "二つずつ": 2, "2つずつ": 2, "ふたつ": 2, "二つ": 2, "2つ": 2, "みっつ": 3, "三つ": 3, "3つ": 3, "よっつ": 4, "四つ": 4, "4つ": 4}

def names_for(comp):
    label = comp.get("label", "")
    if label == "阝":
        alias = "おおざと" if comp.get("pos") == "right" else "こざと"
        return {(label, alias)}
    aliases = NAME_MAP.get(label)
    return {(label, alias) for alias in aliases} if aliases is not None else None

def token_labels(token):
    token = token.strip("、。・")
    found = set()
    for label, aliases in NAME_MAP.items():
        for alias in aliases:
            if token == alias or any(token == alias + suffix for suffix in PARTICLES):
                found.add((label, alias))
            if alias in EXTRA_ENDINGS:
                if any(token == alias + ending for ending in EXTRA_ENDINGS[alias]):
                    found.add((label, alias))
    for alias in ("おおざと", "こざと"):
        if token == alias or any(token == alias + suffix for suffix in PARTICLES):
            found.add(("阝", alias))
    return found

def ordered_match(expected, hits):
    # hits は (token_index, token_text, labels) の配列。
    # 余分な説明語（「なかに」「したに」など）は無視し、部品の順序だけを照合する。
    from functools import lru_cache
    @lru_cache(None)
    def solve(ci, hi):
        if ci >= len(expected):
            return ()
        best = solve(ci + 1, hi)  # この部品は歌で明示されていない
        for j in range(hi, len(hits)):
            if expected[ci] and expected[ci].intersection(hits[j][2]):
                candidate = (j,) + solve(ci + 1, j + 1)
                if len(candidate) > len(best):
                    best = candidate
        return best
    matched = solve(0, 0)
    return len(matched), matched

def expected_names(comps):
    return [names_for(c) for c in comps]

def compress_repeated_components(comps, expected, chant):
    # 「ふたつ」「みっつ」などの数が明示され、同じ部品の個数と合う場合だけ、
    # 反復を一度の言及にまとめた歌も照合対象にする。
    count = next((n for marker, n in REPEAT_COUNTS.items() if marker in chant), None)
    if count is None:
        return expected
    labels = [c.get("label", "") for c in comps]
    counts = Counter(labels)
    if not any(v == count for v in counts.values() if v > 1):
        return expected
    seen, reduced = set(), []
    for label, names in zip(labels, expected):
        if counts[label] == count and label in seen:
            continue
        reduced.append(names)
        seen.add(label)
    return reduced

def main():
    total = 0
    single = 0
    multi = 0
    complete = []
    partial = []
    no_hits = []
    unmapped_kanji = set()
    unmapped_labels = Counter()
    order_candidates = []

    for grade in range(1, 7):
        data_path = ROOT / f"data/kanji{grade}.json"
        text_path = ROOT / f"original/text{grade}.json"
        data = json.loads(data_path.read_text(encoding="utf-8"))
        texts = json.loads(text_path.read_text(encoding="utf-8"))

        for row in data:
            total += 1
            kanji = row["kanji"]
            comps = row.get("components", [])
            if len(comps) < 2:
                single += 1
                continue
            multi += 1
            expected = expected_names(comps)
            missing = [c.get("label", "") for c, names in zip(comps, expected) if names is None]
            if missing:
                unmapped_kanji.add((grade, kanji))
                unmapped_labels.update(missing)

            chant = texts.get(kanji, {}).get("chant", "")
            tokens = chant.split()
            hits = [(i, token, token_labels(token)) for i, token in enumerate(tokens)]
            hits = [h for h in hits if h[2]]

            # 名前表にない部品がある字は、既知部品だけの一致で全体一致と誤認しない。
            known_expected = [names for names in expected if names is not None]
            matched, positions = ordered_match(known_expected, hits) if known_expected else (0, ())
            compact_expected = compress_repeated_components(comps, expected, chant)
            compact_match, compact_positions = ordered_match(compact_expected, hits) if compact_expected else (0, ())

            if missing:
                continue
            full = matched == len(expected)
            compact_full = compact_match == len(compact_expected)
            if full or compact_full:
                complete.append((grade, kanji))
            elif matched or compact_match:
                partial.append((grade, kanji, max(matched, compact_match), len(expected), [], chant))
                if len(hits) >= len(expected):
                    order_candidates.append((grade, kanji, chant))
            else:
                no_hits.append((grade, kanji, [], chant))

    print(f"対象漢字: {total}字")
    print(f"分解データが1部品の漢字: {single}字")
    print(f"複数部品に分解された漢字: {multi}字")
    print(f"部品名を順番に確認できた: {len(complete)}字")
    print(f"一部の部品名だけ確認できた: {len(partial)}字")
    print(f"部品名が歌に明示されていない: {len(no_hits)}字")
    print(f"部品名の辞書未登録がある漢字: {len(unmapped_kanji)}字")
    print(f"辞書未登録の部品名: {len(unmapped_labels)}種類")
    if unmapped_labels:
        print("  " + " / ".join(f"{name}({count})" for name, count in unmapped_labels.most_common()))
    print()
    print("【一部確認できた漢字：人による確認候補】")
    for grade, kanji, matched, known, missing, chant in partial:
        suffix = f" / 未登録部品={','.join(missing)}" if missing else ""
        print(f"  G{grade} {kanji}: {matched}/{known}部品を確認{suffix} / {chant}")
    print()
    print("【部品名はそろっているが順序に注意したい候補】")
    for grade, kanji, chant in order_candidates:
        print(f"  G{grade} {kanji}: {chant}")
    print()
    print("※「一部確認」「歌に明示されていない」は誤りの断定ではありません。")
    print("※位置・形・意味を説明する歌は、部品名の一致だけでは判定できません。")

if __name__ == "__main__":
    main()
