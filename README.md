# script

o1xhack 自用的 Surge 分流规则和信息面板模块。AI、流媒体、游戏按服务拆开，每周跟进上游更新。

Telegram 频道：https://t.me/o1xinsight

## 分流规则

地址前缀：`https://raw.githubusercontent.com/o1xhack/script/master/rule/`

在 Surge 的 `[Rule]` 里用 `RULE-SET,<地址>,<策略组>` 引用。Surge 从上往下匹配，命中第一条就停，所以这些清单要放在国内、国外大类规则**之前**。

| 文件 | 内容 | 来源 |
|---|---|---|
| `chatgpt.list` | ChatGPT / OpenAI，含语音服务器 IP | MetaCubeX `openai` + `custom/chatgpt.list` |
| `claude.list` | Claude / Anthropic | MetaCubeX `anthropic` + `custom/claude.list` |
| `gemini.list` | Gemini、AI Studio、NotebookLM 等 Google AI | MetaCubeX `google-gemini` + `custom/gemini.list` |
| `copilot.list` | GitHub Copilot、Microsoft Copilot | MetaCubeX `github-copilot` + `custom/copilot.list` |
| `ai-deps.list` | AI 共用的人机验证、付款、客服 | `custom/ai-deps.list` |
| `youtube.list` | YouTube | MetaCubeX `youtube` |
| `netflix.list` | Netflix | MetaCubeX `netflix` |
| `streaming.list` | Disney+、HBO、Prime Video、Hulu、Spotify、Twitch、TikTok、DAZN | MetaCubeX 对应清单 |
| `streaming-hktw.list` | 巴哈姆特、哔哩哔哩国际版 | MetaCubeX `bahamut`、`biliintl` |
| `games.list` | Steam、Epic、PlayStation、Nintendo、Xbox、Blizzard、EA、Ubisoft、Riot | MetaCubeX 对应清单 |
| `china-video.list` | 人在海外看国内视频：爱奇艺、腾讯视频、腾讯体育、优酷、芒果 TV、央视、咪咕视频 | MetaCubeX `iqiyi`、`youku`、`hunantv`、`cctv` + `custom/china-video.list` |
| `cn-banks.list` | 人在海外用国内银行 App 和网银：各大行、股份行、民营银行、银联 | MetaCubeX `category-bank-cn`、`boc`、`icbc`、`ccb`、`cmb`、`citic` + `custom/cn-banks.list` |
| `cn-music.list` | 人在海外听国内音乐：QQ 音乐、全民K歌、酷狗、酷我（腾讯音乐）、喜马拉雅、懒人听书、网易云音乐。网易云只含 `music.163.com`、`music.126.net`，163 邮箱、有道不在内 | MetaCubeX `tencent-tme` + `custom/cn-music.list` |
| `bytedance-download.list` | 人在美国从国区 App Store 下载、更新字节系 App（抖音、豆包、汽水音乐、番茄小说、剪映、飞书等）：App Store 商店请求、苹果推送、`configuration.apple.com`、定位服务。**建议只在下载时打开**，用法见下方 | 手写，2026-12-20 实测排查 |
| `PersonalRule.list` | 个人常用境外站点（coinbase、trakt 等） | 手写 |
| `PersonalUS.list` | 只认美国 IP 的银行、券商（含 moomoo）、运营商、公用事业 | 手写 |
| `PersonalDirect.list` | 必须直连的设备（eufy 摄像头等） | 手写 |

