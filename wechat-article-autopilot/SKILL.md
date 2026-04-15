---
name: wechat-article-autopilot
description: 一站式微信公众号内容生产工作流。根据用户给出的主题自动完成选题定位、信息检索、标题建议、中文草稿生成、公众号排版方案和发布准备。适用于用户提出“写一篇公众号文章”“根据这个主题出稿”“帮我排版并准备发布”等请求时，尤其适合与 wechat-tech-writer、wechat-product-manager-writer、wechat-article-formatter、wechat-draft-publisher 联动执行。
---

# 微信公众号一键出稿技能

## 目标
在用户只提供“主题”时，默认自动完成以下交付物，不先让用户补一堆参数：
1. 选题定位卡
2. 公众号标题候选
3. 可直接修改的 Markdown 草稿
4. 排版策略和 HTML 转换指令
5. 发布前检查清单
6. 可复制的后续提示词（使用技巧）

## 依赖与路由
按主题类型自动选择写作路径：
- 技术/工具/开源/AI模型评测：优先按 `wechat-tech-writer` 风格执行
- 产品拆解/方法论/行业观察：优先按 `wechat-product-manager-writer` 风格执行
- 仅要求排版：走 `wechat-article-formatter`
- 明确要求发到公众号后台：在完成排版后继续走 `wechat-draft-publisher`

## 默认假设（用户未补充时）
- 目标读者：对主题有兴趣的普通公众号读者
- 篇幅：1500-2200字
- 语气：专业但易懂
- 目标：可读、可转发、可直接复制到公众号编辑器

## 执行步骤
1. 识别主题与文章类型，确定写作角度（科普/评测/教程/观点）。
2. 用 WebSearch/WebFetch 获取 2-4 个高质量来源，优先官方文档与权威媒体。
3. 生成“选题定位卡”：受众、痛点、核心承诺、文章结构。
4. 生成 5-8 个标题，覆盖理性、故事、争议、实操四种风格。
5. 生成完整 Markdown 草稿（含导语、小标题、总结、行动引导）。
6. 生成排版方案：推荐 formatter 主题（tech/minimal/business）与原因。
7. 给出可执行命令，将 Markdown 转为 HTML。
8. 若用户要求发布，给出 draft publisher 命令并检查配置项。

## 输出格式（固定顺序）
按以下结构输出，避免漏项：

```markdown
## 1) 选题定位卡
...

## 2) 标题候选（5-8个）
...

## 3) 文章摘要（100-140字）
...

## 4) Markdown 草稿
示例：
  # 标题
  正文段落...

## 5) 排版方案（公众号）
- 推荐主题：
- 视觉建议：
- 转换命令：

## 6) 发布准备（可选）
- 配置检查：
- 发布命令：

## 7) 使用技巧（下次可直接复用的提示词）
...
```

## 排版与发布命令模板
在 Windows PowerShell 中优先使用以下命令模板：

```powershell
# Markdown -> HTML
python "C:/Users/MACHENIKE/.codex/skills/wechat-article-formatter/scripts/markdown_to_html.py" `
  --input "wechat-article-draft.md" `
  --theme tech `
  --output "wechat-article-formatted.html"
```

```powershell
# 发布到微信公众号草稿箱（用户明确要求时）
python "C:/Users/MACHENIKE/.codex/skills/wechat-draft-publisher/publisher.py" `
  --title "文章标题" `
  --content "wechat-article-formatted.html" `
  --author "作者名"
```

## 质量红线
- 不照搬原文，所有内容必须重组改写。
- 关键事实至少双源交叉核对。
- 不输出“参考资料”大段堆砌，链接只给关键来源。
- 不生成空泛鸡汤段落，段落必须承载信息或观点。

## 默认产出文件名
如果用户未指定文件名，使用：
- `wechat-article-draft.md`
- `wechat-article-formatted.html`

## 使用技巧入口
需要更多快捷话术时，读取 `references/usage-tips.md`。

## 异常与兜底

- 如果缺少文件、工具、Token、权限或网络前提，明确说清缺什么，以及用户需要补什么。
- 如果首选路径不可用，退到最接近的受支持方案，并说明代价或差异。
- 如果结果只能部分完成或置信度不足，必须显式标注，而不是把不完整结果当成完成品。

## 用户确认点

- 在破坏性、敏感、高成本、批量作用或不可逆操作前，暂停并向用户确认。
- 对于低风险、只读或单目标操作，可以直接执行，但结果里要说明做了什么。
