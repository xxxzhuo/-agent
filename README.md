# 芯片研发助手 (ChipAgent) v2.0

## 项目概述

芯片研发助手是一个专业的芯片设计与研发辅助系统，采用现代模块化架构，集成了高级的日志系统、工具注册表和可扩展的工具框架。系统通过与DeepSeek API集成，为芯片工程师提供智能化的设计建议和技术支持。

## 核心特性

✨ **模块化架构** - 清晰的代码组织结构，易于维护和扩展
📊 **8个专业工具** - 涵盖芯片规格查询、设计优化、工艺选择、内存设计等
🔧 **工具注册表系统** - 集中管理和动态加载工具
📝 **企业级日志系统** - 支持文件轮转、多级别日志、控制台输出
⚙️ **灵活配置管理** - 运行时动态调整参数
🤖 **DeepSeek API集成** - 支持完整的Function Calling机制

## 项目结构

```
芯片研发助手/
├── chipagent/                 # 主包
│   ├── __init__.py           # 包初始化
│   ├── logging_config.py     # 日志管理器
│   ├── tools/                # 工具模块
│   │   ├── __init__.py
│   │   ├── registry.py       # 工具注册表系统
│   │   ├── basic_tools.py    # 4个基础工具
│   │   └── advanced_tools.py # 4个高级工具
│   └── core/                 # 核心模块
│       ├── __init__.py
│       ├── config.py         # 配置管理
│       ├── agent.py          # 主代理类
│       └── utils.py          # 工具函数
├── main.py                   # 程序入口
├── logs/                     # 日志目录 (自动创建)
├── README.md                 # 项目文档
├── QUICKSTART.md             # 快速开始指南
└── requirements.txt          # 项目依赖
```

## 快速开始

### 1. 环境要求

- Python 3.8+
- pip 或其他包管理器

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置API密钥

设置环境变量：

```bash
# Windows (PowerShell)
$env:DEEPSEEK_API_KEY="your-api-key"

# Windows (CMD)
set DEEPSEEK_API_KEY=your-api-key

# Linux/Mac
export DEEPSEEK_API_KEY="your-api-key"
```

### 4. 运行程序

```bash
python main.py
```

## 使用示例

启动程序后，你可以进行多轮对话。Agent会自动选择合适的工具来帮助你：

```
╔═══════════════════════════════════════════════╗
║        芯片研发助手 (ChipAgent) v2.0          ║
╚═══════════════════════════════════════════════╝

你: 请查询Apple M1芯片的所有规格信息

助手: (系统调用check_chip_specifications工具)
Apple M1芯片是一款采用5nm工艺的高性能处理器...

👤 您: 建议采用什么工艺制程？
🔧 正在调用: suggest_manufacturing_process
🤖 助手: 根据你的需求，我建议采用7nm工艺...

👤 您: exit
👋 感谢使用芯片研发助手，再见！
```

## 架构设计

### Agent工作流

```
用户输入 
   ↓
DeepSeek API (deepseek-chat)
   ↓
┌─ Tool Calls? ─ Yes ─→ 执行工具函数 → 收集结果 ─┐
│                                              ↓
└─ No ─→ 生成最终回复 → 输出结果 ←─────────────┘
```

### 完整工具列表

#### 基础工具
1. **check_chip_specifications** - 查询芯片规格
   - 参数：chip_name, spec_type (process/power/performance/thermal/all)

2. **design_optimization** - 获取优化建议
   - 参数：optimization_type (power/performance/area/thermal), current_spec

3. **generate_test_plan** - 生成测试计划
   - 参数：chip_type, test_scope (unit/integration/system/all)

4. **verify_design** - 验证设计
   - 参数：design_file, verification_method (simulation/formal_verification/emulation)

#### 高级工具
5. **analyze_chip_architecture** - 分析芯片架构
   - 参数：chip_name, analysis_type (performance/efficiency/scalability/design)

6. **suggest_manufacturing_process** - 建议制造工艺
   - 参数：target_power, target_performance, volume (可选)

7. **design_memory_subsystem** - 设计内存子系统
   - 参数：bandwidth_requirement, latency_requirement (可选), die_area_budget (可选)

8. **estimate_yield_and_cost** - 估算良率和成本
   - 参数：die_size, process_node, defect_density (可选)

## 示例使用场景

### 场景1：查询芯片规格
```
用户: "请查询Apple M1芯片的所有规格信息"
→ Agent调用 check_chip_specifications
→ 返回详细的规格信息和分析
```

### 场景2：获取优化建议
```
用户: "我想优化一个芯片的功耗，目前功耗在25W，有什么建议？"
→ Agent调用 design_optimization
→ 返回多种功耗优化策略
```

### 场景3：生成测试计划
```
用户: "请为一个CPU芯片生成完整的测试计划"
→ Agent调用 generate_test_plan
→ 返回详细的单元测试、集成测试和系统测试计划
```

## 技术栈

- **LLM**: DeepSeek deepseek-chat
- **工具调用**: OpenAI-compatible Tools API
- **Python版本**: 3.8+
- **依赖库**:
  - openai: OpenAI兼容SDK（适配DeepSeek）
  - python-dotenv: 环境变量管理
  - requests: HTTP请求库

## 系统要求

- Python 3.8或更高版本
- 有效的OpenAI API密钥
- 网络连接以调用OpenAI API

## 定制化扩展

### 添加新的工具

在 `tools` 列表中添加新的工具定义，并在 `process_tool_call` 函数中实现对应的处理逻辑：

```python
def process_tool_call(tool_name: str, tool_input: dict) -> Any:
    if tool_name == "your_new_tool":
        return your_new_tool_function(tool_input)
```

### 修改系统提示词

修改 `run_chip_research_agent` 函数中的 `system` 消息来自定义Agent的行为和专业性。

## 注意事项

- 确保API密钥正确配置且有充足的额度
- 某些工具调用可能需要额外的计算时间
- 建议在生产环境中添加错误处理和日志记录
- 遵守OpenAI的使用条款和隐私政策

## 许可证

MIT License

## 支持

如遇到问题，请检查：
1. API密钥是否正确设置
2. 网络连接是否正常
3. OpenAI账户是否有充足额度
4. Python版本是否≥3.8

---

**版本**: 1.0
**最后更新**: 2026年2月
