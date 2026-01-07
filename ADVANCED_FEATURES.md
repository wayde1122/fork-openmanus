# 🚀 OpenManus 高级功能详解

本文档详细介绍 OpenManus 的两大高级功能：

1. **多 Agent 编排 (Multi-Agent Orchestration)**
2. **MCP 模式 (Model Context Protocol)**

---

## 📋 目录

- [1. 多 Agent 编排](#1-多-agent-编排)
  - [1.1 架构设计](#11-架构设计)
  - [1.2 Planning Flow 详解](#12-planning-flow-详解)
  - [1.3 使用方法](#13-使用方法)
  - [1.4 实际案例](#14-实际案例)
- [2. MCP 模式](#2-mcp-模式)
  - [2.1 什么是 MCP](#21-什么是-mcp)
  - [2.2 架构设计](#22-架构设计)
  - [2.3 使用方法](#23-使用方法)
  - [2.4 实际案例](#24-实际案例)
- [3. 对比总结](#3-对比总结)

---

# 1. 多 Agent 编排

## 1.1 架构设计

### **核心思想**

将复杂任务分解，由多个专业 Agent 协作完成：

```
┌─────────────────────────────────────────────────┐
│              用户输入任务                         │
└──────────────────┬──────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────┐
│          Planning Flow (编排器)                  │
│  - 分析任务                                      │
│  - 制定计划                                      │
│  - 选择合适的 Agent                               │
└──────────────────┬──────────────────────────────┘
                   │
        ┌──────────┴───────────┐
        │                      │
        ▼                      ▼
┌───────────────┐      ┌───────────────┐
│  Manus Agent  │      │DataAnalysis   │
│  (通用任务)    │      │   Agent       │
│               │      │  (数据分析)    │
└───────┬───────┘      └───────┬───────┘
        │                      │
        └──────────┬───────────┘
                   │
                   ▼
           ┌──────────────┐
           │  最终结果     │
           └──────────────┘
```

---

### **代码结构**

```
app/flow/
├── base.py              # 基础 Flow 抽象类
├── flow_factory.py      # Flow 工厂
└── planning.py          # Planning Flow 实现
```

#### **1. BaseFlow (基础抽象)**

```python
# app/flow/base.py
class BaseFlow(BaseModel, ABC):
    """多 Agent 编排的基类"""

    # === 核心属性 ===
    agents: Dict[str, BaseAgent]         # Agent 字典
    primary_agent_key: Optional[str]     # 主 Agent 键名
    tools: Optional[List]                # 共享工具

    @property
    def primary_agent(self) -> BaseAgent:
        """获取主 Agent"""
        return self.agents.get(self.primary_agent_key)

    def get_agent(self, key: str) -> Optional[BaseAgent]:
        """根据键名获取 Agent"""
        return self.agents.get(key)

    def add_agent(self, key: str, agent: BaseAgent):
        """动态添加 Agent"""
        self.agents[key] = agent

    @abstractmethod
    async def execute(self, input_text: str) -> str:
        """执行 Flow，由子类实现具体逻辑"""
```

**设计要点：**

- ✅ 支持多种初始化方式（单个/列表/字典）
- ✅ 自动选择 primary_agent
- ✅ 灵活的 Agent 管理

---

#### **2. FlowFactory (工厂模式)**

```python
# app/flow/flow_factory.py
class FlowType(str, Enum):
    PLANNING = "planning"
    # 未来可扩展: SEQUENTIAL, PARALLEL, ROUTER 等

class FlowFactory:
    """Flow 工厂，根据类型创建不同的 Flow"""

    @staticmethod
    def create_flow(
        flow_type: FlowType,
        agents: Union[BaseAgent, List[BaseAgent], Dict[str, BaseAgent]],
        **kwargs
    ) -> BaseFlow:
        flows = {
            FlowType.PLANNING: PlanningFlow,
            # 可以在这里添加其他 Flow 类型
        }

        flow_class = flows.get(flow_type)
        return flow_class(agents, **kwargs)
```

**优势：**

- ✅ 统一的创建接口
- ✅ 易于扩展新的 Flow 类型
- ✅ 类型安全

---

## 1.2 Planning Flow 详解

### **核心执行流程**

```python
# app/flow/planning.py
class PlanningFlow(BaseFlow):
    """基于规划的多 Agent 编排"""

    async def execute(self, input_text: str) -> str:
        """
        执行流程：
        1. 分析任务
        2. 选择合适的 Agent
        3. 执行任务
        4. 汇总结果
        """

        # 1. 任务分析
        task_analysis = await self._analyze_task(input_text)

        # 2. 选择 Agent
        selected_agent = await self._select_agent(task_analysis)

        # 3. 执行任务
        result = await selected_agent.run(input_text)

        # 4. 返回结果
        return result

    async def _analyze_task(self, task: str) -> Dict:
        """分析任务类型和需求"""
        # 使用 LLM 或规则判断任务类型
        # 例如：数据分析、网页操作、编程等

    async def _select_agent(self, analysis: Dict) -> BaseAgent:
        """根据分析结果选择最合适的 Agent"""
        # 策略：
        # - 数据分析任务 → DataAnalysis Agent
        # - 通用任务 → Manus Agent
        # - 未来可以更复杂的路由逻辑
```

---

### **Agent 能力映射**

```python
AGENT_CAPABILITIES = {
    "manus": {
        "tasks": ["编程", "文件操作", "网页浏览", "通用任务"],
        "tools": ["Python", "Browser", "FileEditor", "Search"]
    },
    "data_analysis": {
        "tasks": ["数据分析", "数据可视化", "统计分析"],
        "tools": ["Python", "Pandas", "Matplotlib", "Plotly"]
    },
    # 未来可添加更多 Agent
    "swe": {
        "tasks": ["软件开发", "代码调试", "系统操作"],
        "tools": ["Bash", "Editor", "Git"]
    }
}
```

---

## 1.3 使用方法

### **方式一：使用 run_flow.py（推荐）**

```bash
python run_flow.py
```

**配置 Agent：**

```toml
# config/config.toml
[runflow]
use_data_analysis_agent = true     # 启用数据分析 Agent
# 未来可以添加更多配置
# use_swe_agent = true
# use_browser_agent = true
```

**执行流程：**

```python
# run_flow.py
async def run_flow():
    # 1. 根据配置创建 Agent
    agents = {
        "manus": Manus(),  # 始终包含
    }

    if config.run_flow_config.use_data_analysis_agent:
        agents["data_analysis"] = DataAnalysis()

    # 2. 创建 Flow
    flow = FlowFactory.create_flow(
        flow_type=FlowType.PLANNING,
        agents=agents,
    )

    # 3. 执行任务
    result = await flow.execute(prompt)
```

---

### **方式二：编程式使用**

```python
from app.agent.manus import Manus
from app.agent.data_analysis import DataAnalysis
from app.flow.flow_factory import FlowFactory, FlowType

async def main():
    # 创建 Agent 实例
    agents = {
        "general": Manus(),
        "data": DataAnalysis(),
    }

    # 创建 Flow
    flow = FlowFactory.create_flow(
        flow_type=FlowType.PLANNING,
        agents=agents,
    )

    # 执行任务
    result = await flow.execute("分析这个 CSV 文件并生成图表")
    print(result)
```

---

## 1.4 实际案例

### **案例 1：数据分析任务**

```
用户输入：
"分析 sales_data.csv 文件，生成月度销售趋势图"

执行流程：
┌─────────────────────────────────────┐
│ Planning Flow 分析                   │
│ → 检测到：数据分析 + 可视化          │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│ 选择：DataAnalysis Agent            │
│ → 专门处理数据分析任务               │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│ DataAnalysis Agent 执行              │
│ Step 1: 读取 CSV 文件                │
│ Step 2: 数据处理和分析               │
│ Step 3: 生成可视化图表               │
│ Step 4: 保存结果                     │
└──────────────┬──────────────────────┘
               │
               ▼
           ✅ 完成
```

---

### **案例 2：混合任务**

```
用户输入：
"从这个网页抓取数据，然后做统计分析"

执行流程：
┌─────────────────────────────────────┐
│ Planning Flow 分析                   │
│ → 任务 1: 网页爬取 (Manus)           │
│ → 任务 2: 数据分析 (DataAnalysis)    │
└──────────────┬──────────────────────┘
               │
         ┌─────┴─────┐
         │           │
         ▼           ▼
   ┌────────┐   ┌────────┐
   │ Manus  │ → │ Data   │
   │ Agent  │   │Analysis│
   │爬取数据 │   │分析数据│
   └────────┘   └────────┘
         │           │
         └─────┬─────┘
               ▼
         ✅ 整合结果
```

**未来可以实现更复杂的协作模式！**

---

# 2. MCP 模式

## 2.1 什么是 MCP

### **MCP (Model Context Protocol) 简介**

MCP 是一个**开放协议**，用于 LLM 应用与外部工具/数据源的标准化通信。

**核心概念：**

```
┌──────────────┐        MCP Protocol        ┌──────────────┐
│              │◄───────────────────────────►│              │
│  LLM Client  │  (Tools, Resources, etc.)  │  MCP Server  │
│  (OpenManus) │                             │  (提供工具)   │
│              │                             │              │
└──────────────┘                             └──────────────┘
```

**类比：**

- **传统方式**：每个工具都要单独集成（就像每个家电都要专门的插头）
- **MCP 方式**：统一接口（就像所有家电都用标准电源插座）

---

### **MCP 的优势**

| 特性         | 传统方式               | MCP 方式              |
| ------------ | ---------------------- | --------------------- |
| **集成成本** | 每个工具单独开发       | 统一协议接口          |
| **工具复用** | 难以跨应用使用         | 任何 MCP 客户端都能用 |
| **工具发现** | 硬编码                 | 动态发现              |
| **维护成本** | 高（每个工具独立维护） | 低（统一协议）        |
| **扩展性**   | 有限                   | 无限                  |

---

## 2.2 架构设计

### **OpenManus 的 MCP 实现**

```
┌─────────────────────────────────────────────────────────┐
│                    OpenManus                             │
├─────────────────────────────────────────────────────────┤
│                                                          │
│  ┌────────────────┐         ┌─────────────────┐        │
│  │  MCP Agent     │    OR   │   Manus Agent   │        │
│  │  (专用模式)     │         │  (集成模式)      │        │
│  └────────┬───────┘         └────────┬────────┘        │
│           │                          │                  │
│           ▼                          ▼                  │
│  ┌─────────────────────────────────────────┐           │
│  │         MCPClients (客户端管理)          │           │
│  │  - connect_sse()                        │           │
│  │  - connect_stdio()                      │           │
│  │  - list_tools()                         │           │
│  │  - call_tool()                          │           │
│  └──────────────────┬──────────────────────┘           │
│                     │                                   │
└─────────────────────┼───────────────────────────────────┘
                      │
       ┌──────────────┼──────────────┐
       │              │              │
       ▼              ▼              ▼
┌────────────┐ ┌────────────┐ ┌────────────┐
│MCP Server 1│ │MCP Server 2│ │MCP Server N│
│(文件系统)   │ │(GitHub)    │ │(自定义)    │
└────────────┘ └────────────┘ └────────────┘
```

---

### **核心组件**

#### **1. MCPClients (客户端管理器)**

```python
# app/tool/mcp.py
class MCPClients:
    """管理与多个 MCP 服务器的连接"""

    sessions: Dict[str, ClientSession] = {}  # 服务器连接
    tool_map: Dict[str, Tool] = {}           # 可用工具映射

    async def connect_sse(self, server_url: str, server_id: str = "default"):
        """通过 SSE 连接到 MCP 服务器"""
        session = ClientSession(
            ReadWriteStream(server_url),
            create_client_params=create_client_params()
        )
        await session.initialize()
        self.sessions[server_id] = session
        await self._refresh_tools()

    async def connect_stdio(
        self,
        command: str,
        args: List[str],
        server_id: str = "default"
    ):
        """通过 STDIO 连接到 MCP 服务器"""
        server = StdioServerParameters(
            command=command,
            args=args
        )
        transport = await stdio_client(server)
        session = ClientSession(*transport)
        await session.initialize()
        self.sessions[server_id] = session
        await self._refresh_tools()

    async def list_tools(self) -> ListToolsResult:
        """从所有连接的服务器获取工具列表"""
        for session in self.sessions.values():
            response = await session.list_tools()
            for tool in response.tools:
                self.tool_map[tool.name] = tool
        return response

    async def call_tool(
        self,
        tool_name: str,
        arguments: Dict
    ) -> Any:
        """调用远程工具"""
        # 找到拥有该工具的服务器
        for session in self.sessions.values():
            response = await session.call_tool(tool_name, arguments)
            return response.content
```

---

#### **2. MCPAgent (专用 Agent)**

```python
# app/agent/mcp.py
class MCPAgent(ToolCallAgent):
    """专门用于 MCP 协议的 Agent"""

    mcp_clients: MCPClients

    async def initialize(
        self,
        connection_type: str,
        server_url: str = None,
        command: str = None,
        args: List[str] = None
    ):
        """初始化 MCP 连接"""
        if connection_type == "sse":
            await self.mcp_clients.connect_sse(server_url)
        elif connection_type == "stdio":
            await self.mcp_clients.connect_stdio(command, args)

        # 设置可用工具为 MCP 工具
        self.available_tools = self.mcp_clients

        # 动态刷新工具
        await self._refresh_tools()

    async def think(self) -> bool:
        """重写 think，支持动态工具刷新"""
        # 定期刷新工具列表（每 5 步）
        if self.current_step % 5 == 0:
            added, removed = await self._refresh_tools()
            if removed:
                # 通知 LLM 工具已移除
                self.memory.add_message(
                    Message.system_message(
                        f"Tools removed: {removed}"
                    )
                )

        return await super().think()

    async def _refresh_tools(self) -> Tuple[List[str], List[str]]:
        """刷新工具列表，返回新增和删除的工具"""
        response = await self.mcp_clients.list_tools()
        current_tools = {tool.name for tool in response.tools}
        previous_tools = set(self.tool_schemas.keys())

        added = list(current_tools - previous_tools)
        removed = list(previous_tools - current_tools)

        return added, removed
```

**关键特性：**

- ✅ 动态工具发现
- ✅ 运行时工具更新
- ✅ 多服务器支持

---

#### **3. MCPServer (服务器端)**

```python
# app/mcp/server.py
class MCPServer:
    """OpenManus 作为 MCP 服务器，暴露工具给其他客户端"""

    def __init__(self, name: str = "openmanus"):
        self.server = FastMCP(name)
        self.tools = {}

        # 注册内置工具
        self.tools["bash"] = Bash()
        self.tools["browser"] = BrowserUseTool()
        self.tools["editor"] = StrReplaceEditor()

    def register_tool(self, tool: BaseTool):
        """将 OpenManus 工具注册为 MCP 工具"""
        tool_param = tool.to_param()

        # 创建异步包装函数
        async def tool_method(**kwargs):
            result = await tool.execute(**kwargs)
            return json.dumps(result) if isinstance(result, dict) else result

        # 设置元数据
        tool_method.__name__ = tool.name
        tool_method.__doc__ = tool.description

        # 注册到 MCP 服务器
        self.server.tool()(tool_method)

    def run(self, transport: str = "stdio"):
        """启动 MCP 服务器"""
        self.register_all_tools()
        self.server.run(transport=transport)
```

---

## 2.3 使用方法

### **模式一：作为 MCP 客户端（连接到外部工具）**

#### **1. 配置 MCP 服务器**

```json
// config/mcp.json
{
  "mcpServers": {
    "filesystem": {
      "type": "stdio",
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "/path/to/allowed/directory"
      ]
    },
    "github": {
      "type": "stdio",
      "command": "npx",
      "args": ["-y", "@modelcontextprotocol/server-github"]
    },
    "postgres": {
      "type": "stdio",
      "command": "uvx",
      "args": ["mcp-server-postgres", "postgresql://localhost/mydb"]
    },
    "custom_sse": {
      "type": "sse",
      "url": "http://localhost:3000/sse"
    }
  }
}
```

#### **2. 使用 MCPAgent**

```bash
# 方式 1：STDIO 连接
python run_mcp.py --connection stdio

# 方式 2：SSE 连接
python run_mcp.py --connection sse --server-url http://localhost:8000/sse

# 方式 3：交互模式
python run_mcp.py --interactive
```

**示例对话：**

```
MCP Agent Interactive Mode

👤 Enter your request: 列出当前目录的文件
🤖 Agent: [调用 filesystem MCP 工具]
    ✅ file1.txt
    ✅ file2.py
    ✅ README.md

👤 Enter your request: 读取 file1.txt 的内容
🤖 Agent: [调用 filesystem read 工具]
    ✅ 文件内容: ...

👤 Enter your request: 在 GitHub 上创建一个 issue
🤖 Agent: [调用 github MCP 工具]
    ✅ Issue created: #123
```

---

#### **3. 集成模式（Manus 中使用 MCP）**

```python
# Manus Agent 自动初始化 MCP 连接
agent = await Manus.create()

# 自动加载 config/mcp.json 中配置的服务器
# Manus 的工具集合 = 内置工具 + MCP 工具
```

**配置启用：**

```toml
# config/config.toml
[mcp]
server_reference = "app.mcp.server"  # MCP 服务器模块
```

**可用工具会自动包含：**

```
内置工具：
- PythonExecute
- BrowserUseTool
- StrReplaceEditor
- AskHuman
- Terminate

+ MCP 工具：
- filesystem (来自 MCP server)
- github (来自 MCP server)
- postgres (来自 MCP server)
- ... (任何配置的 MCP 工具)
```

---

### **模式二：作为 MCP 服务器（暴露工具给其他客户端）**

#### **1. 启动 OpenManus MCP 服务器**

```bash
python run_mcp_server.py
```

或

```bash
python -m app.mcp.server
```

#### **2. 在其他 MCP 客户端中使用**

**Claude Desktop 配置示例：**

```json
// claude_desktop_config.json
{
  "mcpServers": {
    "openmanus": {
      "command": "python",
      "args": ["-m", "app.mcp.server", "--transport", "stdio"]
    }
  }
}
```

**现在 Claude Desktop 可以使用 OpenManus 的工具了：**

- bash (执行 shell 命令)
- browser (浏览器自动化)
- editor (文件编辑)
- terminate (结束任务)

---

## 2.4 实际案例

### **案例 1：文件系统操作**

```
用户：读取项目目录下所有 Python 文件的内容

MCPAgent 执行流程：
┌─────────────────────────────────────┐
│ 1. Think: 需要列出文件               │
└──────────────┬──────────────────────┘
               ▼
┌─────────────────────────────────────┐
│ 2. Act: 调用 filesystem.list_files  │
│    Arguments: {path: "./"}          │
└──────────────┬──────────────────────┘
               ▼
┌─────────────────────────────────────┐
│ 3. Observation: [file1.py, ...]    │
└──────────────┬──────────────────────┘
               ▼
┌─────────────────────────────────────┐
│ 4. Think: 需要读取每个文件           │
└──────────────┬──────────────────────┘
               ▼
┌─────────────────────────────────────┐
│ 5. Act: 多次调用 filesystem.read    │
│    - file1.py                       │
│    - file2.py                       │
│    - ...                            │
└──────────────┬──────────────────────┘
               ▼
           ✅ 返回汇总结果
```

---

### **案例 2：GitHub 集成**

```
用户：在我的项目中创建一个新的 feature 分支并提交代码

MCPAgent + GitHub MCP Server：
┌─────────────────────────────────────┐
│ 1. 调用 github.create_branch        │
│    → 创建 feature/new-feature       │
└──────────────┬──────────────────────┘
               ▼
┌─────────────────────────────────────┐
│ 2. 调用 filesystem.write            │
│    → 修改代码文件                    │
└──────────────┬──────────────────────┘
               ▼
┌─────────────────────────────────────┐
│ 3. 调用 github.commit               │
│    → 提交更改                        │
└──────────────┬──────────────────────┘
               ▼
┌─────────────────────────────────────┐
│ 4. 调用 github.create_pull_request  │
│    → 创建 PR                        │
└──────────────┬──────────────────────┘
               ▼
           ✅ PR 链接
```

---

### **案例 3：数据库查询**

```
用户：查询数据库中最近一周的用户注册数据

MCPAgent + Postgres MCP Server：
┌─────────────────────────────────────┐
│ 1. Think: 需要构建 SQL 查询          │
└──────────────┬──────────────────────┘
               ▼
┌─────────────────────────────────────┐
│ 2. Act: 调用 postgres.query         │
│    SQL: SELECT * FROM users         │
│         WHERE created_at >= NOW()   │
│         - INTERVAL '7 days'         │
└──────────────┬──────────────────────┘
               ▼
┌─────────────────────────────────────┐
│ 3. Observation: [用户数据...]        │
└──────────────┬──────────────────────┘
               ▼
┌─────────────────────────────────────┐
│ 4. Think: 需要统计分析               │
└──────────────┬──────────────────────┘
               ▼
┌─────────────────────────────────────┐
│ 5. Act: 使用内置 Python 工具分析    │
└──────────────┬──────────────────────┘
               ▼
           ✅ 统计结果和图表
```

---

# 3. 对比总结

## 3.1 多 Agent 编排 vs MCP 模式

| 维度           | 多 Agent 编排        | MCP 模式             |
| -------------- | -------------------- | -------------------- |
| **目的**       | 任务分解与协作       | 工具扩展与集成       |
| **核心概念**   | 多个 Agent 分工合作  | 通过协议连接外部工具 |
| **适用场景**   | 复杂任务需要专业能力 | 需要特定领域工具     |
| **扩展方式**   | 添加新的 Agent 类    | 连接 MCP 服务器      |
| **配置复杂度** | 低（配置文件）       | 中（需要配置服务器） |
| **灵活性**     | 中（需要编写 Agent） | 高（任何 MCP 工具）  |

---

## 3.2 使用场景建议

### **选择多 Agent 编排，当：**

- ✅ 任务明确需要不同专业能力（如数据分析 + 网页操作）
- ✅ 需要内部协作和状态共享
- ✅ 任务可以明确分解为子任务
- ✅ 想要更好的控制和可预测性

**示例任务：**

- 数据分析 + 可视化
- 网页爬取 + 数据处理
- 代码生成 + 测试

---

### **选择 MCP 模式，当：**

- ✅ 需要访问外部系统（GitHub、数据库、文件系统等）
- ✅ 想要使用标准化的工具生态
- ✅ 需要动态添加/移除工具
- ✅ 多个 AI 应用共享工具

**示例任务：**

- 操作 GitHub 仓库
- 查询数据库
- 访问云服务 API
- 使用第三方工具

---

### **组合使用，当：**

- 🚀 复杂任务需要专业 Agent + 外部工具
- 🚀 例如：DataAnalysis Agent + Postgres MCP Server
- 🚀 实现最大化的能力和灵活性

---

## 3.3 架构对比图

### **多 Agent 编排架构**

```
用户请求
   ↓
Planning Flow (编排器)
   ├─→ Manus Agent (通用任务)
   │    ├─ PythonExecute
   │    ├─ BrowserUseTool
   │    └─ StrReplaceEditor
   │
   └─→ DataAnalysis Agent (数据分析)
        ├─ PythonExecute
        ├─ Pandas
        └─ Visualization

特点：内部编排，预定义 Agent
```

---

### **MCP 模式架构**

```
用户请求
   ↓
MCPAgent (单一 Agent)
   ├─→ MCP Server 1 (文件系统)
   │    ├─ read_file
   │    ├─ write_file
   │    └─ list_directory
   │
   ├─→ MCP Server 2 (GitHub)
   │    ├─ create_issue
   │    ├─ create_pr
   │    └─ commit
   │
   └─→ MCP Server N (自定义)
        └─ custom_tools

特点：外部扩展，动态工具
```

---

## 3.4 最佳实践

### **多 Agent 编排最佳实践：**

1. **明确 Agent 职责**

   - 每个 Agent 应该有清晰的专业领域
   - 避免职责重叠

2. **合理的工具分配**

   - 根据 Agent 职责配置工具
   - DataAnalysis Agent 不需要 Browser 工具

3. **简化 Flow 逻辑**

   - 从简单的路由开始
   - 逐步增加复杂度

4. **状态管理**
   - 注意 Agent 间的数据传递
   - 使用共享 Memory 或明确的接口

---

### **MCP 模式最佳实践：**

1. **选择合适的传输方式**

   - STDIO：本地工具、简单场景
   - SSE：远程服务、多客户端

2. **工具命名规范**

   - 使用清晰的命名：`filesystem.read` 而不是 `read`
   - 避免命名冲突

3. **错误处理**

   - MCP 服务器可能断开
   - 实现重连机制

4. **性能考虑**
   - 减少不必要的工具列表刷新
   - 缓存工具元数据

---

## 4. 快速开始

### **多 Agent 编排：**

```bash
# 1. 配置
vim config/config.toml
# 设置 use_data_analysis_agent = true

# 2. 安装依赖（如果需要数据分析）
# 参考 app/tool/chart_visualization/README.md

# 3. 运行
python run_flow.py

# 4. 输入任务
Enter your prompt: 分析 data.csv 并生成图表
```

---

### **MCP 模式：**

```bash
# 1. 配置 MCP 服务器
vim config/mcp.json
# 添加你需要的 MCP 服务器

# 2. 运行 MCP Agent
python run_mcp.py --connection stdio

# 3. 或者集成模式（自动）
python main.py
# Manus 会自动加载 MCP 工具

# 4. 作为 MCP 服务器
python run_mcp_server.py
```

---

## 5. 扩展开发

### **添加新的 Agent：**

```python
# 1. 创建新 Agent 类
from app.agent.toolcall import ToolCallAgent

class MyCustomAgent(ToolCallAgent):
    name: str = "my_agent"
    description: str = "专门做某某任务"

    available_tools: ToolCollection = ToolCollection(
        Tool1(),
        Tool2(),
    )

# 2. 在 run_flow.py 中注册
agents["my_agent"] = MyCustomAgent()
```

---

### **创建新的 MCP 服务器：**

```python
from mcp.server.fastmcp import FastMCP

mcp = FastMCP("my-server")

@mcp.tool()
async def my_custom_tool(param: str) -> str:
    """我的自定义工具"""
    return f"处理: {param}"

if __name__ == "__main__":
    mcp.run()
```

---

## 6. 故障排查

### **多 Agent 问题：**

**Q: Agent 选择不正确？**

```
A: 检查 PlanningFlow 的任务分析逻辑
   可能需要调整 Agent 能力描述
```

**Q: Agent 间数据传递失败？**

```
A: 确保使用正确的数据格式
   检查 Memory 状态管理
```

---

### **MCP 问题：**

**Q: MCP 服务器连接失败？**

```
A: 1. 检查 config/mcp.json 配置
   2. 确保 MCP 服务器进程在运行
   3. 检查防火墙设置（SSE 模式）
```

**Q: 工具调用失败？**

```
A: 1. 检查工具参数格式
   2. 查看 MCP 服务器日志
   3. 验证权限设置
```

**Q: 动态工具更新不及时？**

```
A: 调整 _refresh_tools_interval 参数
   或手动调用 _refresh_tools()
```

---

## 7. 未来展望

### **多 Agent 编排：**

- [ ] Sequential Flow（顺序执行）
- [ ] Parallel Flow（并行执行）
- [ ] Router Flow（智能路由）
- [ ] Hierarchical Flow（层次化）

### **MCP 模式：**

- [ ] 更多预配置的 MCP 服务器
- [ ] MCP Server 市场/生态
- [ ] 自动发现和推荐工具
- [ ] 工具组合和链式调用

---

## 📚 参考资源

- [MCP 官方文档](https://modelcontextprotocol.io/)
- [MCP GitHub](https://github.com/modelcontextprotocol)
- [OpenManus README](../README.md)
- [Architecture Overview](./ARCHITECTURE.md)

---

## 💡 总结

**多 Agent 编排**和 **MCP 模式**是 OpenManus 的两大高级特性：

- 🎯 **多 Agent 编排**：内部协作，任务分解
- 🔌 **MCP 模式**：外部扩展，工具生态

两者可以**独立使用**，也可以**组合使用**，为复杂任务提供强大而灵活的解决方案！

选择最适合你任务的模式，或者组合使用它们，发挥最大威力！🚀
