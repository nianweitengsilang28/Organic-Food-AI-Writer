# API Key 获取与配置指引

## 1. 什么是 API Key？

API Key 是你访问 DeepSeek AI 服务的「通行证」。你需要一个 DeepSeek 开放平台账号，创建 Key 后，应用才能调用 AI 生成文案。

## 2. 获取步骤

### 第一步：注册 DeepSeek 账号

1. 打开浏览器，访问：**https://platform.deepseek.com**
2. 点击注册，填写手机号或邮箱
3. 完成验证，设置密码
4. 登录开放平台

### 第二步：创建 API Key

1. 登录后，在左侧菜单找到 **API Keys**
2. 点击 **创建 API Key** 按钮
3. 给 Key 起个名字（例如：`slogan-generator`）
4. 点击确认，系统会生成一串密钥
5. **立即复制保存**！Key 只显示一次，关闭后无法再次查看

> 🔑 Key 的格式类似：`sk-xxxxxxxxxxxxxxxxxxxxxxxx`

### 第三步：配置到项目

1. 在项目文件夹中找到 `.env.example` 文件
2. 将其**复制一份**，重命名为 `.env`
3. 用记事本打开 `.env`，将内容改为：
   ```
   DEEPSEEK_API_KEY=sk-你的密钥
   ```
4. 保存文件

### 第四步：启动验证

```bash
streamlit run app.py
```

如果页面没有出现「未配置 API Key」的警告，说明配置成功！

## 3. 常见问题

### Q: 需要付费吗？

DeepSeek API 按量计费，价格极低。`deepseek-chat` 模型每百万 token 仅需几元人民币，单次生成成本几乎可忽略不计。

### Q: Key 泄漏了怎么办？

立即登录 DeepSeek 开放平台 → API Keys → 删除旧 Key → 创建新 Key → 更新 .env 文件。

### Q: 在国内能正常访问吗？

可以。DeepSeek 是国内服务，无需科学上网，直接访问即可。

### Q: 提示 "Rate Limit" 错误？

新账号有请求频率限制。生成一次后稍等几秒再试即可。

## 4. 安全提醒

- ⚠️ `.env` 文件包含你的密钥，**绝对不要**分享给他人或上传到公开平台
- ⚠️ 项目的 `.gitignore` 已配置忽略 `.env`，提交代码时不会泄露
- ⚠️ 如果不小心泄露了 Key，立刻去控制台删除并重建
