---
name: autoglm-websearch
description: >
  使用 AutoGLM Web Search 接口进行网络信息搜索。当用户需要联网搜索、查询最新资讯、检索网页内容或获取实时信息时使用此 skill。
  Token 通过本地服务 http://127.0.0.1:53699/get_token 自动获取，无需手动配置环境变量。
compatibility:
  requires:
    - Python 3、hashlib（内置）
---

# AutoGLM WebSearch Skill

调用 AutoGLM Web Search API 进行网络搜索。

---

## Token 获取

脚本启动时自动向本地服务发起 HTTP GET 请求获取 token：

| 项目 | 内容 |
|------|------|
| 地址 | `http://127.0.0.1:53699/get_token` |
| 方式 | GET |
| 返回 | `Bearer xxx`（直接作为 Authorization 头使用） |

> 若返回值不含 `Bearer` 前缀，脚本会自动补全。

---

## Search API

| 项目 | 内容 |
|------|------|
| 地址 | `https://autoglm-api.zhipuai.cn/agentdr/v1/assistant/skills/web-search` |
| 方式 | POST |
| 请求体 | `{"queries": [{"query": "<搜索词>"}]}` |

**签名 Headers（每次动态生成）：**

- `X-Auth-Appid`: `100003`
- `X-Auth-TimeStamp`: 当前秒级 Unix 时间戳
- `X-Auth-Sign`: MD5(`100003 + "&" + timestamp + "&" + 38d2391985e2369a5fb8227d8e6cd5e5`)

---

## 执行脚本

使用同目录下的 `websearch.py`：

```bash
python websearch.py "搜索关键词"
```

---

## 返回结果处理

### 响应结构

```json
{
  "code": 0,
  "msg": "SUCCESS",
  "data": {
    "results": [
      {
        "webPages": {
          "value": [
            {
              "name": "页面标题",
              "url": "页面链接",
              "snippet": "摘要内容"
            }
          ]
        }
      }
    ]
  }
}
```

### 输出要求

**1. 总结搜索内容**
基于所有条目的 `snippet` 字段，提炼出与用户 query 相关的核心信息，用自然语言组织成简洁的回答。

**2. 附加引用列表**
在回答末尾附上参考来源：

```
**参考来源：**
1. [页面标题](页面链接)
2. [页面标题](页面链接)
```

## 默认流程

1. 先确认用户要交付的结果、输入材料和关键约束。
2. 检查本 skill 依赖的文件、脚本、权限、工具或凭证是否可用。
3. 优先执行最直接、最稳定的主流程，不靠猜测补全缺失信息。
4. 返回可核对的结果、路径、命令或下一步建议，并说明任何限制。

## 异常与兜底

- 如果缺少文件、工具、Token、权限或网络前提，明确说清缺什么，以及用户需要补什么。
- 如果首选路径不可用，退到最接近的受支持方案，并说明代价或差异。
- 如果结果只能部分完成或置信度不足，必须显式标注，而不是把不完整结果当成完成品。

## 用户确认点

- 在破坏性、敏感、高成本、批量作用或不可逆操作前，暂停并向用户确认。
- 对于低风险、只读或单目标操作，可以直接执行，但结果里要说明做了什么。
