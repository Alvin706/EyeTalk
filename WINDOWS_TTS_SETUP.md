# Windows系统TTS设置说明

## 概述
EyeTalk在Windows系统上使用pyttsx3引擎进行语音合成，支持中文语音朗读。

## 系统要求
- Windows 10/11
- Python 3.8+
- 中文语音包（推荐）

## 安装步骤

### 1. 安装依赖
```bash
pip install pyttsx3
```

### 2. 检查中文语音包
Windows系统通常自带中文语音包，但建议检查：

1. 打开"设置" → "时间和语言" → "语音"
2. 在"语音包"下查看是否有中文语音
3. 如果没有，可以下载中文语音包

### 3. 测试TTS功能
运行测试脚本：
```bash
python test_cross_platform_tts.py
```

## 常见问题

### 问题1: 没有中文语音
**解决方案:**
1. 在Windows设置中添加中文语音包
2. 或者使用英文语音（系统会自动处理中文）

### 问题2: 语音质量不佳
**解决方案:**
1. 调整语速：修改代码中的`rate`参数
2. 调整音量：修改代码中的`volume`参数

### 问题3: 语音不播放
**解决方案:**
1. 检查系统音量设置
2. 确认音频设备正常工作
3. 重启应用程序

## 代码配置

在`input_system/tts_engine.py`中，Windows系统的配置：

```python
elif platform.system() == "Windows":  # Windows
    # Windows系统使用pyttsx3，但优化配置
    engine = pyttsx3.init()
    engine.setProperty('rate', 150)  # 语速
    engine.setProperty('volume', 0.8)  # 音量
    
    # 查找中文语音
    voices = engine.getProperty('voices')
    chinese_voice = None
    
    if voices:
        # 优先查找中文语音
        for voice in voices:
            voice_name = voice.name.lower()
            if any(keyword in voice_name for keyword in ['chinese', 'mandarin', 'zh', 'cn', 'ting', 'sin', 'mei', '微软', 'xiaoxiao', 'huihui']):
                chinese_voice = voice
                break
        
        # 如果没找到中文语音，使用第一个可用语音
        if not chinese_voice and voices:
            chinese_voice = voices[0]
        
        if chinese_voice:
            engine.setProperty('voice', chinese_voice.id)
```

## 性能优化

1. **语音缓存**: 系统会自动缓存语音引擎实例
2. **并发处理**: 每次朗读都会重新初始化引擎，避免并发问题
3. **错误处理**: 包含完整的错误处理和日志记录

## 与macOS的差异

| 特性 | macOS | Windows |
|------|-------|---------|
| 语音引擎 | 系统say命令 | pyttsx3 |
| 中文语音 | Tingting | 微软中文语音 |
| 语音质量 | 优秀 | 良好 |
| 稳定性 | 高 | 中等 |

## 故障排除

如果遇到问题，请检查：
1. Python环境是否正确
2. pyttsx3是否正确安装
3. 系统语音设置
4. 音频设备状态
5. 查看日志文件获取详细错误信息 