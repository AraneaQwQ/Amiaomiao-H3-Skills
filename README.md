# Amiaomiao H3 Skills｜阿喵喵的 H3 Skill 集合

## 动作迁移与人物替换 · Motion transfer and character replacement

[下载原始 RAR / Download RAR](https://raw.githubusercontent.com/AraneaQwQ/Amiaomiao-H3-Skills/main/downloads/action-transfer-skill.rar) · [查看源码 / Browse source](skills/action-transfer-skill/) · [H3 Toolbox](https://github.com/AraneaQwQ/ComfyUI-ximiao-H3-Toolbox)

给出源视频和角色参考图，Skill 会引导你确认人物对应关系、动作和声音处理方式，生成 MiniMax H3 Ref2VA 六段式提示词。

Provide a source video and character reference images. The skill helps you map characters and choose how to handle motion and audio, then writes a six-part MiniMax H3 Ref2VA prompt.

### 安装与调用 · Install and use

1. 解压 RAR，或从源码复制完整的 action-transfer-skill 文件夹。放入客户端的技能目录，例如 Codex 的 ~/.agents/skills/。确认 SKILL.md 位于该文件夹的第一层，重新启动客户端。
2. 附上视频和参考图，输入「使用 action-transfer-skill，把视频里左侧人物替换为图 1 的角色，保留动作和原声。」

1. Extract the RAR or copy the entire action-transfer-skill folder from source into your client's skills directory, such as ~/.agents/skills/ for Codex. Keep SKILL.md directly inside action-transfer-skill and restart the client.
2. Attach the video and image, then ask “Use action-transfer-skill to replace the person on the left with the character in image 1. Keep the motion and original audio.”

[下载 ComfyUI 双采接续工作流 v1.6 / Download the ComfyUI dual-pass workflow v1.6](https://raw.githubusercontent.com/AraneaQwQ/ComfyUI-ximiao-H3-Toolbox/main/workflows/Amiaomiao-H3-Dual-Pass-v1.6-Motion-Transfer.json)