MetaCubeX 的数据来自社区维护的 [v2fly/domain-list-community](https://github.com/v2fly/domain-list-community)。生成时去掉中国区域名（MetaCubeX 的 `@cn` 清单和 `.cn` 域名），让它们交给国内规则直连。

国内、Apple、微软、Telegram、国外大类和中国 IP 不在这里，推荐直接引用 [Sukka](https://ruleset.skk.moe) 的规则。

### 配置示例

```ini
[Rule]
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/PersonalDirect.list,DIRECT
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/PersonalUS.list,美国服务
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/PersonalRule.list,Proxy
RULE-SET,https://ruleset.skk.moe/List/non_ip/apple_intelligence.conf,Apple AI
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/chatgpt.list,ChatGPT,no-resolve
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/claude.list,Claude,no-resolve
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/gemini.list,Gemini,no-resolve
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/copilot.list,Copilot,no-resolve
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/ai-deps.list,AI 其他,no-resolve
RULE-SET,https://ruleset.skk.moe/List/non_ip/ai.conf,AI 其他
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/youtube.list,YouTube,no-resolve
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/netflix.list,Netflix,no-resolve
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/streaming-hktw.list,港台流媒体,no-resolve
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/streaming.list,流媒体,no-resolve
DOMAIN-SET,https://ruleset.skk.moe/List/domainset/game-download.conf,DIRECT
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/games.list,游戏平台,no-resolve
RULE-SET,https://ruleset.skk.moe/List/non_ip/apple_services.conf,DIRECT
RULE-SET,https://ruleset.skk.moe/List/non_ip/domestic.conf,DIRECT
RULE-SET,https://ruleset.skk.moe/List/non_ip/global.conf,Proxy
RULE-SET,https://ruleset.skk.moe/List/ip/china_ip.conf,DIRECT
FINAL,Proxy,dns-failed
```

人在海外时，只让国内视频、银行、音乐走回国节点，其余直连（不浪费回国流量）：

```ini
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/china-video.list,视频
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/cn-banks.list,银行
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/cn-music.list,音乐
FINAL,DIRECT
```

### 在美国下载字节系 App

人在美国时，从国区 App Store 下载或更新字节系 App 会提示「App 不可用」：苹果在点下载那一刻按 IP 拦美国用户，跟用哪个区的账号无关。逐条排查的结果是，App Store 商店请求、苹果推送、`configuration.apple.com`、定位服务（`ls.apple.com`）必须同时走非美国 IP，少一样都不行。

**建议只在下载时打开。** 推送是所有 App 通知共用的长连接，一直走代理的话通知要绕路，节点一断就收不到通知；定位一直走代理，Apple 智能、地图可能会把你当成在中国。所以单独建一个默认 DIRECT 的策略组：

```ini
[Proxy Group]
字节下载 = select, DIRECT, 回国

[Rule]
DOMAIN,iosapps.itunes.apple.com,DIRECT
RULE-SET,https://raw.githubusercontent.com/o1xhack/script/master/rule/bytedance-download.list,字节下载
```

要下载时把「字节下载」切到回国节点，再到 App Store 点下载；下完切回 DIRECT。安装包（`iosapps.itunes.apple.com`）不用走代理，第一条规则让它直连，省流量。

## 信息面板模块

在 Surge 的「模块 → 安装新模块」里粘贴地址即可。脚本来自持续维护的 [Rabbit-Spec/Surge](https://github.com/Rabbit-Spec/Surge) 和 [HotKids/Rules](https://github.com/HotKids/Rules)。

| 模块 | 作用 | 地址 |
|---|---|---|
| 网络信息 | 当前网络、本地 IP、节点 IP | `https://raw.githubusercontent.com/o1xhack/script/master/Module/panel-network.sgmodule` |
| 节点 IP | 当前节点的出口 IP 和地区 | `https://raw.githubusercontent.com/o1xhack/script/master/Module/panel-ipcheck.sgmodule` |
| 清除 DNS 缓存 | 点一下清除 Surge 的 DNS 缓存 | `https://raw.githubusercontent.com/o1xhack/script/master/Module/panel-flushdns.sgmodule` |
| 流媒体与 AI 解锁检测 | Netflix、Disney+、HBO Max、YouTube Premium、Spotify、TikTok、ChatGPT、Claude、Gemini、Meta AI、Reddit | `https://raw.githubusercontent.com/o1xhack/script/master/Module/panel-stream-check.sgmodule` |

### 去广告模块

| 模块 | 作用 | 地址 |
|---|---|---|
| 腾讯体育去广告 | 开屏、信息流、会员推广、金币、浮窗和视频贴片广告。改自 [Hey-sayiwanna/TencentSports-Surge](https://github.com/Hey-sayiwanna/TencentSports-Surge)，脚本固定在审过的版本，上游更新要手动改提交号。需要开启 MitM 并信任证书 | `https://raw.githubusercontent.com/o1xhack/script/master/Module/tencent-sports-adblock.sgmodule` |

## 维护

- 生成的清单（`chatgpt.list` 到 `games.list`，以及 `china-video.list`、`cn-banks.list`、`cn-music.list`）不要手改，下次生成会被覆盖。要补域名就改 `custom/` 里对应的文件，再运行 `python3 scripts/build.py`，把 `custom/` 和 `rule/` 一起提交。
- `Personal*.list` 和 `bytedance-download.list` 是手写的，直接改。
- 每周一 GitHub Actions 自动运行 `scripts/build.py`，上游有变化就开一个「上游规则更新」PR，列出新增和删除的条目，看过再合并。也可以在 Actions 页面手动运行。
- `upstream/sukka/` 是 Sukka AI 清单的快照，只用来在 PR 里提醒它新增了什么，Surge 不读它。

## 许可

GPL-3.0，与 MetaCubeX/meta-rules-dat 一致。不得用于违法用途，使用者自行承担责任。

鸣谢：MetaCubeX、v2fly、Sukka、Rabbit-Spec、深巷有喵，以及早年的 lhie1、neoFelhz、NobyDa、Hackl0us、chavyleung 等。
