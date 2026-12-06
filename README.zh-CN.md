# dsh-bilingual-subtitles

DeepSeek Harness 插件：给演唱会、舞台实况和科普、访谈视频做双语精翻 ASS 字幕（简体中文在上，原文在下），并投稿到 B 站：上传原视频，挂中文和原文两条 CC 字幕，再用弹幕补充说明。

[English](README.md)

## 用法

```text
/sub-setup                                   # 检查环境，缺什么给出安装命令；B 站扫码登录
/sub https://www.youtube.com/watch?v=xxxx    # 下载、转写（需要时）、精翻、审校、质检、软字幕 MKV，你确认后投稿
/sub BV1xxxxxxxxx                            # B 站视频同样可以作为片源
/sub-upload <成品.ass> --bvid BV1xxxxxxxxx    # 稿件过审后挂中/原文 CC 字幕，可选发补充弹幕
```

另有 `/sub-check <ass> [concert|sci]` 做机械检查和翻译腔检查，`/sub-rework <ass>` 返工已有的双语字幕。

`/sub` 接受 YouTube、B 站链接、BV 号或本地视频。题材 `concert`/`sci` 可以不写，会自动判断。加 `--no-upload` 只在本地交付。投稿是公开操作，上传前会先把标题、分区、标签、简介和弹幕列表给你确认。

## 流程

1. **取源**：`fetch_media.py` 下载最高画质 MKV、封面、章节和原文字幕。
   - B 站：登录后拿到账号能看的最高画质（大会员可到 4K）和 UP 主上传的 CC 字幕；未登录也能下，但画质低、没有字幕。多 P 视频每 P 一个文件。`bili.py probe` 可以先看分 P、可用画质和字幕轨。
   - YouTube 等：通过 yt-dlp 下载，优先人工字幕，其次 YouTube 原语种自动字幕。遇到「确认不是机器人」时加 `--cookies-from-browser firefox` 重试。
2. **转写**（没有可用原文字幕时）：`transcribe.py`。有 NVIDIA 显卡走 CUDA，没有就用 CPU，速度约等于视频时长。
3. **锁定术语和歌名，分块并行翻译，独立审校**：由插件自带的三个代理角色完成（资料核对、翻译、审校）。
4. **质检**：`check_ass.py` 检查时间轴、副歌一致性和翻译腔，错误和黑名单命中都为 0 才交付。
5. **本地交付**：不重新编码，直接把字幕封装进 MKV 并校验，同时导出中文和原文 SRT。
6. **投稿**：`bili.py` 上传未改动的原视频（多个文件即多 P），等审核通过后上传两条 CC 字幕，再发弹幕。不需要任何 MCP 服务。

## 依赖

| 组件 | 用途 |
| --- | --- |
| Python 3.10+、ffmpeg、ffprobe | 必需 |
| yt-dlp，以及 deno 或 node | 下载 B 站以外的网站；YouTube 需要 JS 运行时 |
| faster-whisper（有 N 卡时会用 CUDA） | 没有字幕时转写 |
| bilibili-api-python、aiohttp | B 站扫码登录和上传视频（B 站下载、CC、弹幕只用 Python 标准库） |
| mkvmerge（可选） | ffmpeg 封装出的字幕包位置不对时重新封装 |

`/sub-setup` 会逐项检查，并给出当前系统的安装命令。

## B 站登录

`bili.py login` 扫码后，凭据保存在 `~/.config/dsh-bilingual-subtitles/bili_credential.json`。也可以用 `--cred <文件>` 指定（bilibili-mcp 的 `bili_credential.json` 可以直接用），或设置环境变量 `BILI_SESSDATA`、`BILI_JCT`、`BILI_DEDEUSERID`。

## 目录

```text
plugin.json
com.deepseek.harness/commands/   sub, sub-upload, sub-setup, sub-check, sub-rework
com.deepseek.harness/agents/     subtitle-researcher, subtitle-translator, subtitle-reviewer
skills/bilingual-subtitles/      SKILL.md, style guides, templates, examples
scripts/                         fetch_media, bili, transcribe, make_skeleton, ytclean, xlate_chunks,
                                 review_fixes, concert_dress, check_ass, verify_mkv_ass, export_cc,
                                 backfill_orig, check_env, tests/
```

测试：在插件目录运行 `python scripts/tests/test_check_ass.py`、`python scripts/tests/test_tools.py`、`python scripts/tests/test_publish.py`。

## 许可

MIT
