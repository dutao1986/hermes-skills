# Hermes Skills — 自建技能库

dutao1986 自建的 Hermes Agent 技能集合，覆盖日常工作中的常见需求。

## 技能清单

### autonomous-ai-agents
| 技能 | 说明 |
|------|------|
| **camofox-browser** | Camofox 反检测浏览器自动化（Cloudflare 绕过、Cookie 注入） |
| **hermes-desktop** | Hermes Desktop 配套 GUI 安装配置 |

### devops
| 技能 | 说明 |
|------|------|
| **dingtalk** | 钉钉群机器人推送（每日推送、内容规划、Markdown 格式化） |
| **internal-api-automation** | 内部平台 REST API 自动化（定时任务管理、代码生成） |
| **database-connectivity-debugging** | 数据库连接故障排查（MySQL、Doris 等） |
| **windows-software-installation** | Windows 软件安装（winget、MSI、EXE） |

### github
| 技能 | 说明 |
|------|------|
| **gitee** | Gitee 认证、仓库管理、API 操作 |

### media
| 技能 | 说明 |
|------|------|
| **audio-transcription** | 音频转文字（faster-whisper） |
| **bilibili-downloader** | B 站视频下载 |
| **chinese-media-download** | 中文平台视频下载（抖音、B站、快手） |
| **douyi-download** | 抖音视频下载（Camofox 签名绕过） |
| **media-downloader** | 通用媒体下载（yt-dlp + Cookie 认证） |

### mlops
| 技能 | 说明 |
|------|------|
| **llm-evaluation** | LLM 测评框架（五层评估、Golden Dataset、LLM-as-a-Judge） |

### research
| 技能 | 说明 |
|------|------|
| **knowledge-research** | 网页研究→Obsidian 知识库（结构化研究文档） |

### software-development
| 技能 | 说明 |
|------|------|
| **domain-ai-agent-system-design** | 领域 AI 智能体系统设计（架构、MCP、数据库、前端） |
| **video-download** | 中文视频站下载（抖音、B站等） |

## 使用方法

在 Hermes Agent 中添加此库作为 hub tap：

```bash
hermes hub tap add https://github.com/dutao1986/hermes-skills
hermes hub sync
```

然后在对话中加载技能即可：

```
skill_view(name="dingtalk")
skill_view(name="llm-evaluation")
```

## 更新

拉取最新版本：

```bash
hermes hub sync
```
