#!/usr/bin/env python3
"""生成 rule/*.list：MetaCubeX geosite（Clash 格式）转 Surge 格式，合并 custom/ 自写补充。

同时把 Sukka 的 AI 清单存一份到 upstream/sukka/，只用来在 PR 里看它新增了什么，Surge 不读这份。
任何上游下载失败或内容异常都直接退出，不会写出残缺的规则。
"""
import re
import urllib.error
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
METACUBEX = "https://raw.githubusercontent.com/MetaCubeX/meta-rules-dat/meta/geo/geosite/{}.list"
SUKKA = "https://ruleset.skk.moe/List/non_ip/{}.conf"

# 输出文件 -> (说明, MetaCubeX 清单, custom 文件)
OUTPUTS = {
    "chatgpt": ("ChatGPT / OpenAI", ["openai"], "chatgpt"),
    "claude": ("Claude / Anthropic", ["anthropic"], "claude"),
    "gemini": ("Gemini / Google AI", ["google-gemini"], "gemini"),
    "copilot": ("GitHub Copilot / Microsoft Copilot", ["github-copilot"], "copilot"),
    "ai-deps": ("AI 共用依赖：人机验证、付款、客服", [], "ai-deps"),
    "youtube": ("YouTube", ["youtube"], None),
    "netflix": ("Netflix", ["netflix"], None),
    "streaming": ("其他流媒体：Disney+、HBO、Prime Video、Hulu、Spotify、Twitch、TikTok、DAZN",
                  ["disney", "hbo", "primevideo", "hulu", "spotify", "twitch", "tiktok", "dazn"], None),
    "streaming-hktw": ("港台流媒体：巴哈姆特、哔哩哔哩国际版", ["bahamut", "biliintl"], None),
    "games": ("游戏平台：Steam、Epic、PlayStation、Nintendo、Xbox、Blizzard、EA、Ubisoft、Riot",
              ["steam", "epicgames", "playstation", "nintendo", "xbox", "blizzard", "ea", "ubisoft", "riot"], None),
    "china-video": ("国内视频（人在海外走回国节点）：爱奇艺、腾讯视频、腾讯体育、优酷、芒果 TV、央视、咪咕视频",
                    ["iqiyi", "youku", "hunantv", "cctv"], "china-video"),
    # category-bank-cn 用 include 引用的中行、工行、建行、招行、中信在 MetaCubeX 转换后丢了，单独补上。
    # MetaCubeX 的 abc 是美国 ABC 电视台，不是农行；农行 abchina.com 已在 category-bank-cn 里。
    "cn-banks": ("国内银行（人在海外走回国节点）：各大行、股份行、民营银行、银联",
                 ["category-bank-cn", "boc", "icbc", "ccb", "cmb", "citic"], "cn-banks"),
    # tencent-tme 是腾讯音乐娱乐集团整份：QQ 音乐、全民K歌、酷狗、酷我、喜马拉雅、懒人听书。
    # 网易云音乐不用 MetaCubeX netease（含 163 邮箱、有道），只写 custom 里的音乐域名。
    "cn-music": ("国内音乐（人在海外走回国节点）：QQ 音乐、全民K歌、酷狗、酷我、喜马拉雅、懒人听书、网易云音乐",
                 ["tencent-tme"], "cn-music"),
}
# 这些清单本身就是给国内服务用的，保留 .cn 和 @cn 域名。
KEEP_CN = {"china-video", "cn-banks", "cn-music"}
SUKKA_WATCH = ["ai", "apple_intelligence"]

DOMAIN_RE = re.compile(r"^[a-z0-9_]([a-z0-9_-]*[a-z0-9_])?(\.[a-z0-9_]([a-z0-9_-]*[a-z0-9_])?)*$")
IP_RE = re.compile(r"^IP-CIDR6?,[0-9a-fA-F:.]+/\d+(,no-resolve)?$")


# 中国区域名留给后面的国内规则直连，不进这里的代理清单。
CN_EXTRA = {"steamchina.com"}


