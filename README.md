# 红笔 - 小红书批量内容生产工具

用 AI 批量生产小红书图文内容，支持文案生成、封面图制作、标签推荐。

## 安装

```bash
pip install -e .
```

## 配置

```bash
# 设置 API Key（首次使用必须先配置）
红笔 配置 --key your-api-key-here

# 可选：自定义 API 地址和模型
红笔 配置 --key your-key --url https://api.openai.com/v1/chat/completions --model gpt-4
```

## 使用

### 生成文案
```bash
# 基础用法，生成 3 篇
红笔 文案 --input "一款好用的防晒霜推荐"

# 指定风格和数量
红笔 文案 --input "周末去哪里玩" --style 吐槽 --count 5

# 指定输出目录
红笔 文案 --input "内容" -o ./my_posts
```

### 生成封面
```bash
红笔 封面 --title "标题文字" --template 1
红笔 封面 --title "标题" --subtitle "副标题" --template 3 -o ./output
```

### 生成标签
```bash
红笔 标签 --input "护肤"
红笔 标签 --input "美食" --count 5
```

### 一键完成
```bash
# 文案 + 封面 + 标签全搞定
红笔 一键 --input "健身打卡" --count 3

# 跳过封面
红笔 一键 --input "内容" --no-cover
```

### 查看配置
```bash
红笔 配置 --help
```

## 项目结构

```
hongbi/
├── hongbi/
│   ├── cli/          # 命令行命令
│   ├── core/         # AI 调用和提示词
│   ├── image/        # 封面图生成
│   └── utils/        # 配置和输出
├── pyproject.toml
└── README.md
```
