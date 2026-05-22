# DeepSeek V3 Integration Design

## Goal

将当前依赖 `FakeLLMClient` 的演示链路升级为：

- 优先使用真实 `DeepSeek`
- 在失败时自动回退到 demo/fake 模式
- 对用户明确展示当前运行模式

此次升级覆盖两条核心能力：

1. `JD / Resume` 结构化抽取
2. `Follow-up` 问答回答生成

项目目标不是引入复杂的模型平台能力，而是让现有 MVP 在保留可演示稳定性的同时，具备真实模型推理路径。

## Product Behavior

默认行为：

- 若配置了可用的 DeepSeek key，则优先调用真实模型
- 若未配置 key、请求失败、返回不可解析、格式不合法，则回退到现有 demo/fake 能力

用户必须能感知当前模式：

- `DeepSeek Active`
- `Demo Fallback`

这项透明性是产品行为的一部分，不是仅供开发调试的内部信息。

## Scope

### In Scope

- 增加 DeepSeek 配置项
- 新增真实 LLM 客户端实现
- 增加带回退能力的 LLM 选择/包装机制
- 将结构化抽取切换为真实模型优先
- 将 follow-up 回答切换为真实模型优先
- 返回并展示当前模型模式
- 增加失败回退测试

### Out of Scope

- 流式输出
- 多模型切换 UI
- embedding 模型接入
- 成本统计、token 看板
- prompt 管理系统
- 多轮上下文记忆增强

## Configuration

新增配置项：

- `APP_LLM_PROVIDER=deepseek`
- `APP_DEEPSEEK_API_KEY`
- `APP_DEEPSEEK_BASE_URL`
- `APP_DEEPSEEK_MODEL`
- `APP_LLM_FALLBACK_ENABLED=true`
- `APP_LLM_TIMEOUT_SECONDS`

推荐行为：

- `provider` 默认值可为 `deepseek`
- 若 `api_key` 为空，且 `fallback_enabled=true`，则直接进入 fallback
- 若 `fallback_enabled=false`，则严格报错

## Architecture

## LLM Layer

保留 `LLMClient` 抽象，新增：

- `DeepSeekLLMClient`
- `FakeLLMClient`
- `FallbackLLMClient` 或等价工厂/组合逻辑

推荐实现方式：

- 由工厂函数统一创建运行时客户端
- 工厂根据配置决定优先真实模型还是 fallback
- 上层服务不直接关心 provider 细节

## Modes

系统内部需要显式区分三类状态：

- `deepseek`
- `fallback`
- `error`（仅内部使用，若最终回退成功，对外仍表现为 fallback）

对前端和接口响应，公开状态只需：

- `deepseek`
- `fallback`

## Structured Extraction Design

`ExtractionService` 保持职责不变，但底层调用改为真实模型优先。

### Tasks

- `extract_jd`
- `extract_resume`

### Prompt Contract

每项任务都应要求模型返回严格 JSON。

示例目标结构：

#### JD

```json
{
  "requirements": ["Python", "FastAPI", "RAG"],
  "bonus_points": ["Docker"],
  "keywords": ["python", "fastapi", "rag"]
}
```

#### Resume

```json
{
  "skills": ["Python", "FastAPI"],
  "projects": ["Built a document QA app"],
  "evidence": ["Implemented API endpoints and document ingestion"]
}
```

### Validation Strategy

真实模型返回后必须做：

- JSON 解析
- 类型检查
- 必要字段存在性检查

如果任一步失败：

- 记录错误
- 若允许 fallback，则切到 fake
- 若不允许 fallback，则抛出可理解错误

## Follow-up Answer Design

当前 follow-up 逻辑基于检索命中后返回固定句式答案。  
`v3` 中改为真实模型生成回答。

### New Flow

1. 检索 reference 文档片段
2. 构造 prompt：
   - 用户问题
   - 相关 citations
   - 回答要求：只基于提供资料，不要编造
3. 调用 DeepSeek 生成回答
4. 返回回答 + citations + 当前模式

### Failure Behavior

如果 DeepSeek 问答失败：

- 若允许 fallback，返回当前安全默认回答
- 模式显示为 `fallback`

### Trust Principle

回答约束保持不变：

`宁可明确说证据不足，也不要装作很确定。`

真实模型接入后，这条原则必须更明确，而不是更弱。

## API Changes

在不破坏现有核心结构的前提下，响应中增加模式字段。

### Match Response

新增：

```json
{
  "mode": "deepseek"
}
```

或

```json
{
  "mode": "fallback"
}
```

### Chat Response

新增：

```json
{
  "mode": "deepseek"
}
```

或

```json
{
  "mode": "fallback"
}
```

## Frontend Behavior

前端应在分析区和追问区显示当前模式状态。

推荐形式：

- 小状态条
- 文案示例：
  - `DeepSeek Active`
  - `Demo Fallback`

显示原则：

- 不抢主视觉
- 但足够明显，方便演示和排查

## Error Handling

需要覆盖的失败场景：

- key 缺失
- 请求超时
- 网络失败
- HTTP 非 2xx
- 返回非 JSON
- JSON 结构不合法

每种失败都需要：

- 被捕获
- 可记录
- 可决定是否 fallback

不要让低层异常直接泄漏到用户界面。

## Logging

至少记录：

- 当前 provider
- 当前模式
- 是否发生 fallback
- fallback 原因概览

日志目标是帮助解释“为什么这次不是 DeepSeek Active”。

## Testing Strategy

### Unit Tests

- `DeepSeekLLMClient` 请求构造测试
- JSON 解析/验证测试
- fallback 触发测试

### Service Tests

- `extract_jd` 成功走真实客户端
- `extract_resume` 真实客户端失败后回退 fake
- `chat` 成功走真实客户端
- `chat` 失败后使用安全默认回答

### API Tests

- `/analysis/match` 返回 `mode`
- `/chat/query` 返回 `mode`
- 无 key 时仍能返回 fallback 结果

## Security Notes

- `API key` 只能来自环境变量，不写死在代码里
- 不在前端暴露 key
- 不在日志里打印完整 key

## Success Criteria

完成后应满足：

- 配置好 key 时，结构化抽取和 follow-up 走真实 DeepSeek
- 缺 key 或失败时，系统自动回退而不至于中断演示
- `match` 和 `chat` 响应都带模式字段
- 前端能明确显示 `DeepSeek Active` 或 `Demo Fallback`
- 测试覆盖真实优先与 fallback 两条路径

## Why This Is The Right V3

这版升级的价值在于：

- 保留 MVP 的稳定性
- 提升项目真实性
- 增强可解释性
- 面试时更容易讲出“工程上的容错设计”

它不是单纯把 fake 替换成真实模型，而是把“真实模型优先 + 明确 fallback + 模式透明化”做成产品行为。