def fetch(url, missing_ok=False):
    req = urllib.request.Request(url, headers={"User-Agent": "surge-rules-build"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.read().decode()
    except urllib.error.HTTPError as e:
        if missing_ok and e.code == 404:
            return ""
        sys.exit(f"下载失败 {e.code}: {url}")


def parse_metacubex(name, keep_cn=False):
    cn = set() if keep_cn else set(fetch(METACUBEX.format(f"{name}@cn"), missing_ok=True).split())
    rules = []
    for line in fetch(METACUBEX.format(name)).splitlines():
        line = line.strip()
        if not line or line.startswith("#") or line in cn:
            continue
        kind, domain = ("DOMAIN-SUFFIX", line[2:]) if line.startswith("+.") else ("DOMAIN", line)
        if not keep_cn and (domain.endswith(".cn") or domain in CN_EXTRA):
            continue
        if not DOMAIN_RE.match(domain):
            sys.exit(f"MetaCubeX {name} 出现无法识别的行：{line!r}")
        rules.append((kind, domain))
    if not rules:
        sys.exit(f"MetaCubeX {name} 是空的，停止生成")
    return rules


def parse_custom(name):
    rules = []
    for line in (ROOT / "custom" / f"{name}.list").read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if IP_RE.match(line):
            rules.append(("IP", line))
            continue
        kind, _, domain = line.partition(",")
        if kind not in ("DOMAIN", "DOMAIN-SUFFIX") or not DOMAIN_RE.match(domain):
            sys.exit(f"custom/{name}.list 有无法识别的行：{line!r}")
        rules.append((kind, domain))
    return rules


def dedupe(rules):
    """去掉重复项，以及已被某条 DOMAIN-SUFFIX 覆盖的域名。"""
    suffixes = {d for k, d in rules if k == "DOMAIN-SUFFIX"}

    def under_suffix(domain, self_suffix):
        parts = domain.split(".")
        start = 1 if self_suffix else 0
        return any(".".join(parts[i:]) in suffixes for i in range(start, len(parts)))

    seen, out = set(), []
    for k, d in rules:
        if (k, d) in seen:
            continue
        seen.add((k, d))
        if k == "IP":
            out.append((k, d))
        elif k == "DOMAIN" and (d in suffixes or under_suffix(d, False)):
            continue
        elif k == "DOMAIN-SUFFIX" and under_suffix(d, True):
            continue
        else:
            out.append((k, d))
    order = {"DOMAIN-SUFFIX": 0, "DOMAIN": 1, "IP": 2}
    return sorted(out, key=lambda r: (order[r[0]], r[1]))


def render(title, sources, rules):
    head = [f"# {title}", f"# 来源：{', '.join(sources)}", f"# 共 {len(rules)} 条。由 scripts/build.py 生成，不要手改；补充请写进 custom/。"]
    body = [d if k == "IP" else f"{k},{d}" for k, d in rules]
    return "\n".join(head + body) + "\n"


def main():
    (ROOT / "rule").mkdir(exist_ok=True)
    for out, (title, mc_names, custom) in OUTPUTS.items():
        rules, sources = [], []
        for n in mc_names:
            rules += parse_metacubex(n, keep_cn=out in KEEP_CN)
            sources.append(f"MetaCubeX {n}")
        if custom:
            rules += parse_custom(custom)
            sources.append(f"custom/{custom}.list")
        (ROOT / "rule" / f"{out}.list").write_text(render(title, sources, dedupe(rules)))

    watch = ROOT / "upstream" / "sukka"
    watch.mkdir(parents=True, exist_ok=True)
    for n in SUKKA_WATCH:
        lines = [l for l in fetch(SUKKA.format(n)).splitlines() if l and not l.startswith("#")]
        if not lines:
            sys.exit(f"Sukka {n} 是空的，停止生成")
        (watch / f"{n}.conf").write_text("\n".join(sorted(lines)) + "\n")


if __name__ == "__main__":
    main()
