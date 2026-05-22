# Frontend V2 Design For JD Resume RAG Assistant

## Goal

将当前可用但偏开发态的单页工具，升级为一个更适合面试演示的 `三步引导式` 产品页面。

`v2` 的目标不是重写技术栈，也不是增加后端能力，而是让现有流程：

- 更清楚
- 更可信
- 更像一个完整产品

页面应当让面试官在短时间内理解这个项目的核心价值：

`上传资料 -> 生成匹配分析 -> 基于证据继续追问`

## Product Positioning

页面定位为：

- `演示型产品`
- `专业产品感`
- `匹配结论优先`

它应该看起来像一个真实 SaaS 功能页，而不是调试界面或内部工具面板。

## Scope

### In Scope

- 重构首页信息架构为三步引导式
- 重做结果展示方式，不再直接展示原始 JSON
- 增加明确的界面状态反馈
- 优化视觉层次、版式、排版和按钮反馈
- 保持现有接口协议不变
- 保持现有模板 + CSS + 原生 JS 方案

### Out of Scope

- 改后端分析逻辑
- 接入真实 LLM
- 引入前端框架
- 增加用户登录、历史记录页、设置页
- 增加新的产品页面或官网落地页

## Primary User Journey

用户在首页完成三步：

1. 上传 `JD`、`Resume`、`Reference Notes`
2. 运行匹配分析，先看总体结论
3. 围绕分析结果继续追问，并查看引用来源

整页必须围绕这条主路径组织，而不是让三个区域平铺后由用户自行理解流程。

## Page Structure

### 1. Hero

页面顶部使用短标题 + 简短说明：

- 标题直接说明核心价值
- 副标题强调这是 `grounded analysis`，不是普通聊天工具

推荐语义：

- 标题：上传岗位描述和简历，快速得到有依据的匹配分析
- 副标题：基于结构化抽取与资料检索，生成可解释的匹配结论、改写建议与追问回答

Hero 下方可以放一个简短的产品说明条，突出：

- `Structured Match Analysis`
- `Citation-backed Follow-ups`
- `Demo-ready Workflow`

### 2. Step 1: Upload Documents

这是流程起点。

需要明确区分三种文档类型：

- `JD`
- `Resume`
- `Reference Notes`

上传区应包含：

- 清楚的步骤编号
- 简短操作提示
- 文件选择控件
- 上传按钮
- 上传结果区

上传成功后，结果区不显示原始 JSON，而显示文档卡片列表。

每张文档卡片显示：

- 文件名
- 识别类型
- 当前状态，例如 `Ready`

### 3. Step 2: Match Analysis

这是页面核心。

分析完成后，结果模块必须优先突出 `匹配结论`，而不是把所有信息平铺。

推荐卡片顺序：

1. `Overall Match`
2. `Strong Matches`
3. `Gaps`
4. `Risks`
5. `Suggested Resume Rewrites`
6. `Interview Questions`

其中：

- `Overall Match` 是主摘要卡，视觉上最大
- `Strong Matches` 和 `Gaps` 是第二层
- `Risks`、`Rewrite`、`Interview Questions` 是支持层

不显示原始 JSON 结构。
如果需要调试信息，应保留为隐藏或开发态机制，而不是默认展示给用户。

### 4. Step 3: Follow-up Questions

这一步体现 `RAG` 价值。

交互区包含：

- 问题输入框
- 提交按钮
- 回答展示卡
- 引用来源列表

回答展示应强调：

- 回答文本
- 证据来源

引用来源至少显示：

- 来源文件名
- 截断后的相关片段

设计重点不是“聊天感”，而是“有依据的追问”。

## Interaction States

页面至少支持以下状态：

- `idle`：还未上传文档
- `uploading`：正在上传
- `ready`：文档就绪，可以分析
- `analyzing`：正在生成分析
- `analysis-ready`：分析结果已返回
- `asking`：正在追问
- `error`：任一阶段发生失败

这些状态必须映射到可见 UI：

- 按钮禁用/启用
- 提示文本变化
- 加载文案
- 错误反馈

不能只在控制台或 `alert` 中体现状态。

## Visual Direction

整体风格采用：

- 明亮背景
- 柔和渐变或轻氛围层
- 清晰卡片层级
- 专业、中性的配色

推荐视觉倾向：

- 主色：`teal`
- 辅色：`slate`
- 背景：`warm neutral` 或偏冷白

避免：

- 纯白大平面
- 过强的营销感
- 花哨动画
- 紫色默认 AI 风格

## Content Hierarchy

必须保证一眼看过去时，用户先看到的是：

1. 这是做什么的
2. 当前做到第几步
3. 当前结果好不好
4. 下一步能做什么

所以每个区块都应当有：

- 步骤标题
- 简短说明
- 操作区域
- 结果区域

## Error Handling In UI

前端需要把错误从“静默失败”升级到“可理解反馈”。

至少覆盖：

- 未上传足够文档就点分析
- 上传失败
- 分析失败
- 追问失败
- 追问前未完成分析

错误提示应该：

- 简洁
- 明确
- 贴近当前操作位置

不应只输出底层异常文本。

## Implementation Strategy

保持当前技术路线：

- `Jinja2` 模板
- `app.css`
- `app.js`

实现时主要改动：

- 重写 `templates/index.html`
- 重写 `static/app.css`
- 重构 `static/app.js`

后端接口仅做极小配合：

- 如有必要，可增加更稳定的前端友好字段
- 不改核心 API 合约

## Success Criteria

`v2` 完成后，应满足：

- 首页看起来像一个可演示产品，而不是调试页
- 用户能明确理解三步流程
- 分析结果以卡片方式呈现，而不是 JSON
- 追问结果能清楚显示回答和引用
- 所有关键操作都有可见状态反馈
- 页面在桌面端和移动端都能正常阅读

## Why This Is The Right V2

这版前端升级能最大化放大当前项目价值：

- 不需要先重做后端
- 不需要先接真模型
- 能直接提升面试演示效果
- 能让现有 `upload / analysis / chat` 三条链路更像完整产品

这是一条高收益、低扩散的 `v2` 路线。
