# Platform Mapping Reference

## Supported Platforms

| Platform | Domains | Primary Strategy | Fallback |
|----------|---------|------------------|----------|
| X/Twitter | `x.com`, `twitter.com`, `mobile.twitter.com` | X syndication API | Generic HTML |
| WeChat | `mp.weixin.qq.com` | Direct article HTML | Generic HTML |
| Jike | `okjike.com`, `jike.cn` | HTML metadata + visible text | Generic HTML |
| Reddit | `reddit.com`, `old.reddit.com` | `.json` listing API | Generic HTML |
| Hacker News | `news.ycombinator.com` | Firebase item API | Generic HTML |
| Zhihu | `zhihu.com`, `zhuanlan.zhihu.com` | HTML metadata + visible text | Generic HTML |
| Bilibili | `bilibili.com`, `b23.tv` | HTML metadata + visible text | Generic HTML |
| Generic | any other domain | HTML metadata + visible text | Page title only |

## Notes

- X uses the public syndication endpoint so the collector can stay self-contained.
- Reddit and Hacker News use structured APIs first because they are more stable than raw HTML parsing.
- WeChat keeps a platform-specific content hint for `js_content` and `rich_media_content`.
- Generic fallback strips scripts and styles, then converts the visible page text into Markdown.

## Domain Normalization

The dedupe layer normalizes these aliases:

- `twitter.com`, `www.twitter.com`, `mobile.twitter.com`, `www.x.com` -> `x.com`
- `m.okjike.com`, `web.okjike.com`, `www.okjike.com` -> `okjike.com`
- `old.reddit.com`, `www.reddit.com`, `np.reddit.com`, `i.reddit.com`, `amp.reddit.com` -> `reddit.com`
- `www.weixin.qq.com` -> `mp.weixin.qq.com`

Short-link domains are expanded before dedupe:

- `t.co`
- `bit.ly`
- `tinyurl.com`
- `goo.gl`
- `ow.ly`
- `is.gd`
- `buff.ly`
- `b23.tv`
