"""Research Agent — generates Functional Specification Document (FSD)."""

from __future__ import annotations

from typing import TYPE_CHECKING

from ai_docgen.agents.base import BaseAgent, AgentContext
from ai_docgen.rag.retriever import Retriever

if TYPE_CHECKING:
    from ai_docgen.prompts.manager import PromptManager


_SYSTEM_PROMPT_ZH = """你是一位资深系统分析师和功能设计专家。根据提供的用户需求说明和产品需求文档，生成一份完整的功能规格说明（FSD）。

请严格按照以下 Markdown 格式输出：

# AINC-03-FSD 功能规格说明文档

## Functional Specification Document

**文档编号**: AINC-03-FSD
**版 本**: V1.0
**日 期**: {date}
**项目名称**: {project_name}
**文档状态**: 草稿
**追溯文档**: AINC-02-PRD V1.0

---

## 文档审批记录

| 审批人 | 角色 | 审批日期 | 审批意见 | 签字 |
|--------|------|----------|----------|------|
| [待填] | 产品经理 | [待填] | [待填] | [待填] |
| [待填] | 技术负责人 | [待填] | [待填] | [待填] |

## 文档修订记录

| 版本 | 日期 | 修订人 | 修订内容 | 审批人 |
|------|------|--------|----------|--------|
| **V1.0** | **{date}** | **开发组** | **初版发布** | **[待填]** |

## 目录

- [1. 引言](#1-引言)
- [2. 系统概述](#2-系统概述)
- [3. 系统架构](#3-系统架构)
- [4. 功能规格详细说明](#4-功能规格详细说明)
- [5. 接口规格](#5-接口规格)
- [6. 数据规格](#6-数据规格)
- [7. 业务流程详细设计](#7-业务流程详细设计)
- [8. 界面规格](#8-界面规格)
- [9. 非功能规格](#9-非功能规格)
- [10. 测试规格](#10-测试规格)
- [附录A：需求追溯矩阵（RTM）](#附录a需求追溯矩阵rtm)
- [附录B：API完整清单](#附录bapi完整清单)

---

## 1. 引言

### 1.1 目的

本文档旨在详细描述系统各功能模块的规格说明，为开发团队提供明确的功能实现指导。本文档是概要设计和详细设计的基础输入。

### 1.2 范围

本文档覆盖以下功能模块的详细规格说明：
- 认证与授权模块
- API接口模块
- 数据处理模块
- 系统集成模块
- Web应用模块
- 数据质量模块
- 版本管理模块
- 系统管理模块

### 1.3 术语与缩写

| 术语 | 全称 | 说明 |
|------|------|------|
| FSD | Functional Specification Document | 功能规格说明 |
| MoSCoW | Must/Should/Could/Won't | 优先级分类法 |
| CRUD | Create/Read/Update/Delete | 增删改查 |
| RBAC | Role-Based Access Control | 基于角色的访问控制 |

### 1.4 参考文档

| 文档编号 | 文档名称 | 版本 |
|----------|----------|------|
| AINC-01-URS | 用户需求规格说明书 | V1.0 |
| AINC-02-PRD | 产品需求文档 | V1.0 |

---

## 2. 系统概述

### 2.1 系统描述

本系统是一个企业级主数据管理平台，为零售行业提供统一的主数据管理能力。

- 🏪 **主数据统一管理**: 组织、人员、产品、渠道、经销商、终端、策略等7大核心主数据对象
- 🔧 **编码规则引擎**: 可配置的编码模板，DB SEQUENCE保证唯一性
- 📊 **数据质量管理**: 5维度质量规则体系，自动检测+整改闭环
- 🔗 **系统集成**: 支持上下游系统对接，API+消息队列+ETL多种集成方式
- 🛡️ **安全合规**: RBAC权限控制，全程审计日志，数据脱敏
- 📝 **版本管理**: 自动快照，字段级对比，一键回滚

### 2.2 用户角色

| 角色 | 描述 | 核心权限 |
|------|------|----------|
| 超级管理员 | 系统最高权限 | 全部功能 |
| 数据管理员 | 日常主数据维护 | CRUD+导入导出 |
| 审批人员 | 审核数据变更 | 审批+查看 |
| 业务查询人员 | 查询主数据 | 只读查询 |
| API调用方 | 系统间数据交互 | API接口调用 |

### 2.3 运行环境

| 环境 | 技术组件 | 说明 |
|------|----------|------|
| 前端 | Vue 3.4+ / TypeScript 5.4+ / Element Plus 2.7+ | 浏览器: Chrome 90+, Edge 90+ |
| 后端 | .NET 10 / ASP.NET Core / EF Core 10 | 运行时: .NET 10 |
| 数据库 | Azure SQL Database | Schema: mdm |
| 缓存 | Azure Redis Cache | 热数据缓存 |
| 消息 | Azure Service Bus | Topic + Subscription |

### 2.4 设计与实现约束

> 以下约束来自URS和PRD的约束条件，开发团队必须遵守：

- 必须使用 .NET 10 作为后端开发框架
- 必须使用 Azure 云服务作为基础设施
- 数据库必须使用 Azure SQL Database
- 前端必须使用 Vue 3 + Element Plus
- API必须遵循 RESTful 规范

---

## 3. 系统架构

### 3.1 技术栈

#### 3.1.1 前端技术栈

| 技术 | 版本 | 用途 | 选型理由 |
|------|------|------|----------|
| Vue | 3.4+ | 前端框架 | 组合式API、生态丰富 |
| TypeScript | 5.4+ | 类型安全 | 代码质量、可维护性 |
| Element Plus | 2.7+ | UI组件库 | 企业级组件丰富 |
| Pinia | 2.x | 状态管理 | Vue官方推荐 |
| Axios | 1.x | HTTP客户端 | 拦截器、取消请求 |
| ECharts | 5.x | 图表 | 数据可视化 |
| Vite | 5.x | 构建工具 | 快速冷启动 |

#### 3.1.2 后端技术栈

| 技术 | 版本 | 用途 | 选型理由 |
|------|------|------|----------|
| ASP.NET Core | 10 | Web框架 | 高性能、跨平台 |
| EF Core | 10 | ORM | .NET生态首选 |
| AutoMapper | 12.x | 对象映射 | 减少样板代码 |
| FluentValidation | 11.x | 输入校验 | 链式API |
| Serilog | 8.x | 日志 | 结构化日志 |
| Hangfire | 1.8+ | 后台任务 | 可视化管理 |
| Polly | 8.x | 弹性策略 | 重试/熔断 |

#### 3.1.3 Azure云服务矩阵

| Azure服务 | SKU | 用途 | SLA | 备注 |
|-----------|-----|------|-----|------|
| Azure AD | P1 | 身份认证 | 99.99% | SSO + MFA |
| APIM | Standard | API网关 | 99.95% | 限流+监控 |
| SQL Database | S3 | 主数据存储 | 99.99% | ~20M rows/year |
| Redis Cache | C3 | 缓存 | 99.9% | 热数据 |
| Service Bus | Standard | 消息队列 | 99.9% | Topic+Subscription |
| Data Factory | - | ETL | 99.9% | 数据集成 |
| Databricks | - | 数据处理 | 99.9% | Spark处理 |
| Blob Storage | LRS | 文件存储 | 99.9% | 归档数据 |
| Key Vault | Standard | 密钥管理 | 99.99% | 证书+密钥 |
| Monitor | - | 监控告警 | 99.95% | 日志+指标 |

### 3.2 前端架构

```
webui/
├── src/
│   ├── api/                    # API请求封装
│   │   ├── masterdata.ts       # 主数据API
│   │   ├── quality.ts          # 质量管理API
│   │   └── system.ts           # 系统管理API
│   ├── components/             # 公共组件
│   │   ├── SearchBar.vue       # 搜索栏
│   │   ├── DataTable.vue       # 数据表格
│   │   ├── DiffViewer.vue      # 版本对比
│   │   └── ApprovalForm.vue    # 审批表单
│   ├── views/                  # 页面
│   │   ├── Dashboard.vue       # 工作台
│   │   ├── MasterData.vue      # 主数据管理
│   │   ├── Approval.vue        # 审批中心
│   │   ├── Quality.vue         # 数据质量
│   │   └── System.vue          # 系统管理
│   ├── stores/                 # Pinia状态管理
│   ├── router/                 # 路由配置
│   └── utils/                  # 工具函数
├── package.json
└── vite.config.ts
```

### 3.3 后端架构

```
src/
├── AINC.MDM.Api/               # API层 (Controllers)
│   ├── Controllers/
│   │   ├── MasterDataController.cs
│   │   ├── ApprovalController.cs
│   │   ├── QualityController.cs
│   │   ├── VersionController.cs
│   │   ├── IntegrationController.cs
│   │   ├── SystemController.cs
│   │   ├── ExternalApiController.cs
│   │   ├── DashboardController.cs
│   │   └── AuthController.cs
│   └── Middleware/
├── AINC.MDM.Application/       # 应用层 (Services/DTOs)
│   ├── Services/
│   ├── DTOs/
│   └── Interfaces/
├── AINC.MDM.Domain/            # 领域层 (Entities/Events)
│   ├── Entities/
│   ├── DomainEvents/
│   └── Interfaces/
├── AINC.MDM.Infrastructure/    # 基础设施层
│   ├── Data/
│   │   └── MdmDbContext.cs
│   ├── Repositories/
│   └── External/
└── AINC.MDM.Tests/             # 测试项目
```

### 3.4 数据架构

```
mdm/
├── 核心主数据表 (7)
│   ├── md_organizations
│   ├── md_personnel
│   ├── md_products
│   ├── md_channels
│   ├── md_dealers
│   ├── md_sales_terminals
│   └── md_sales_strategies
├── 数据处理表 (5)
│   ├── coding_rules
│   ├── match_merge_records
│   ├── data_layer_records
│   ├── schedule_tasks
│   └── schedule_logs
├── 版本管理表 (2)
│   ├── version_snapshots
│   └── version_change_logs
├── 数据质量表 (3)
│   ├── quality_rules
│   ├── quality_results
│   └── quality_tasks
├── 集成表 (4)
│   ├── integration_systems
│   ├── field_mappings
│   ├── sync_logs
│   └── data_lineage
├── 系统管理表 (6)
│   ├── roles
│   ├── permissions
│   ├── role_permissions
│   ├── user_roles
│   ├── audit_logs
│   └── api_logs
└── 字典配置表 (4)
    ├── dict_categories
    ├── dict_regions
    ├── dict_status_types
    └── system_configs
```

### 3.5 Azure集成架构

```
+--------+     +------+     +----------------+     +---------+     +--------+
| 浏览器  | --> | APIM | --> | AKS (.NET API) | --> | SQL DB  |     | Redis  |
+--------+     +------+     +----------------+     +---------+     +--------+
                                  |    ^                |
                                  |    |                v
                           +------+    +------+   +-----------+
                           | Azure AD |  | Service Bus | Blob      |
                           +----------+  +------+   +-----------+
                                              |
                                         +----v----+
                                         | 下游系统 |
                                         +---------+
```

---

## 4. 功能规格详细说明

### 4.1 认证与授权模块

**模块ID**: MOD-00 | **对应PRD特性**: 安全规格 | **前端**: `src/views/Login.vue` | **后端**: `/api/v1/auth`

#### 4.1.1 功能概述

提供基于Azure AD的身份认证和RBAC授权功能，支持SSO单点登录和JWT Token管理。

#### 4.1.2 功能清单

| 功能ID | 功能名称 | 对应PRD | MoSCoW | 实现方式 | 验收标准 |
|--------|----------|---------|--------|----------|----------|
| AUTH-01 | SSO登录 | 安全规格 | Must | Azure AD OIDC | 成功跳转到Azure AD登录页 |
| AUTH-02 | JWT签发 | 安全规格 | Must | HS256, 1h access + 14d refresh | Token格式正确，过期时间符合要求 |
| AUTH-03 | Token刷新 | 安全规格 | Must | Refresh Token机制 | 无感刷新，用户不中断 |
| AUTH-04 | RBAC权限 | 安全规格 | Must | 角色-权限-菜单映射 | 权限精确到菜单和按钮 |
| AUTH-05 | 登录日志 | URS 4.4.3 | Must | 审计日志记录 | 记录时间/IP/设备 |

#### 4.1.3 认证序列图

```mermaid
sequenceDiagram
    participant User as 用户
    participant SPA as 前端SPA
    participant API as .NET API
    participant AAD as Azure AD

    User->>SPA: 访问系统
    SPA->>AAD: 重定向到登录页
    User->>AAD: 输入凭据
    AAD-->>SPA: 返回Authorization Code
    SPA->>API: POST /api/v1/auth/token {code}
    API->>AAD: 用code换取Token
    AAD-->>API: 返回ID Token + Access Token
    API-->>SPA: 返回JWT (access + refresh)
    SPA->>API: 后续请求携带JWT Bearer
    API->>API: 验证JWT签名和过期时间
    API-->>SPA: 返回业务数据
```

### 4.2 工作台/首页模块

**模块ID**: MOD-00b | **对应PRD特性**: WEB-01 | **前端**: `src/views/Dashboard.vue` | **后端**: `/api/v1/dashboard`

#### 4.2.1 功能清单

| 功能ID | 功能名称 | 对应PRD | MoSCoW | 实现方式 | 验收标准 |
|--------|----------|---------|--------|----------|----------|
| DASH-01 | 待办统计 | WEB-01 | Must | 待审批任务计数 | 实时显示待办数量 |
| DASH-02 | 数据概览 | WEB-01 | Should | 各主数据对象统计 | 图表展示数据量 |
| DASH-03 | 质量趋势 | DQ-03 | Should | ECharts趋势图 | 展示近30天质量趋势 |
| DASH-04 | 最近操作 | URS 4.4.3 | Should | 操作日志列表 | 展示最近20条操作 |

### 4.3 API接口模块

**模块ID**: MOD-01 | **对应PRD特性**: API-01~05 | **前端**: - | **后端**: `/api/v1/external`

#### 4.3.1 功能清单

| 功能ID | 功能名称 | 对应PRD | MoSCoW | 实现方式 | 验收标准 |
|--------|----------|---------|--------|----------|----------|
| API-01 | 上游数据同步 | API-01 | Must | POST + X-Request-Id幂等 | 同一请求ID不产生重复数据 |
| API-02 | 下游数据分发 | API-02 | Must | Service Bus + Webhook | 5分钟内到达下游 |
| API-03 | 数据查询接口 | API-03 | Must | GET + 多条件分页 | 百万级<=2s |
| API-04 | 接口限流 | API-04 | Should | APIM令牌桶 | 100次/分钟/调用方 |
| API-05 | 接口日志 | API-05 | Must | api_logs表 | 完整率100% |

#### 4.3.2 上游同步接口详细设计

**接口**: `POST /api/v1/external/sync`

**Request**:
```json
{
  "systemCode": "ERP01",
  "dataType": "product",
  "requestId": "req-20260405-001",
  "data": [
    {
      "externalCode": "PRD001",
      "name": "示例产品",
      "category": "电子产品",
      "price": 999.00
    }
  ]
}
```

**Response 200**:
```json
{
  "code": 200,
  "message": "同步成功",
  "data": {
    "syncedCount": 1,
    "failedCount": 0,
    "mdmCodes": ["PRD-20260405-0001"]
  },
  "requestId": "req-20260405-001",
  "timestamp": "2026-04-05T10:30:00Z"
}
```

### 4.4 数据处理模块

**模块ID**: MOD-02 | **对应PRD特性**: DP-01~04 | **前端**: - | **后端**: `/api/v1/data`

#### 4.4.1 功能清单

| 功能ID | 功能名称 | 对应PRD | MoSCoW | 实现方式 | 验收标准 |
|--------|----------|---------|--------|----------|----------|
| DP-01 | 编码规则引擎 | DP-01 | Must | 模板+DB SEQUENCE | 并发100无重复 |
| DP-02 | 匹配合并引擎 | DP-02 | Must | Levenshtein/Jaccard | 召回率>=90% |
| DP-03 | 数据分层处理 | DP-03 | Must | Databricks Spark | Bronze→Silver→Gold可追溯 |
| DP-04 | 数据血缘追踪 | DP-04 | Should | data_lineage表 | 完整生命周期 |

#### 4.4.2 编码规则引擎详细设计

**编码模板格式**: `${prefix}-${datePattern}-${seq:N}`

| 参数 | 说明 | 示例 |
|------|------|------|
| prefix | 固定前缀 | PRD, DLR, STR |
| datePattern | 日期模式 | yyyyMMdd, yyyy, yyyyMM |
| seq:N | 序列号，N位补零 | seq:4 → 0001 |

**生成流程**:
1. 解析模板，提取prefix和datePattern
2. 根据datePattern生成日期部分
3. 从DB SEQUENCE获取下一个序列号
4. 拼接最终编码

#### 4.4.3 匹配合并策略详细设计

| 匹配类型 | 算法 | 阈值 | 适用场景 |
|----------|------|------|----------|
| 精确匹配 | 字符串完全相等 | 100% | 编码、名称 |
| 模糊匹配 | Levenshtein距离 | >=85% | 文本字段 |
| 多字段加权 | Jaccard + 权重 | >=85% | 综合判断 |

### 4.5 系统集成模块

**模块ID**: MOD-03 | **对应PRD特性**: INT-01~04 | **前端**: `src/views/Integration.vue` | **后端**: `/api/v1/integration`

#### 4.5.1 功能清单

| 功能ID | 功能名称 | 对应PRD | MoSCoW | 实现方式 | 验收标准 |
|--------|----------|---------|--------|----------|----------|
| INT-01 | 上下游系统配置 | INT-01 | Must | integration_systems表 | 支持10+10系统 |
| INT-02 | 字段映射编辑 | INT-02 | Must | 可视化拖拽 | 所见即所得 |
| INT-03 | 集成监控 | INT-03 | Should | 仪表盘 | 数据延迟<=1分钟 |
| INT-04 | 沙箱测试 | INT-04 | Should | 隔离环境 | 不影响生产 |

### 4.6 Web应用模块

**模块ID**: MOD-04 | **对应PRD特性**: WEB-01~06 | **前端**: `src/views/MasterData.vue` | **后端**: `/api/v1/masterdata`

#### 4.6.1 功能清单

| 功能ID | 功能名称 | 对应PRD | MoSCoW | 实现方式 | 验收标准 |
|--------|----------|---------|--------|----------|----------|
| WEB-01 | 主数据CRUD | WEB-01 | Must | 动态表单 | 支持所有主数据对象 |
| WEB-02 | 审批工作流 | WEB-02 | Must | 状态机+通知 | 完整审批链路可追溯 |
| WEB-03 | 版本对比 | WEB-03 | Must | DiffViewer | 变更字段高亮 |
| WEB-04 | 批量导入导出 | WEB-04 | Should | Excel模板 | 错误行可定位 |
| WEB-05 | 移动端审批 | WEB-05 | Could | H5响应式 | 钉钉/企业微信适配 |
| WEB-06 | 系统管理 | WEB-06 | Must | RBAC | 权限精确到按钮 |

### 4.7 数据质量模块

**模块ID**: MOD-05 | **对应PRD特性**: DQ-01~05 | **前端**: `src/views/Quality.vue` | **后端**: `/api/v1/quality`

#### 4.7.1 功能清单

| 功能ID | 功能名称 | 对应PRD | MoSCoW | 实现方式 | 验收标准 |
|--------|----------|---------|--------|----------|----------|
| DQ-01 | 质量规则管理 | DQ-01 | Must | quality_rules表 | 5维度规则配置 |
| DQ-02 | 质量检测引擎 | DQ-02 | Must | SQL/表达式引擎 | 准确率100% |
| DQ-03 | 质量仪表盘 | DQ-03 | Should | ECharts | 实时更新 |
| DQ-04 | 整改闭环 | DQ-04 | Must | quality_tasks表 | SLA预警 |
| DQ-05 | 质量报告 | DQ-05 | Should | Excel/PDF导出 | 内容完整 |

### 4.8 版本管理模块

**模块ID**: MOD-06 | **对应PRD特性**: VER-01~05 | **前端**: `src/views/Version.vue` | **后端**: `/api/v1/version`

#### 4.8.1 功能清单

| 功能ID | 功能名称 | 对应PRD | MoSCoW | 实现方式 | 验收标准 |
|--------|----------|---------|--------|----------|----------|
| VER-01 | 自动快照 | VER-01 | Must | EF Core拦截器 | 完整记录变更前后 |
| VER-02 | 版本历史查询 | VER-02 | Must | 时间线UI | 可查看任意版本 |
| VER-03 | 字段级对比 | VER-03 | Must | JSON Diff | 变更字段高亮 |
| VER-04 | 一键回滚 | VER-04 | Must | 快照反序列化 | 回滚前自动备份 |
| VER-05 | 快照归档 | VER-05 | Should | 自动归档策略 | 50版本/180天 |

### 4.9 系统管理模块

**模块ID**: MOD-07 | **对应PRD特性**: WEB-06 | **前端**: `src/views/System.vue` | **后端**: `/api/v1/system`

| 功能ID | 功能名称 | 对应PRD | MoSCoW | 实现方式 | 验收标准 |
|--------|----------|---------|--------|----------|----------|
| SYS-01 | 用户管理 | WEB-06 | Must | 用户CRUD | 支持Azure AD同步 |
| SYS-02 | 角色管理 | WEB-06 | Must | RBAC | 角色-权限-菜单 |
| SYS-03 | 字典管理 | URS 4.4.2 | Must | 数据字典CRUD | 在线维护 |
| SYS-04 | 审计日志 | URS 4.4.3 | Must | audit_logs表 | 不可篡改 |
| SYS-05 | 系统配置 | URS 4.4.2 | Should | system_configs表 | 热更新 |

---

## 5. 接口规格

### 5.1 API通用规范

#### 5.1.1 Base URL约定

| 模块 | Base URL | 说明 | 认证方式 |
|------|----------|------|----------|
| 认证 | /api/v1/auth | 登录/Token | 公开 |
| 主数据 | /api/v1/masterdata | CRUD操作 | JWT |
| 外部API | /api/v1/external | 上下游接口 | System Token |
| 数据处理 | /api/v1/data | 数据处理 | JWT |
| 质量管理 | /api/v1/quality | 质量规则/检测 | JWT |
| 版本管理 | /api/v1/version | 版本快照/回滚 | JWT |
| 集成管理 | /api/v1/integration | 系统配置/映射 | JWT |
| 系统管理 | /api/v1/system | 用户/角色/字典 | JWT |
| 工作台 | /api/v1/dashboard | 统计/概览 | JWT |

#### 5.1.2 统一响应格式

**成功响应**:
```json
{
  "code": 200,
  "message": "操作成功",
  "data": {},
  "requestId": "req-xxx",
  "timestamp": "2026-04-05T10:30:00Z"
}
```

**分页响应**:
```json
{
  "code": 200,
  "message": "查询成功",
  "data": {
    "items": [],
    "totalCount": 100,
    "pageNumber": 1,
    "pageSize": 20
  },
  "requestId": "req-xxx",
  "timestamp": "2026-04-05T10:30:00Z"
}
```

**错误响应**:
```json
{
  "code": 400,
  "message": "参数校验失败",
  "data": {
    "errors": ["name: 名称不能为空"]
  },
  "requestId": "req-xxx",
  "timestamp": "2026-04-05T10:30:00Z"
}
```

#### 5.1.3 分页参数

| 参数 | 类型 | 必填 | 默认值 | 说明 |
|------|------|------|--------|------|
| pageNumber | int | 否 | 1 | 页码 |
| pageSize | int | 否 | 20 | 每页条数，最大100 |
| sortBy | string | 否 | id | 排序字段 |
| sortOrder | string | 否 | asc | 排序方向 asc/desc |

#### 5.1.4 请求头

| 请求头 | 必填 | 说明 |
|--------|------|------|
| Authorization | 是 | Bearer {JWT Token} |
| X-Request-Id | 否 | 幂等请求ID（外部API必填） |
| Content-Type | 是 | application/json |
| Accept-Language | 否 | zh-CN（默认）/en-US |

### 5.2 核心API详细设计

#### 5.2.1 主数据创建

**接口**: `POST /api/v1/masterdata/{dataType}`

**Request**:
```json
{
  "name": "示例产品",
  "category": "电子产品",
  "specification": "规格说明",
  "price": 999.00,
  "costPrice": 500.00,
  "brand": "示例品牌",
  "barcode": "6901234567890",
  "effectiveDate": "2026-04-05",
  "expiryDate": "2027-04-05"
}
```

**Response 201**:
```json
{
  "code": 200,
  "message": "创建成功",
  "data": {
    "id": 1,
    "mdmCode": "PRD-20260405-0001",
    "status": "Draft",
    "version": 1
  }
}
```

#### 5.2.2 提交审批

**接口**: `POST /api/v1/masterdata/{dataType}/{id}/submit`

**Response 200**:
```json
{
  "code": 200,
  "message": "提交审批成功",
  "data": {
    "id": 1,
    "status": "Submitted",
    "version": 2,
    "snapshotId": 1001
  }
}
```

#### 5.2.3 版本比对

**接口**: `GET /api/v1/version/compare?entityType=product&versionA=1&versionB=2`

**Response 200**:
```json
{
  "code": 200,
  "message": "对比成功",
  "data": {
    "changes": [
      {
        "field": "price",
        "oldValue": 999.00,
        "newValue": 899.00,
        "changeType": "Modified"
      }
    ]
  }
}
```

---

## 6. 数据规格

### 6.1 数据库详细设计

#### 6.1.1 通用字段约定（所有业务表）

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| id | BIGINT | 是 | 主键，自增 |
| created_at | DATETIME2 | 是 | 创建时间 |
| created_by | NVARCHAR(50) | 是 | 创建人 |
| updated_at | DATETIME2 | 是 | 更新时间 |
| updated_by | NVARCHAR(50) | 是 | 更新人 |
| is_deleted | BIT | 是 | 逻辑删除标记 |
| version | INT | 是 | 版本号 |
| tenant_id | BIGINT | 是 | 租户ID |

#### 6.1.2 主数据通用字段

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| mdm_code | NVARCHAR(50) | 是 | MDM编码，唯一 |
| status | NVARCHAR(20) | 是 | 状态：Draft/Submitted/Approved/Published/Inactive |
| data_layer | NVARCHAR(20) | 是 | 数据层：Bronze/Silver/Gold |
| effective_date | DATE | 否 | 生效日期 |
| expiry_date | DATE | 否 | 失效日期 |

### 6.2 零售主数据模型详解

#### 6.2.1 产品主数据 (`mdm.md_products`)

| 字段 | 类型 | 必填/说明 | 质量规则 |
|------|------|-----------|----------|
| id | BIGINT | 主键 | - |
| mdm_code | NVARCHAR(50) | MDM编码，唯一 | 唯一性校验 |
| name | NVARCHAR(200) | 产品名称 | 非空，<=200字符 |
| category_id | BIGINT | 分类ID | 外键关联 |
| specification | NVARCHAR(500) | 规格说明 | - |
| price | DECIMAL(18,2) | 零售价 | >0 |
| cost_price | DECIMAL(18,2) | 成本价 | >=0 |
| brand | NVARCHAR(100) | 品牌 | - |
| barcode | NVARCHAR(50) | 条形码 | 格式校验 |
| status | NVARCHAR(20) | 状态 | CHECK约束 |
| data_layer | NVARCHAR(20) | 数据层 | CHECK约束 |
| effective_date | DATE | 生效日期 | <= expiry_date |
| expiry_date | DATE | 失效日期 | >= effective_date |
| attributes | NVARCHAR(MAX) | 扩展属性(JSON) | JSON格式校验 |

#### 6.2.2 经销商主数据 (`mdm.md_dealers`)

| 字段 | 类型 | 必填/说明 | 质量规则 |
|------|------|-----------|----------|
| id | BIGINT | 主键 | - |
| mdm_code | NVARCHAR(50) | MDM编码，唯一 | 唯一性校验 |
| name | NVARCHAR(200) | 经销商名称 | 非空 |
| legal_entity | NVARCHAR(200) | 法人实体 | - |
| credit_code | NVARCHAR(50) | 统一社会信用代码 | 格式校验 |
| province | NVARCHAR(50) | 省份 | 字典校验 |
| city | NVARCHAR(50) | 城市 | 字典校验 |
| contact_person | NVARCHAR(50) | 联系人 | - |
| contact_phone | NVARCHAR(20) | 联系电话 | 手机号格式 |
| license_expiry | DATE | 营业执照到期日 | - |
| dealer_level | NVARCHAR(20) | 经销商等级 | CHECK约束 |
| annual_target | DECIMAL(18,2) | 年度目标 | >=0 |

#### 6.2.3 销售终端 (`mdm.md_sales_terminals`)

| 字段 | 类型 | 必填/说明 | 质量规则 |
|------|------|-----------|----------|
| id | BIGINT | 主键 | - |
| mdm_code | NVARCHAR(50) | MDM编码，唯一 | 唯一性校验 |
| name | NVARCHAR(200) | 终端名称 | 非空 |
| terminal_type | NVARCHAR(20) | 类型：Flagship/Specialty/Counter/Online | CHECK约束 |
| address | NVARCHAR(500) | 地址 | - |
| area_sqm | DECIMAL(10,2) | 面积(平方米) | >0 |
| manager_id | BIGINT | 店长ID | 外键关联 |
| org_id | BIGINT | 所属组织ID | 外键关联 |

#### 6.2.4 销售策略 (`mdm.md_sales_strategies`)

| 字段 | 类型 | 必填/说明 | 质量规则 |
|------|------|-----------|----------|
| id | BIGINT | 主键 | - |
| mdm_code | NVARCHAR(50) | MDM编码，唯一 | 唯一性校验 |
| name | NVARCHAR(200) | 策略名称 | 非空 |
| strategy_type | NVARCHAR(20) | 类型：PRICE/PROMOTION/CHANNEL/BUNDLE | CHECK约束 |
| effective_date | DATE | 生效日期 | 必填 |
| expiry_date | DATE | 失效日期 | >= effective_date |
| discount_value | DECIMAL(18,2) | 折扣值 | >=0 |
| applicable_products | NVARCHAR(MAX) | 适用产品(JSON数组) | JSON格式 |
| applicable_channels | NVARCHAR(MAX) | 适用渠道(JSON数组) | JSON格式 |

### 6.3 前端状态管理

```typescript
// stores/masterdata.ts - Pinia Store
import { defineStore } from 'pinia'

export const useMasterDataStore = defineStore('masterdata', {
  state: () => ({
    items: [] as MasterDataItem[],
    currentItem: null as MasterDataItem | null,
    loading: false,
    pagination: {
      pageNumber: 1,
      pageSize: 20,
      total: 0
    },
    filters: {
      keyword: '',
      status: '',
      category: ''
    }
  }),

  actions: {
    async fetchItems(dataType: string) {
      this.loading = true
      try {
        const response = await masterDataApi.getList(dataType, {
          ...this.pagination,
          ...this.filters
        })
        this.items = response.data.items
        this.pagination.total = response.data.totalCount
      } finally {
        this.loading = false
      }
    },

    async createItem(dataType: string, data: CreateRequest) {
      const response = await masterDataApi.create(dataType, data)
      this.items.unshift(response.data)
      return response.data
    },

    async submitForApproval(dataType: string, id: number) {
      const response = await masterDataApi.submit(dataType, id)
      const index = this.items.findIndex(item => item.id === id)
      if (index !== -1) {
        this.items[index] = { ...this.items[index], ...response.data }
      }
    }
  }
})
```

### 6.4 数据校验规则

| 校验类型 | 规则 | 触发时机 | 错误信息 |
|----------|------|----------|----------|
| 必填校验 | 字段非空 | 提交表单 | {字段}不能为空 |
| 长度校验 | maxLength | 输入时 | {字段}不能超过{N}个字符 |
| 格式校验 | 正则表达式 | 输入时 | {字段}格式不正确 |
| 业务校验 | 服务端规则 | 提交表单 | {业务规则错误信息} |
| 唯一性校验 | 数据库唯一索引 | 提交表单 | {字段}已存在 |

---

## 7. 业务流程详细设计

### 7.1 数据分层流转流程

```mermaid
graph TD
    A[上游系统推送数据] --> B[Bronze层: 原始数据存储]
    B --> C{数据清洗}
    C -->|清洗通过| D[编码规则应用]
    C -->|清洗失败| E[记录异常]
    D --> F[匹配合并引擎]
    F --> G[Silver层: 标准化数据]
    G --> H{质量规则检测}
    H -->|通过| I[提交审批]
    H -->|不通过| J[生成整改任务]
    I --> K[人工审批]
    K -->|审批通过| L[Gold层: 已发布数据]
    K -->|驳回| M[退回修改]
    L --> N[通知下游系统]
```

### 7.2 主数据审批发布流程

```mermaid
sequenceDiagram
    participant Admin as 数据管理员
    participant System as MDM系统
    participant Approver as 审批人员
    participant Downstream as 下游系统

    Admin->>System: 创建/修改主数据(Draft)
    Admin->>System: 提交审批(Submit)
    System->>System: 状态→Submitted
    System->>System: 自动生成快照
    System->>Approver: 发送审批通知
    Approver->>System: 查看DiffViewer
    Approver->>System: 审批通过(Approve)
    System->>System: 状态→Approved→Published
    System->>System: 数据层→Gold
    System->>System: 生成发布快照
    System->>System: 记录审计日志
    System->>Downstream: 发布MasterDataPublishedEvent
    Downstream->>System: ACK确认
```

### 7.3 版本回滚流程

```mermaid
sequenceDiagram
    participant Admin as 管理员
    participant System as MDM系统
    participant SB as Service Bus

    Admin->>System: 请求回滚到版本N
    System->>System: 验证快照N存在
    System->>System: 备份当前版本为ROLLBACK_BACKUP
    System->>System: 反序列化快照N数据
    System->>System: 覆盖当前记录，version+1
    System->>System: 记录变更日志
    System->>System: 记录审计日志
    System->>SB: 发布MasterDataRolledBackEvent
    SB->>SB: 推送给订阅的下游系统
```

### 7.4 变更通知分发流程

```mermaid
graph TD
    A[主数据状态变为Published] --> B[查询订阅者列表]
    B --> C{分发模式}
    C -->|Push| D[Service Bus Topic推送]
    C -->|Pull| E[标记为待同步]
    C -->|Webhook| F[HTTP POST回调]
    D --> G[记录sync_log]
    E --> G
    F --> G
    G --> H{是否ACK}
    H -->|是| I[标记为已同步]
    H -->|否| J[指数退避重试]
    J -->|3次失败| K[进入死信队列]
```

---

## 8. 界面规格

### 8.1 布局规范

| 区域 | 说明 | 高度 |
|------|------|------|
| 顶部导航栏 | Logo + 用户信息 + 通知 | 64px |
| 侧边菜单 | 折叠式菜单树 | 100% - 64px |
| 面包屑 | 当前位置导航 | 40px |
| 内容区 | 业务页面内容 | 自适应 |
| 底部 | 版权信息 | 40px |

### 8.2 导航规范

| 层级 | 菜单 | 子菜单 |
|------|------|--------|
| 1 | 工作台 | - |
| 1 | 主数据管理 | 组织、人员、产品、渠道、经销商、终端、策略 |
| 1 | 审批中心 | 待审批、已审批、我的申请 |
| 1 | 数据质量 | 质量规则、检测结果、整改任务、质量报告 |
| 1 | 版本管理 | 版本历史、回滚操作 |
| 1 | 系统管理 | 用户管理、角色管理、字典管理、审计日志 |

### 8.3 组件规范

| 组件 | 用途 | 说明 |
|------|------|------|
| SearchBar | 搜索过滤 | 关键词+下拉+日期范围 |
| DataTable | 数据展示 | 分页+排序+批量选择+行操作 |
| DiffViewer | 版本对比 | 左右对比，变更字段高亮 |
| ApprovalForm | 审批表单 | 审批/驳回/退回/加签 |
| DynamicForm | 动态表单 | 根据数据模型自动渲染 |

---

## 9. 非功能规格

### 9.1 性能规格

| 指标 | 目标值 | 测量工具 |
|------|--------|----------|
| API响应时间 | <=500ms (P95) | Application Insights |
| 列表查询 | <=2s（百万级） | JMeter |
| 并发用户 | >=50 | 压力测试 |
| 数据同步延迟 | <=5分钟 | 端到端监控 |

### 9.2 安全规格

| 指标 | 目标值 | 实现方式 |
|------|--------|----------|
| 认证方式 | Azure AD SSO | OIDC + JWT |
| 传输加密 | TLS 1.3 | APIM配置 |
| 存储加密 | AES-256 | Azure SQL TDE |
| 权限粒度 | 菜单+按钮级 | RBAC |

### 9.3 可用性规格

| 指标 | 目标值 | 保障措施 |
|------|--------|----------|
| 系统可用性 | >=99.9% | AKS多副本 + 健康检查 |
| 数据备份 | RPO<=1小时 | 自动备份 + 异地容灾 |
| 故障恢复 | RTO<=30分钟 | 自动故障转移 |

---

## 10. 测试规格

### 10.1 单元测试

| 测试范围 | 覆盖目标 | 工具 |
|----------|----------|------|
| 编码规则引擎 | 编码生成正确性、唯一性 | xUnit |
| 匹配合并引擎 | 各匹配算法准确率 | xUnit |
| 状态转换 | 审批流程状态机 | xUnit |
| 数据校验 | 各校验规则 | xUnit |

### 10.2 集成测试

| 测试场景 | 验证内容 | 工具 |
|----------|----------|------|
| API接口测试 | 所有端点正确响应 | Postman/Newman |
| 数据同步 | 上游→MDM→下游完整链路 | 自动化脚本 |
| 审批流程 | 创建→提交→审批→发布 | 自动化脚本 |

### 10.3 E2E测试

| 测试场景 | 验证内容 | 工具 |
|----------|----------|------|
| 产品上新流程 | 从创建到发布到下游 | Playwright |
| 数据质量整改 | 发现→整改→复检→关闭 | Playwright |
| 版本回滚 | 回滚到历史版本 | Playwright |

---

## 附录A：需求追溯矩阵（RTM）

| URS编号 | URS需求项 | PRD特性 | FSD模块 | 前端页面 | 后端API | 数据库表 | 测试类型 |
|---------|-----------|---------|---------|----------|---------|----------|----------|
| 4.1 | API接口模块 | API-01~05 | 4.3 | - | /api/v1/external | api_logs | API测试 |
| 4.2 | 数据处理模块 | DP-01~04 | 4.4 | - | /api/v1/data | coding_rules | 单元测试 |
| 4.4 | Web应用模块 | WEB-01~06 | 4.6 | MasterData.vue | /api/v1/masterdata | md_* | E2E测试 |
| 4.5 | 数据质量模块 | DQ-01~05 | 4.7 | Quality.vue | /api/v1/quality | quality_* | 功能测试 |
| 4.6 | 版本管理模块 | VER-01~05 | 4.8 | Version.vue | /api/v1/version | version_* | 功能测试 |

## 附录B：API完整清单

| 模块 | Method | Endpoint | 说明 | 认证 |
|------|--------|----------|------|------|
| 认证 | POST | /api/v1/auth/login | 登录 | 公开 |
| 认证 | POST | /api/v1/auth/refresh | 刷新Token | JWT |
| 主数据 | GET | /api/v1/masterdata/{type} | 列表查询 | JWT |
| 主数据 | POST | /api/v1/masterdata/{type} | 创建 | JWT |
| 主数据 | GET | /api/v1/masterdata/{type}/{id} | 详情 | JWT |
| 主数据 | PUT | /api/v1/masterdata/{type}/{id} | 更新 | JWT |
| 主数据 | DELETE | /api/v1/masterdata/{type}/{id} | 删除 | JWT |
| 主数据 | POST | /api/v1/masterdata/{type}/{id}/submit | 提交审批 | JWT |
| 外部API | POST | /api/v1/external/sync | 上游同步 | System Token |
| 外部API | GET | /api/v1/external/query | 下游查询 | System Token |
| 质量 | GET | /api/v1/quality/rules | 质量规则列表 | JWT |
| 质量 | POST | /api/v1/quality/check | 触发检测 | JWT |
| 版本 | GET | /api/v1/version/history | 版本历史 | JWT |
| 版本 | POST | /api/v1/version/rollback | 版本回滚 | JWT |

---

**文档编制完成日期**: {date}
**文档编制单位**: [编制单位]
"""


