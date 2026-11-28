# 海外 TikTok 短剧剪辑 Skill

每部 AI 短剧默认给 5–6 条中文剪辑方案，按推荐顺序展示适合海外 TikTok 的开头、故事线和结尾悬念。每条附观众问题链、原素材和成片两套时间码、画面定位及对白接法。每条分别评估蒙太奇，素材合适就在该版剪辑单里逐刀写明镜头与声音怎么接。可选做开场对照，用同一条主线测试不同钩子。[查看蒙太奇逐刀示例](references/montage.md)

## 安装

**WorkBuddy** 可以把下面整句话一次发到对话框。当前版本支持从链接安装时，WorkBuddy 会处理下载和安装。出现确认提示时按页面操作。

> 请下载并安装这个 WorkBuddy 技能 https://raw.githubusercontent.com/liukanglin1988-star/ai-short-drama-tiktok-edit/main/downloads/ai-short-drama-tiktok-edit.zip

也可以[直接下载安装 ZIP](https://raw.githubusercontent.com/liukanglin1988-star/ai-short-drama-tiktok-edit/main/downloads/ai-short-drama-tiktok-edit.zip)，在 WorkBuddy 的「技能」→「添加技能」中上传 ZIP。压缩包已经包含正确命名的 Skill 文件夹，可直接上传。

**Codex** 用户把安装 ZIP 解压，复制完整的 `ai-short-drama-tiktok-edit` 文件夹到 `~/.codex/skills/`。使用自定义 `CODEX_HOME` 时，放到对应的 `skills` 子目录，然后重新打开会话。

## 使用

安装启用后，在 WorkBuddy 把原片或按集拆开的短剧作为消息附件提交，即可让 WorkBuddy 按附件内容匹配技能。默认给 5–6 条中文剪辑方案。若附件还没提交，先按 WorkBuddy 的发送按钮。想指定目标市场、条数、时长、字幕语言或导出 MP4 时，可以和素材一起写一句要求。以下是可选提示示例。

> $ai-short-drama-tiktok-edit 给这部剧做 5–6 条英语区 TikTok 预告的中文剪辑方案。按推荐顺序列出差异，标出每刀的原文件名和时间码。

> $ai-short-drama-tiktok-edit 用这些原片给我做两条 9:16 的 MP4，一条从证据曝光开场，一条跟主角视角走。每条都附中文剪辑单。

> $ai-short-drama-tiktok-edit 用同一版主线给我做一对前三秒开场对照，其中一版用证据和人物反应做蒙太奇。标出共用接点和跨镜头的对白时间。

文字方案需要能读取原素材。成片默认每条少于三分钟，交付时在每条视频下写明故事顺序和剪辑理由。当前会话无法直接播放本地视频时，随包脚本可用本机 FFmpeg 快速生成带时间映射的预览。Windows 会检查常见的剪映、CapCut 安装目录。这个本地读取步骤无需联网、FFprobe 或专用 API 密钥。[本地读取说明](references/local-media.md)

初次安装后，也可以用这段虚构素材试调用。在同一条消息里告诉助手要文字剪辑方案，并查看它是否按素材证据标注时间轴、对白限制和悬念。

> 使用 ai-short-drama-tiktok-edit 技能。只有这段虚构素材描述。E01 00:00–00:04，女孩拿着邀请函却被守卫拦住；00:04–00:08，守卫发现邀请函上的日期是明天；00:08–00:12，门内有人喊出女孩的名字，守卫回头。给一条中文文字剪辑单，写出开场、蒙太奇选法、断点和故事理由。

项目采用 [MIT License](LICENSE)。
