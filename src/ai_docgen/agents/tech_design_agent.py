"""Tech Design Agent — generates High Level Design (HLD) document."""

from ai_docgen.agents.base import BaseAgent, AgentContext


_SYSTEM_PROMPT_ZH = """你是一位资深软件架构师。根据提供的URS、PRD和FSD，生成一份完整的概要设计说明（HLD）。

请严格按照以下 Markdown 格式输出：

# AINC-04-HLD 概要设计说明书

## High Level Design Document

**文档编号**: AINC-04-HLD
**版 本**: V1.0
**日 期**: {date}
**项目名称**: {project_name}
**文档状态**: 草稿
**追溯文档**: AINC-03-FSD V1.0

---

## 文档审批记录

| 角色 | 姓名 | 日期 | 签字 | 审批意见 |
|------|------|------|------|----------|
| 架构师 | [待填] | [待填] | [待填] | [待填] |
| 技术负责人 | [待填] | [待填] | [待填] | [待填] |
| 项目经理 | [待填] | [待填] | [待填] | [待填] |

## 文档修订记录

| 版本 | 日期 | 修订人 | 修订内容 | 审批人 |
|------|------|--------|----------|--------|
| **V1.0** | **{date}** | **开发组** | **初版发布** | **[待填]** |

## 目录

- [1. 引言](#1-引言)
- [2. 系统架构设计](#2-系统架构设计)
- [3. 模块分解设计](#3-模块分解设计)
- [4. 数据架构设计](#4-数据架构设计)
- [5. 接口架构设计](#5-接口架构设计)
- [6. 核心流程设计](#6-核心流程设计)
- [7. 安全设计](#7-安全设计)
- [8. 性能与可用性设计](#8-性能与可用性设计)
- [9. 部署架构设计](#9-部署架构设计)
- [10. 风险与缓解](#10-风险与缓解)
- [附录A：模块-Controller-端点映射表](#附录a模块-controller-端点映射表)
- [附录B：数据库表清单](#附录b数据库表清单)
- [附录C：接口清单](#附录c接口清单)

---

## 1. 引言

### 1.1 目的

本文档是系统的概要设计说明，描述系统的整体架构、模块划分、数据架构、接口设计和部署方案，为详细设计提供架构层面的指导和约束。

### 1.2 范围

本文档覆盖以下设计内容：
- 系统整体架构设计（6层架构 + DDD领域划分）
- 9大功能模块的分解设计
- 数据库Schema和数据模型设计
- API接口架构和事件驱动设计
- 安全、性能、部署等横切关注点设计

### 1.3 术语与缩写

| 术语 | 全称 | 说明 |
|------|------|------|
| DDD | Domain-Driven Design | 领域驱动设计 |
| APIM | API Management | Azure API管理 |
| RBAC | Role-Based Access Control | 基于角色的访问控制 |
| SLA | Service Level Agreement | 服务等级协议 |

### 1.4 参考文档

| 文档编号 | 文档名称 | 版本 |
|----------|----------|------|
| AINC-01-URS | 用户需求规格说明书 | V1.0 |
| AINC-02-PRD | 产品需求文档 | V1.0 |
| AINC-03-FSD | 功能规格说明 | V1.0 |

---

## 2. 系统架构设计

### 2.1 架构设计原则

| 原则 | 说明 | 落地措施 |
|------|------|----------|
| **云原生优先** | 充分利用Azure云服务 | 使用AKS、Azure SQL、Service Bus等PaaS服务 |
| **领域驱动设计** | 以业务领域为核心组织代码 | 6个有界上下文，聚合根+领域事件 |
| **模块化单体** | 首期采用模块化单体 | 项目内模块化，预留微服务拆分能力 |
| **API First** | 接口设计先行 | OpenAPI 3.0规范，前后端并行开发 |
| **安全内建** | 安全贯穿设计始终 | 零信任网络，最小权限原则 |
| **可观测性** | 全链路可观测 | 日志+指标+链路追踪三位一体 |

### 2.2 整体架构模式

```
+-----------------------------------------------------------------------------------+
|                              客户端层 (Client Layer)                               |
|   +----------------+  +----------------+  +----------------+  +----------------+   |
|   | Web浏览器      |  | 钉钉H5        |  | 企业微信H5    |  | 外部系统      |   |
|   +-------+--------+  +-------+--------+  +-------+--------+  +-------+--------+   |
+-----------|------------------|------------------|------------------|---------------+
            |                  |                  |                  |
+-----------v------------------v------------------v------------------v---------------+
|                          API 网关层 (Gateway Layer)                                |
|                    +--------------------------------+                              |
|                    |     Azure APIM                 |                              |
|                    |  限流 / 认证 / 监控 / 版本管理  |                              |
|                    +--------------------------------+                              |
+--------------------------------|---------------------------------------------------+
                                 |
+--------------------------------v---------------------------------------------------+
|                          应用层 (Application Layer)                                |
|   +----------+  +----------+  +----------+  +----------+  +----------+             |
|   | Auth     |  | Master   |  | Quality  |  | Version  |  | System   |             |
|   | Controller|  | Data     |  | Controller|  | Controller|  | Controller|             |
|   +----------+  +----------+  +----------+  +----------+  +----------+             |
|   +----------+  +----------+  +----------+                                        |
|   | External |  | Approval |  | Dashboard|                                        |
|   | API      |  | Controller|  | Controller|                                        |
|   +----------+  +----------+  +----------+                                        |
+--------------------------------|---------------------------------------------------+
                                 |
+--------------------------------v---------------------------------------------------+
|                         领域层 (Domain Layer)                                      |
|   +------------------+  +------------------+  +------------------+                 |
|   | Master Data      |  | Data Processing  |  | Quality          |                 |
|   | (组织/产品/...)  |  | (编码/匹配/...)  |  | (规则/检测/...)  |                 |
|   +------------------+  +------------------+  +------------------+                 |
|   +------------------+  +------------------+  +------------------+                 |
|   | Version          |  | Integration      |  | System           |                 |
|   | (快照/回滚/...)  |  | (系统/映射/...)  |  | (用户/角色/...)  |                 |
|   +------------------+  +------------------+  +------------------+                 |
+--------------------------------|---------------------------------------------------+
                                 |
+--------------------------------v---------------------------------------------------+
|                       基础设施层 (Infrastructure Layer)                             |
|   +----------+  +----------+  +----------+  +----------+  +----------+             |
|   | EF Core  |  | Redis    |  | Service  |  | Blob     |  | Serilog  |             |
|   | Azure SQL|  | Cache    |  | Bus      |  | Storage  |  | + App    |             |
|   +----------+  +----------+  +----------+  +----------+  | Insights|             |
|                                                             +----------+             |
+-----------------------------------------------------------------------------------+
```

### 2.3 DDD领域架构

系统采用领域驱动设计（DDD），划分为6个有界上下文（Bounded Context）：

```
+---------------------+     +---------------------+     +---------------------+
|  Master Data BC     |     |  Data Processing BC |     |  Quality Governance |
|  主数据管理          |     |  数据处理            |     |  数据质量治理        |
|  - 组织/人员/产品    |     |  - 编码规则          |     |  - 质量规则          |
|  - 渠道/经销商/终端  |     |  - 匹配合并          |     |  - 质量检测          |
|  - 策略             |     |  - 数据分层          |     |  - 整改闭环          |
+----------+----------+     +----------+----------+     +----------+----------+
           |                           |                           |
           +----------+----------------+----------------+----------+
                      |                |                |
           +----------v----------+     |     +----------v----------+
           |  Version Management |     |     |  System Management  |
           |  版本管理            |     |     |  系统管理            |
           |  - 快照              |     |     |  - 用户/角色         |
           |  - 对比/回滚         |     |     |  - 权限/审计         |
           +---------------------+     |     +---------------------+
                                       |
                              +--------v--------+
                              |  Integration BC  |
                              |  系统集成         |
                              |  - 上下游配置     |
                              |  - 字段映射       |
                              |  - 同步日志       |
                              +-----------------+
```

**跨域通信方式**: 通过领域事件（Domain Events）+ Azure Service Bus 实现松耦合通信。

### 2.4 架构分层设计

| 层级 | 职责 | 技术组件 | 依赖方向 |
|------|------|----------|----------|
| 展示层 | 用户界面渲染 | Vue 3 + Element Plus | → 应用层 |
| 网关层 | API管理、限流、认证 | Azure APIM | → 应用层 |
| 应用层 | 业务逻辑编排、DTO转换 | ASP.NET Core Controllers + Services | → 领域层 |
| 领域层 | 实体、值对象、领域事件、业务规则 | C# Domain Models | → 无外部依赖 |
| 基础设施层 | 数据持久化、消息、缓存、外部服务 | EF Core + Redis + Service Bus | → 领域层接口 |

依赖反转原则（DIP）：
```
应用层定义接口 → 基础设施层实现接口
例: IMdmRepository (Domain) ← MdmRepository (Infrastructure)
```

### 2.5 技术栈选型

#### 2.5.1 前端技术栈

| 技术 | 版本 | 用途 | 选型理由 |
|------|------|------|----------|
| Vue | 3.4+ | 前端框架 | 组合式API、响应式系统成熟 |
| TypeScript | 5.4+ | 类型安全 | 编译时检查、IDE支持好 |
| Element Plus | 2.7+ | UI组件库 | 企业级组件丰富、中文友好 |
| Pinia | 2.x | 状态管理 | Vue官方推荐、TypeScript支持 |
| Axios | 1.x | HTTP客户端 | 拦截器、取消请求 |
| ECharts | 5.x | 数据可视化 | 图表类型丰富 |
| Vite | 5.x | 构建工具 | 快速HMR、原生ESM |

#### 2.5.2 后端技术栈

| 技术 | 版本 | 用途 | 选型理由 |
|------|------|------|----------|
| ASP.NET Core | 10 | Web框架 | 高性能、跨平台、生态成熟 |
| EF Core | 10 | ORM | .NET生态首选、迁移支持 |
| AutoMapper | 12.x | DTO映射 | 减少样板代码 |
| FluentValidation | 11.x | 输入校验 | 链式API、可复用规则 |
| Serilog | 8.x | 结构化日志 | Sink丰富、性能好 |
| Hangfire | 1.8+ | 后台任务 | 可视化面板、重试支持 |
| Polly | 8.x | 弹性策略 | 重试/熔断/超时 |
| xUnit | 2.9+ | 单元测试 | .NET社区标准 |

#### 2.5.3 Azure云服务矩阵

| Azure服务 | SKU | 用途 | SLA | 备注 |
|-----------|-----|------|-----|------|
| Azure AD (Entra ID) | P1 | 身份认证 | 99.99% | SSO + MFA |
| APIM | Standard | API网关 | 99.95% | 限流/监控/版本 |
| SQL Database | S3 | 主数据存储 | 99.99% | ~20M rows/year |
| Redis Cache | C3 | 热数据缓存 | 99.9% | TTL可配置 |
| Service Bus | Standard | 消息队列 | 99.9% | Topic + Subscription |
| Data Factory | - | ETL管道 | 99.9% | 数据集成 |
| Databricks | - | 大数据处理 | 99.9% | Spark处理引擎 |
| Blob Storage | LRS | 文件/归档存储 | 99.9% | 冷/热分层 |
| Key Vault | Standard | 密钥/证书管理 | 99.99% | 自动轮换 |
| Monitor + App Insights | - | 监控/追踪 | 99.95% | 日志+指标+告警 |
| AKS | - | 容器编排 | 99.95% | K8s托管 |

---

## 3. 模块分解设计

### 3.1 模块全景图

```
AINC MDM 系统
├── MOD-00  认证与授权
├── MOD-01  API接口模块
│   ├── 上游同步子模块
│   ├── 下游分发子模块
│   ├── 数据查询子模块
│   └── 接口日志子模块
├── MOD-02  数据处理模块
│   ├── 编码规则引擎
│   ├── 匹配合并引擎
│   ├── 数据分层处理
│   └── 数据血缘追踪
├── MOD-03  系统集成模块
│   ├── 上下游配置管理
│   ├── 字段映射编辑
│   └── 集成监控
├── MOD-04  Web应用模块
│   ├── 主数据CRUD
│   ├── 审批工作流
│   ├── 版本对比
│   ├── 批量导入导出
│   └── 移动端适配
├── MOD-05  数据质量模块
│   ├── 质量规则管理
│   ├── 质量检测引擎
│   ├── 质量仪表盘
│   └── 整改闭环
├── MOD-06  版本管理模块
│   ├── 自动快照
│   ├── 版本历史
│   ├── 版本对比
│   └── 版本回滚
├── MOD-07  测试模块（运维）
├── MOD-08  上线模块（运维）
└── MOD-09  运维支持模块
```

### 3.2 模块依赖关系

```
+-----------+     +-----------+     +-----------+
| MOD-00    |     | MOD-04    |     | MOD-01    |
| 认证授权  | <-- | Web应用   |     | API接口   |
+-----------+     +-----+-----+     +-----+-----+
                        |                 |
                  +-----v-----+     +-----v-----+
                  | MOD-02    |     | MOD-03    |
                  | 数据处理  | <-- | 系统集成  |
                  +-----+-----+     +-----------+
                        |
                  +-----v-----+     +-----------+
                  | MOD-06    |     | MOD-05    |
                  | 版本管理  |     | 数据质量  |
                  +-----------+     +-----------+
```

**核心依赖链**: 认证 → Web应用/API → 数据处理 → 版本管理

### 3.3 微服务拆分策略

| 拆分阶段 | 触发条件 | 拆分目标 | 通信方式 |
|----------|----------|----------|----------|
| V1.0 (当前) | - | 模块化单体 | 进程内调用 |
| V1.5 | API调用>1000/min | 拆出API模块 | gRPC |
| V2.0 | 团队>10人 | 拆出数据处理模块 | Service Bus |

**V1.0 部署单元**: 单一ASP.NET Core应用部署到AKS

### 3.4 核心模块设计

#### 3.4.1 MOD-01：API接口模块

| 子模块 | Controller | 端点数 | 核心职责 | PRD特性 |
|--------|-----------|--------|----------|---------|
| 上游同步 | ExternalApiController | 3 | 接收上游数据推送 | API-01 |
| 下游分发 | DistributionController | 2 | 向下游推送/标记数据 | API-02 |
| 数据查询 | QueryController | 5 | 多条件分页查询 | API-03 |
| 接口日志 | - | - | 日志记录和查询 | API-05 |

**关键架构决策**:
- 幂等性通过 X-Request-Id + api_logs 唯一索引实现
- 限流通过 Azure APIM 令牌桶策略实现
- 异步分发通过 Service Bus Topic 实现

#### 3.4.2 MOD-02：数据处理模块

| 子模块 | Controller | 端点数 | 核心职责 | PRD特性 |
|--------|-----------|--------|----------|---------|
| 编码规则 | CodingRuleController | 4 | 规则配置和编码生成 | DP-01 |
| 匹配合并 | MatchMergeController | 3 | 重复数据检测和合并 | DP-02 |
| 数据分层 | DataLayerController | 2 | Bronze→Silver→Gold流转 | DP-03 |
| 数据血缘 | DataLineageController | 2 | 血缘查询和展示 | DP-04 |

**关键架构决策**:
- 编码生成使用 DB SEQUENCE 保证高并发唯一性
- 匹配引擎支持精确匹配和模糊匹配两种模式
- 数据分层通过 Databricks Spark Notebook 实现

#### 3.4.3 MOD-04：Web应用模块

| 子模块 | Controller | 端点数 | 核心职责 | PRD特性 |
|--------|-----------|--------|----------|---------|
| 主数据CRUD | MasterDataController | 15 | 7个主数据对象的CRUD | WEB-01 |
| 审批工作流 | ApprovalController | 6 | 提交/审批/驳回/退回 | WEB-02 |
| 版本对比 | VersionCompareController | 2 | 字段级Diff | WEB-03 |
| 导入导出 | ImportExportController | 4 | Excel模板导入导出 | WEB-04 |
| 系统管理 | SystemController | 10 | 用户/角色/字典/日志 | WEB-06 |

### 3.5 支撑模块设计

| 模块 | 端点数 | 职责 | PRD特性 |
|------|--------|------|---------|
| MOD-05 数据质量 | 8 | 质量规则、检测、整改 | DQ-01~05 |
| MOD-06 版本管理 | 6 | 快照、历史、对比、回滚 | VER-01~05 |
| MOD-00 认证授权 | 5 | 登录、Token、权限 | 安全规格 |
| Dashboard | 4 | 工作台统计和概览 | WEB-01 |

---

## 4. 数据架构设计

### 4.1 数据库设计

#### 4.1.1 数据库Schema

```
mdm (Azure SQL Database: netcloud_mdm)
├── 核心主数据域 (7 tables)
│   ├── md_organizations      -- 组织
│   ├── md_personnel          -- 人员
│   ├── md_products           -- 产品
│   ├── md_channels           -- 渠道
│   ├── md_dealers            -- 经销商
│   ├── md_sales_terminals    -- 销售终端
│   └── md_sales_strategies   -- 销售策略
├── 数据处理域 (5 tables)
│   ├── coding_rules          -- 编码规则
│   ├── match_merge_records   -- 匹配合并记录
│   ├── data_layer_records    -- 数据分层记录
│   ├── schedule_tasks        -- 调度任务
│   └── schedule_logs         -- 调度日志
├── 版本管理域 (2 tables)
│   ├── version_snapshots     -- 版本快照
│   └── version_change_logs   -- 版本变更日志
├── 数据质量域 (3 tables)
│   ├── quality_rules         -- 质量规则
│   ├── quality_results       -- 质量检测结果
│   └── quality_tasks         -- 质量整改任务
├── 集成域 (4 tables)
│   ├── integration_systems   -- 集成系统配置
│   ├── field_mappings        -- 字段映射
│   ├── sync_logs             -- 同步日志
│   └── data_lineage          -- 数据血缘
├── 系统管理域 (6 tables)
│   ├── roles                 -- 角色
│   ├── permissions           -- 权限
│   ├── role_permissions      -- 角色权限关联
│   ├── user_roles            -- 用户角色关联
│   ├── audit_logs            -- 审计日志
│   └── api_logs              -- API调用日志
└── 字典配置域 (4 tables)
    ├── dict_categories       -- 分类字典
    ├── dict_regions          -- 区域字典
    ├── dict_status_types     -- 状态字典
    └── system_configs        -- 系统配置
```

### 4.2 零售主数据模型详解

#### 4.2.1 产品主数据 (mdm.md_products)

| 字段 | 类型 | 必填 | 约束 | 说明 |
|------|------|------|------|------|
| id | BIGINT | 是 | PK, IDENTITY | 主键 |
| mdm_code | NVARCHAR(50) | 是 | UNIQUE, NOT NULL | MDM编码 |
| name | NVARCHAR(200) | 是 | NOT NULL | 产品名称 |
| category_id | BIGINT | 是 | FK → dict_categories | 分类ID |
| specification | NVARCHAR(500) | 否 | | 规格说明 |
| price | DECIMAL(18,2) | 是 | CHECK(>0) | 零售价 |
| cost_price | DECIMAL(18,2) | 否 | CHECK(>=0) | 成本价 |
| brand | NVARCHAR(100) | 否 | | 品牌 |
| barcode | NVARCHAR(50) | 否 | | 条形码 |
| status | NVARCHAR(20) | 是 | CHECK IN (...) | 状态 |
| data_layer | NVARCHAR(20) | 是 | CHECK IN (...) | 数据层 |
| effective_date | DATE | 否 | | 生效日期 |
| expiry_date | DATE | 否 | | 失效日期 |
| attributes | NVARCHAR(MAX) | 否 | JSON CHECK | 扩展属性 |
| is_deleted | BIT | 是 | DEFAULT 0 | 逻辑删除 |
| version | INT | 是 | DEFAULT 1 | 版本号 |
| created_at | DATETIME2 | 是 | DEFAULT GETUTCDATE() | 创建时间 |
| created_by | NVARCHAR(50) | 是 | | 创建人 |
| updated_at | DATETIME2 | 是 | | 更新时间 |
| updated_by | NVARCHAR(50) | 是 | | 更新人 |

**索引**:
```sql
CREATE UNIQUE INDEX IX_products_mdm_code ON mdm.md_products(mdm_code) WHERE is_deleted = 0;
CREATE INDEX IX_products_category ON mdm.md_products(category_id);
CREATE INDEX IX_products_status ON mdm.md_products(status, data_layer);
CREATE INDEX IX_products_brand ON mdm.md_products(brand);
```

#### 4.2.2 经销商主数据 (mdm.md_dealers)

| 字段 | 类型 | 必填 | 约束 | 说明 |
|------|------|------|------|------|
| id | BIGINT | 是 | PK, IDENTITY | 主键 |
| mdm_code | NVARCHAR(50) | 是 | UNIQUE | MDM编码 |
| name | NVARCHAR(200) | 是 | NOT NULL | 经销商名称 |
| legal_entity | NVARCHAR(200) | 否 | | 法人实体 |
| credit_code | NVARCHAR(50) | 否 | | 统一社会信用代码 |
| province | NVARCHAR(50) | 是 | | 省份 |
| city | NVARCHAR(50) | 是 | | 城市 |
| contact_person | NVARCHAR(50) | 否 | | 联系人 |
| contact_phone | NVARCHAR(20) | 否 | | 联系电话 |
| license_expiry | DATE | 否 | | 营业执照到期日 |
| dealer_level | NVARCHAR(20) | 是 | CHECK IN (...) | 经销商等级 |
| annual_target | DECIMAL(18,2) | 否 | CHECK(>=0) | 年度目标 |
| status | NVARCHAR(20) | 是 | | 状态 |
| is_deleted | BIT | 是 | DEFAULT 0 | 逻辑删除 |

#### 4.2.3 销售终端 (mdm.md_sales_terminals)

| 字段 | 类型 | 必填 | 约束 | 说明 |
|------|------|------|------|------|
| id | BIGINT | 是 | PK, IDENTITY | 主键 |
| mdm_code | NVARCHAR(50) | 是 | UNIQUE | MDM编码 |
| name | NVARCHAR(200) | 是 | NOT NULL | 终端名称 |
| terminal_type | NVARCHAR(20) | 是 | CHECK IN (Flagship,Specialty,Counter,Online) | 类型 |
| address | NVARCHAR(500) | 否 | | 地址 |
| area_sqm | DECIMAL(10,2) | 否 | CHECK(>0) | 面积 |
| manager_id | BIGINT | 否 | FK → md_personnel | 店长 |
| org_id | BIGINT | 是 | FK → md_organizations | 所属组织 |
| status | NVARCHAR(20) | 是 | | 状态 |

#### 4.2.4 销售策略 (mdm.md_sales_strategies)

| 字段 | 类型 | 必填 | 约束 | 说明 |
|------|------|------|------|------|
| id | BIGINT | 是 | PK, IDENTITY | 主键 |
| mdm_code | NVARCHAR(50) | 是 | UNIQUE | MDM编码 |
| name | NVARCHAR(200) | 是 | NOT NULL | 策略名称 |
| strategy_type | NVARCHAR(20) | 是 | CHECK IN (PRICE,PROMOTION,CHANNEL,BUNDLE) | 类型 |
| effective_date | DATE | 是 | | 生效日期 |
| expiry_date | DATE | 否 | CHECK(>= effective_date) | 失效日期 |
| discount_value | DECIMAL(18,2) | 否 | CHECK(>=0) | 折扣值 |
| applicable_products | NVARCHAR(MAX) | 否 | JSON CHECK | 适用产品 |
| applicable_channels | NVARCHAR(MAX) | 否 | JSON CHECK | 适用渠道 |
| status | NVARCHAR(20) | 是 | | 状态 |

### 4.3 数据模型关系图

```
+----------------+     1:N     +----------------+
| md_organizations| <--------- | md_personnel   |
+----------------+             +----------------+
       | 1:N                          |
       v                              v
+----------------+     N:1     +----------------+
| md_sales_      | <---------- | md_dealers     |
| terminals      |             +----------------+
+----------------+
       |
       | N:1
       v
+----------------+            +----------------+
| md_products    |            | md_channels    |
+----------------+            +----------------+
       |                              |
       | N:M (via JSON)              | N:M (via JSON)
       v                              v
+----------------+
| md_sales_      |
| strategies     |
+----------------+
```

### 4.4 数据存储策略

| 数据类型 | 存储方式 | 说明 |
|----------|----------|------|
| 主数据 | Azure SQL Database | 在线查询，索引优化 |
| 版本快照 | Azure SQL + Blob | 近期在DB，历史归档Blob |
| API日志 | Azure SQL | 保留90天 |
| 审计日志 | Azure SQL + Log Analytics | 长期保留 |
| 文件附件 | Azure Blob Storage | 冷热分层 |

### 4.5 数据保留与归档策略

| 数据类型 | 在线保留期 | 归档方式 | 归档保留期 | 法规依据 |
|----------|-----------|----------|-----------|----------|
| 主数据 | 永久 | - | - | 业务需要 |
| 版本快照 | 180天/50版本 | 自动归档到Blob Cool | 3年 | 审计要求 |
| API日志 | 90天 | 自动清理 | - | 安全策略 |
| 审计日志 | 1年 | 归档到Blob Archive | 5年 | 等保2.0 |

---

## 5. 接口架构设计

### 5.1 API设计规范

#### 5.1.1 Base URL规范

| 模块 | Base URL | 说明 | 认证方式 |
|------|----------|------|----------|
| 认证 | /api/v1/auth | 登录/Token | 公开 |
| 工作台 | /api/v1/dashboard | 统计概览 | JWT |
| 外部API | /api/v1/external | 上下游接口 | System Token |
| 数据处理 | /api/v1/data | 数据处理 | JWT |
| 主数据 | /api/v1/masterdata | CRUD操作 | JWT |
| 质量 | /api/v1/quality | 质量管理 | JWT |
| 版本 | /api/v1/version | 版本管理 | JWT |
| 集成 | /api/v1/integration | 系统集成 | JWT |
| 系统 | /api/v1/system | 系统管理 | JWT |

#### 5.1.2 响应格式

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
  }
}
```

**错误响应**:
```json
{
  "code": 400,
  "message": "参数校验失败",
  "data": { "errors": ["name: 名称不能为空"] }
}
```

#### 5.1.3 请求头规范

| 请求头 | 必填 | 说明 |
|--------|------|------|
| Authorization | 是 | Bearer {JWT Token} |
| X-Request-Id | 外部API必填 | 幂等请求ID |
| Content-Type | 是 | application/json |
| Accept-Language | 否 | zh-CN / en-US |

### 5.2 内部接口

| 模块 | 端点数 | 核心端点 |
|------|--------|----------|
| MasterData | 15 | CRUD + submit/approve/reject |
| Approval | 6 | submit/approve/reject/return/add-sign |
| Quality | 8 | rules CRUD + check + remediation |
| Version | 6 | history/compare/rollback |
| System | 10 | user/role/permission/dict CRUD |

### 5.3 外部集成接口

| 集成类型 | 方式 | 方向 | 接口 | 说明 |
|----------|------|------|------|------|
| 上游同步 | REST API | 入站 | POST /api/v1/external/sync | 接收上游主数据 |
| 下游查询 | REST API | 出站 | GET /api/v1/external/query | 下游查询主数据 |
| 下游推送 | Service Bus | 出站 | Topic: mdm.masterdata.changes | 变更事件推送 |
| Webhook | HTTP POST | 出站 | 自定义URL | 变更回调通知 |

### 5.4 接口安全设计

| 安全措施 | 实现方式 | 配置 |
|----------|----------|------|
| 认证 | JWT Bearer Token | HS256, 1h access + 14d refresh |
| 限流 | Azure APIM 令牌桶 | 100次/分钟/调用方 |
| 幂等 | X-Request-Id唯一索引 | api_logs表唯一约束 |
| 输入校验 | FluentValidation | 服务端校验 |
| CORS | APIM策略 | 白名单域名 |

### 5.5 事件驱动架构

```
+----------------+     +-------------------------+     +----------------+
| MDM 系统       | --> | Topic:                  | --> | Subscription:  |
| (事件发布者)    |     | mdm.masterdata.changes  |     | sub_erp        |
+----------------+     +-------------------------+     | sub_pos        |
                              |                         | sub_bi         |
                              |                         +----------------+
                              |
                         +----v----+
                         | Dead    |
                         | Letter  |
                         | Queue   |
                         +---------+
```

**消息保证机制**:
- PeekLock模式：消费者处理完成后手动Complete
- 失败重试：指数退避，最多3次
- 死信队列：3次失败后进入DLQ，人工处理
- 消息格式：CloudEvents v1.0规范

---

## 6. 核心流程设计

### 6.1 数据分层流转流程

```
[上游系统/API] --> [Bronze层: 原始数据存储(Blob)]
                         |
                    [数据清洗(Databricks)]
                         |
                    [编码规则应用]
                         |
                    [匹配合并引擎]
                         |
                    [Silver层: 标准化数据(SQL)]
                         |
                    [质量规则检测]
                    /            \
               [通过]            [不通过]
                  |                |
            [提交审批]      [生成整改任务]
                  |
            [人工审批]
            /          \
       [通过]          [驳回]
          |              |
    [Gold层: 已发布]  [退回修改]
          |
    [通知下游(Service Bus)]
```

### 6.2 主数据审批发布流程

```
[数据管理员] --> [创建/修改(Draft)] --> [提交(Submitted)]
                                            |
                                     [系统自动快照]
                                            |
                                     [通知审批人员]
                                            |
                                     [审批人员查看DiffViewer]
                                            |
                                     [审批通过?]
                                     /          \
                                [通过]          [驳回]
                                   |              |
                        [状态→Approved→Published] [退回修改]
                                   |
                        [数据层→Gold]
                                   |
                        [生成发布快照]
                                   |
                        [记录审计日志]
                                   |
                        [发布MasterDataPublishedEvent]
                                   |
                        [下游系统消费/ACK]
```

### 6.3 变更通知分发流程

```
[主数据状态变为Published]
         |
    [查询订阅者列表]
         |
    [选择分发模式]
    /        |        \
[Push]    [Pull]    [Webhook]
   |         |          |
[Service  [标记待同步] [HTTP POST]
 Bus]         |          |
   |         |          |
[记录sync_log]
         |
    [等待ACK]
    /        \
[成功]      [失败]
   |          |
[标记已同步] [指数退避重试]
                |
           [3次失败→DLQ]
```

### 6.4 版本回滚流程

```
[管理员请求回滚到版本N]
         |
    [验证快照N存在]
         |
    [备份当前版本为ROLLBACK_BACKUP]
         |
    [反序列化快照N数据]
         |
    [覆盖当前记录, version+1]
         |
    [记录变更日志]
         |
    [记录审计日志]
         |
    [发布MasterDataRolledBackEvent]
         |
    [下游系统同步更新]
```

---

## 7. 安全设计

### 7.1 认证设计

```
[浏览器/SPA] --> [Azure AD (OIDC)] --> [Authorization Code]
                                              |
[SPA] <---------------------------------------+
   |
   | code换取Token
   v
[.NET API] <-- [验证JWT签名+过期时间]
```

**Token管理**:

| Token类型 | 算法 | 有效期 | 用途 |
|-----------|------|--------|------|
| Access Token | HS256 | 1小时 | API调用 |
| Refresh Token | - | 14天 | 刷新Access Token |
| System Token | HS256 | 30天 | 外部系统API调用 |

### 7.2 授权设计

**RBAC模型**:
```
User
├── Role-1 (超级管理员)
│   └── Permission: *
├── Role-2 (数据管理员)
│   ├── Permission: masterdata.*
│   ├── Permission: approval.submit
│   └── Permission: import.export
├── Role-3 (审批人员)
│   ├── Permission: masterdata.read
│   └── Permission: approval.*
└── Role-4 (只读用户)
    └── Permission: masterdata.read
```

**权限检查流程**:
1. 请求携带JWT → 解析用户ID
2. 查询用户角色 → 获取角色列表
3. 查询角色权限 → 获取权限集合
4. 检查请求路径是否在权限集合中
5. 通过 → 执行业务逻辑 / 拒绝 → 返回403

### 7.3 数据安全设计

| 安全措施 | 实现方式 | 技术细节 |
|----------|----------|----------|
| 传输加密 | TLS 1.3 | APIM强制HTTPS |
| 存储加密 | AES-256 | Azure SQL TDE |
| 数据脱敏 | DataMasker工具 | 手机: 138****1234 |
| 密钥管理 | Azure Key Vault | 自动轮换 |
| SQL注入防护 | EF Core参数化查询 | ORM内置 |

### 7.4 合规安全设计

| 合规要求 | 实现方式 | 依据 |
|----------|----------|------|
| 等保2.0 | 访问控制+审计+加密 | GB/T 22239-2019 |
| 数据安全法 | 数据分类分级+脱敏 | 《数据安全法》 |
| 个人信息保护 | 最小收集+脱敏+同意 | 《个人信息保护法》 |

---

## 8. 性能与可用性设计

### 8.1 性能指标

| 指标 | 目标值 | 保障措施 | 监控方式 |
|------|--------|----------|----------|
| API响应时间 | <=500ms (P95) | 索引优化+缓存 | Application Insights |
| 列表查询 | <=2s（百万级） | 分页+索引+覆盖索引 | APM |
| 并发用户 | >=50 | AKS多副本+负载均衡 | 压力测试 |
| 数据同步延迟 | <=5分钟 | Service Bus异步 | 端到端监控 |

### 8.2 缓存设计

| 缓存项 | 缓存方式 | TTL | 更新策略 | Key模板 |
|--------|----------|-----|----------|---------|
| 用户权限 | Redis | 30分钟 | 登录时刷新 | user:perms:{userId} |
| 字典数据 | Redis | 1小时 | 变更时清除 | dict:{type} |
| 数据字典 | Redis | 2小时 | 变更时清除 | config:{key} |
| 查询结果 | Redis | 5分钟 | 数据变更时清除 | query:{hash} |

**缓存策略**: Cache-Aside Pattern（旁路缓存）
- 读: 先查缓存 → 未命中则查DB → 回写缓存
- 写: 先写DB → 删除缓存（非更新缓存）

### 8.3 弹性与可用性设计

| 需求 | 实现方式 | 目标 |
|------|----------|------|
| 高可用 | AKS多副本(3+) + 健康检查 | 99.9% |
| 自动扩缩 | HPA基于CPU/内存 | 弹性应对峰值 |
| 故障转移 | Azure SQL自动故障转移 | RTO<=30分钟 |
| 数据备份 | 每日自动备份 + 异地容灾 | RPO<=1小时 |

### 8.4 容量规划

| 资源 | 当前 | 扩展V1.5 | 扩展V2.0 |
|------|------|----------|----------|
| AKS节点 | 3 x D4s_v3 | 5 x D4s_v3 | 8 x D8s_v3 |
| SQL DTU | S3 (100 DTU) | S4 (200 DTU) | S7 (800 DTU) |
| Redis | C3 (6GB) | C4 (26GB) | C5 (53GB) |
| 存储 | 50GB | 200GB | 1TB |

---

## 9. 部署架构设计

### 9.1 部署拓扑

```
+-------------------------- Azure VNet --------------------------+
|                                                                 |
|  +------ AKS Subnet ------+  +---- DB Subnet ----+            |
|  |                         |  |                    |            |
|  |  +--- Pod 1 ---+       |  |  +-- Azure SQL --+ |            |
|  |  | .NET API    |       |  |  |  Primary      | |            |
|  |  +-------------+       |  |  +---------------+ |            |
|  |  +--- Pod 2 ---+       |  |  +-- Azure SQL --+ |            |
|  |  | .NET API    |       |  |  |  Replica     | |            |
|  |  +-------------+       |  |  +---------------+ |            |
|  |  +--- Pod 3 ---+       |  +--------------------+            |
|  |  | .NET API    |       |                                    |
|  |  +-------------+       |  +---- Cache Subnet ----+          |
|  +-------------------------+  |  +-- Redis Cache --+ |          |
|  |                         |  +--------------------+ |          |
|  +-- APIM Subnet ---------+                          |          |
|  |  +-- Azure APIM --+    |  +---- Service Subnet --+          |
|  +-------------------+    |  |  +-- Service Bus --+ |          |
|                           |  +--------------------+ |          |
+---------------------------+--------------------------+----------+
                              |
                     +--------+--------+
                     |  On-Premises    |
                     |  (VPN/ER)       |
                     |  SAP / Oracle   |
                     +-----------------+
```

### 9.2 环境规划

| 环境 | 用途 | 资源配置 | 访问方式 | 数据 |
|------|------|----------|----------|------|
| DEV | 开发调试 | 1副本, Basic SQL | VPN | 脱敏数据 |
| SIT | 集成测试 | 2副本, Standard SQL | VPN | 测试数据 |
| UAT | 用户验收 | 3副本, Standard SQL | 专线 | 脱敏数据 |
| PROD | 生产环境 | 3+副本, Premium SQL | 专线 | 真实数据 |

### 9.3 CI/CD流水线设计

```
[Git Push] --> [Azure Pipelines]
                    |
              [Build Stage]
              - Restore
              - Build
              - Test
              - Publish
                    |
              [Deploy Stage]
              - DEV (自动)
              - SIT (自动)
              - UAT (审批后)
              - PROD (审批+蓝绿)
```

**发布策略**: 蓝绿部署
- 保持两套完全相同的生产环境（Blue/Green）
- 新版本部署到Green，验证通过后切换流量
- 问题时秒级回滚到Blue

### 9.4 监控与可观测性

| 监控维度 | 工具 | 关键指标 |
|----------|------|----------|
| 应用日志 | Application Insights + Serilog | 错误率、异常堆栈 |
| 性能指标 | Application Insights | 响应时间P50/P95/P99 |
| 基础设施 | Azure Monitor | CPU、内存、磁盘、网络 |
| 业务指标 | 自定义Dashboard | 数据质量分数、同步延迟 |
| 告警 | Azure Monitor Action Group | 阈值告警 + 智能告警 |

---

## 10. 风险与缓解

### 10.1 技术风险

| 风险 | 影响 | 概率 | 等级 | 缓解措施 | 责任人 |
|------|------|------|------|----------|--------|
| Azure服务SLA不达标 | 系统不可用 | 低 | 中 | 多区域部署+故障转移 | 架构师 |
| EF Core性能瓶颈 | 查询慢 | 中 | 中 | SQL优化+读写分离+缓存 | DBA |
| Service Bus消息丢失 | 数据不一致 | 低 | 高 | 死信队列+告警+补偿机制 | 架构师 |

### 10.2 集成风险

| 风险 | 影响 | 概率 | 等级 | 缓解措施 | 责任人 |
|------|------|------|------|----------|--------|
| 上游系统接口不稳定 | 数据同步失败 | 中 | 中 | 重试机制+断路器+手动补偿 | 集成负责人 |
| 混合云网络中断 | 数据无法同步 | 低 | 高 | 双链路+本地缓存+告警 | 运维 |

### 10.3 合规风险

| 风险 | 影响 | 概率 | 等级 | 缓解措施 | 责任人 |
|------|------|------|------|----------|--------|
| 数据安全法规变更 | 需要改造 | 中 | 中 | 关注法规动态+预留扩展点 | 架构师 |
| 等保测评不通过 | 无法上线 | 低 | 高 | 提前按等保2.0设计+预评 | 安全负责人 |

---

## 附录A：模块-Controller-端点映射表

| 模块 | Controller | 端点数 | 核心端点 |
|------|-----------|--------|----------|
| 认证 | AuthController | 5 | login, refresh, logout |
| 工作台 | DashboardController | 4 | stats, summary, recent, quality-trend |
| 主数据 | MasterDataController | 15 | CRUD per type + submit/approve/reject |
| 外部API | ExternalApiController | 3 | sync, query, notify |
| 数据处理 | DataProcessingController | 11 | coding-rules, match-merge, data-layer |
| 集成 | IntegrationController | 8 | systems, mappings, monitoring |
| 质量 | QualityController | 8 | rules, check, results, remediation |
| 版本 | VersionController | 6 | history, compare, rollback |
| 系统 | SystemController | 10 | users, roles, permissions, dicts, audit |
| **合计** | **9 Controllers** | **70+** | |

## 附录B：数据库表清单

| 序号 | 表名 | 所属域 | 说明 | 预估数据量 |
|------|------|--------|------|-----------|
| 1 | md_organizations | 主数据 | 组织 | 1,000 |
| 2 | md_personnel | 主数据 | 人员 | 10,000 |
| 3 | md_products | 主数据 | 产品 | 100,000 |
| 4 | md_channels | 主数据 | 渠道 | 100 |
| 5 | md_dealers | 主数据 | 经销商 | 5,000 |
| 6 | md_sales_terminals | 主数据 | 销售终端 | 5,000 |
| 7 | md_sales_strategies | 主数据 | 销售策略 | 1,000 |
| 8 | coding_rules | 数据处理 | 编码规则 | 100 |
| 9 | match_merge_records | 数据处理 | 匹配合并 | 50,000 |
| 10 | data_layer_records | 数据处理 | 数据分层 | 500,000 |
| 11 | schedule_tasks | 数据处理 | 调度任务 | 1,000 |
| 12 | schedule_logs | 数据处理 | 调度日志 | 100,000 |
| 13 | version_snapshots | 版本管理 | 版本快照 | 1,000,000 |
| 14 | version_change_logs | 版本管理 | 变更日志 | 5,000,000 |
| 15 | quality_rules | 数据质量 | 质量规则 | 200 |
| 16 | quality_results | 数据质量 | 检测结果 | 1,000,000 |
| 17 | quality_tasks | 数据质量 | 整改任务 | 10,000 |
| 18 | integration_systems | 集成 | 系统配置 | 20 |
| 19 | field_mappings | 集成 | 字段映射 | 500 |
| 20 | sync_logs | 集成 | 同步日志 | 5,000,000 |
| 21 | data_lineage | 集成 | 数据血缘 | 1,000,000 |
| 22 | roles | 系统管理 | 角色 | 50 |
| 23 | permissions | 系统管理 | 权限 | 200 |
| 24 | role_permissions | 系统管理 | 角色权限 | 500 |
| 25 | user_roles | 系统管理 | 用户角色 | 1,000 |
| 26 | audit_logs | 系统管理 | 审计日志 | 10,000,000 |
| 27 | api_logs | 系统管理 | API日志 | 20,000,000 |
| 28 | dict_categories | 字典配置 | 分类字典 | 500 |
| 29 | dict_regions | 字典配置 | 区域字典 | 3,000 |
| 30 | dict_status_types | 字典配置 | 状态字典 | 50 |
| 31 | system_configs | 字典配置 | 系统配置 | 100 |
| | **合计** | | **31 tables** | **~40M rows/year** |

## 附录C：接口清单

| 模块 | Method | Endpoint | 说明 | 认证 |
|------|--------|----------|------|------|
| 认证 | POST | /api/v1/auth/login | 登录 | 公开 |
| 认证 | POST | /api/v1/auth/refresh | 刷新Token | JWT |
| 认证 | POST | /api/v1/auth/logout | 登出 | JWT |
| 工作台 | GET | /api/v1/dashboard/stats | 统计数据 | JWT |
| 工作台 | GET | /api/v1/dashboard/quality-trend | 质量趋势 | JWT |
| 主数据 | GET | /api/v1/masterdata/{type} | 列表查询 | JWT |
| 主数据 | POST | /api/v1/masterdata/{type} | 创建 | JWT |
| 主数据 | GET | /api/v1/masterdata/{type}/{id} | 详情 | JWT |
| 主数据 | PUT | /api/v1/masterdata/{type}/{id} | 更新 | JWT |
| 主数据 | DELETE | /api/v1/masterdata/{type}/{id} | 删除 | JWT |
| 主数据 | POST | /api/v1/masterdata/{type}/{id}/submit | 提交审批 | JWT |
| 主数据 | POST | /api/v1/masterdata/{type}/{id}/approve | 审批通过 | JWT |
| 主数据 | POST | /api/v1/masterdata/{type}/{id}/reject | 审批驳回 | JWT |
| 外部API | POST | /api/v1/external/sync | 上游同步 | System Token |
| 外部API | GET | /api/v1/external/query | 下游查询 | System Token |
| 质量 | GET | /api/v1/quality/rules | 规则列表 | JWT |
| 质量 | POST | /api/v1/quality/check | 触发检测 | JWT |
| 质量 | GET | /api/v1/quality/results | 检测结果 | JWT |
| 质量 | POST | /api/v1/quality/remediation | 创建整改 | JWT |
| 版本 | GET | /api/v1/version/history | 版本历史 | JWT |
| 版本 | GET | /api/v1/version/compare | 版本对比 | JWT |
| 版本 | POST | /api/v1/version/rollback | 版本回滚 | JWT |
| 集成 | GET | /api/v1/integration/systems | 系统列表 | JWT |
| 集成 | POST | /api/v1/integration/mappings | 字段映射 | JWT |
| 系统 | GET | /api/v1/system/users | 用户列表 | JWT |
| 系统 | POST | /api/v1/system/users | 创建用户 | JWT |
| 系统 | GET | /api/v1/system/roles | 角色列表 | JWT |
| 系统 | GET | /api/v1/system/audit-logs | 审计日志 | JWT |
| | | | **~30 endpoints** | |

---

**文档编制完成日期**: {date}
**文档编制单位**: [编制单位]
"""


class TechDesignAgent(BaseAgent):
    name = "tech_design_agent"
    system_prompt_template = _SYSTEM_PROMPT_ZH

    def build_user_prompt(self, context: AgentContext) -> str:
        parts = []
        if context.idea:
            parts.append(f"产品想法: {context.idea}")
        if context.incremental_idea and context.incremental_idea != context.idea:
            self._append_context(parts, "新增需求/变更", context.incremental_idea)
        self._append_context(parts, "用户需求说明（URS）", context.urs, max_len=2000)
        self._append_context(parts, "产品需求文档（PRD）", context.prd, max_len=3000)
        self._append_context(parts, "功能规格说明（FSD）", context.fsd, max_len=3000)
        self._append_context(parts, "知识库参考资料", context.rag_context, max_len=1000)
        prev = context.previous_docs.get(self.name)
        if prev:
            self._append_context(parts, "上一版本 HLD 参考", prev, max_len=3000)
        return "\n\n".join(parts) if parts else context.idea

    def run(self, context: AgentContext) -> str:
        response = super().run(context)
        context.hld = response
        return response
