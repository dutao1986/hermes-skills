# faster-whisper Windows segfault 实测记录

## 环境

- OS: Windows 10 中文版
- Shell: git-bash (MSYS2) via Hermes terminal tool
- Python: 3.12 (Anaconda)
- faster-whisper: 1.2.1
- ctranslate2: 4.8.0
- onnxruntime: 1.27.0

## 症状

模型加载成功（打印"模型加载完成"），转录开始时 segfault：

```
/usr/bin/bash: line 57:   795 Segmentation fault      python ...
```

或模型加载阶段直接 segfault（不打印完成消息）：

```
加载 tiny 模型 (float32)...
/usr/bin/bash: line 3:   192 Segmentation fault      python ...
```

## 尝试过的变体均失败

| 变体 | 结果 |
|------|------|
| model='base', compute_type='int8' | Segfault |
| model='tiny', compute_type='float32' | Segfault |
| model='tiny', compute_type='int8' | Segfault |
| 内联 `python -c "..."` | Segfault |
| 写入 .py 文件再 `python script.py` | Segfault |

## 根因推测

`ctranslate2` 的 Windows 预编译 wheel 在 MSYS2/git-bash 进程环境中存在兼容性问题。疑似和信号处理、内存映射或 CPU feature detection 有关。

## 已验证可用的替代方案

1. **SpeechRecognition + Google Web Speech API** — 稳定，免费，无需 key
2. **openai-whisper + PyTorch** — 需 ~2GB 安装，但兼容性好
3. **Groq Whisper API** — 需 `GROQ_API_KEY`，速度快但依赖网络

## 验证命令

```bash
# 快速测试 ctranslate2 是否崩溃
python -c "from faster_whisper import WhisperModel; m = WhisperModel('tiny', device='cpu', compute_type='float32')"
```