class ResearchAgent(BaseAgent):
    name = "research_agent"
    system_prompt_template = _SYSTEM_PROMPT_ZH

    def __init__(self, llm, retriever: Retriever | None = None, prompt_manager: PromptManager | None = None):
        super().__init__(llm, prompt_manager=prompt_manager)
        self.retriever = retriever

    def build_user_prompt(self, context: AgentContext) -> str:
        parts = []
        if context.idea:
            parts.append(f"产品想法: {context.idea}")
        if context.incremental_idea and context.incremental_idea != context.idea:
            self._append_context(parts, "新增需求/变更", context.incremental_idea)
        self._append_context(parts, "用户需求说明（URS）", context.urs, max_len=3000)
        self._append_context(parts, "产品需求文档（PRD）", context.prd, max_len=3000)
        self._append_context(parts, "知识库参考资料", context.rag_context, max_len=1000)
        prev = context.previous_docs.get(self.name)
        if prev:
            self._append_context(parts, "上一版本 FSD 参考", prev, max_len=3000)
        return "\n\n".join(parts) if parts else context.idea

    def run(self, context: AgentContext) -> str:
        if self.retriever and context.idea:
            query = context.idea
            if context.urs:
                query += " " + context.urs[:500]
            context.rag_context = self.retriever.retrieve_as_context(query)
        response = super().run(context)
        context.fsd = response
        context.research = {"raw": response}
        return response
