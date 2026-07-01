# PushPlus — 推送到个人微信的替代方案

当用户没有企业微信、DingTalk 排版不合预期时，可用 PushPlus 替代直接推送到个人微信。

## PushPlus 是什么

[pushplus.plus](https://www.pushplus.plus) 是一个第三方消息推送平台，通过微信公众号模板消息将内容推送到用户的个人微信。

## 注册流程

1. 打开 https://www.pushplus.plus → 微信扫码登录
2. 在「一对一消息」页面复制你的 **用户 Token**
3. 用户 Token **不会过期**，永久有效，绑定账号身份

## API 调用

```bash
curl -X POST "https://www.pushplus.plus/send" \
  -H "Content-Type: application/json" \
  -d '{
    "token": "YOUR_TOKEN",
    "title": "AI 每日资讯",
    "content": "markdown内容",
    "template": "markdown"
  }'
```

## 免费版限制

- 每天 200 条发送额度（每天只发 1 条绰绰有余）
- 支持 markdown 格式
- 从 2019 年运营至今，相对稳定

## 与 DingTalk 对比

| 特性 | DingTalk | PushPlus |
|------|----------|----------|
| 接收方式 | 群聊机器人消息 | 公众号模板消息 |
| 安全设置 | 关键词/加签/IP白名单 | 无需设置 |
| Token 过期 | 不涉及 | 用户 Token 永久有效 |
| Markdown 支持 | 基础（无表格） | 基础 |
| 费用 | 免费 | 免费版 200条/天 |

## Cron Job 中的用法

与 DingTalk 的 self-delivery 模式相同，只是 curl 的目标地址不同：

```bash
curl -X POST "https://www.pushplus.plus/send" \
  -H "Content-Type: application/json" \
  -d @/tmp/pushplus_daily.json
```
