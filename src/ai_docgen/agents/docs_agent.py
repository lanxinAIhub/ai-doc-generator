"""Documentation Agent — generates Low Level Design (LLD) document."""

from ai_docgen.agents.base import BaseAgent, AgentContext


_SYSTEM_PROMPT_ZH = """你是一位资深技术开发工程师。根据提供的URS、PRD、FSD和HLD，生成一份完整的详细设计说明（LLD）。

请严格按照以下 Markdown 格式输出：

# AINC-05-LLD 详细设计说明书

## Low Level Design Document

**文档编号**: AINC-05-LLD
**版 本**: V1.0
**日 期**: {date}
**项目名称**: {project_name}
**文档状态**: 草稿
**追溯文档**: AINC-04-HLD V1.0

---

## 文档修订记录

| 版本 | 日期 | 修订人 | 修订内容 | 审批人 |
|------|------|--------|----------|--------|
| **V1.0** | **{date}** | **开发组** | **初版发布** | **[待填]** |

---

## 1. 引言

### 1.1 目的

本文档是系统的详细设计说明，提供每个模块的代码级实现指导，包括项目结构、数据库DDL、领域实体代码、API实现代码、前端组件代码和测试代码。

### 1.2 范围

本文档覆盖以下详细设计内容：
- 后端项目结构（DDD分层）
- 前端项目结构（Vue 3 Composition API）
- 完整数据库DDL（31张表）
- 领域实体代码（C#）
- API Controller实现代码
- 前端组件实现代码（Vue SFC + TypeScript）
- 云集成代码
- 安全实现代码
- 测试代码

### 1.3 参考文档

| 文档编号 | 文档名称 | 版本 |
|----------|----------|------|
| AINC-01-URS | 用户需求规格说明书 | V1.0 |
| AINC-02-PRD | 产品需求文档 | V1.0 |
| AINC-03-FSD | 功能规格说明 | V1.0 |
| AINC-04-HLD | 概要设计说明 | V1.0 |

---

## 2. 项目结构详细设计

### 2.1 后端项目结构（DDD分层，9 Controllers/70+端点）

```
AINC.MDM/
├── src/
│   ├── AINC.MDM.Api/                          # API层
│   │   ├── Controllers/
│   │   │   ├── AuthController.cs               # 认证控制器
│   │   │   ├── DashboardController.cs          # 工作台控制器
│   │   │   ├── MasterDataController.cs         # 主数据控制器
│   │   │   ├── ApprovalController.cs           # 审批控制器
│   │   │   ├── ExternalApiController.cs        # 外部API控制器
│   │   │   ├── QualityController.cs            # 质量控制器
│   │   │   ├── VersionController.cs            # 版本控制器
│   │   │   ├── IntegrationController.cs        # 集成控制器
│   │   │   └── SystemController.cs             # 系统管理控制器
│   │   ├── Middleware/
│   │   │   ├── ExceptionMiddleware.cs          # 全局异常处理
│   │   │   └── RequestLoggingMiddleware.cs     # 请求日志
│   │   ├── Filters/
│   │   │   └── IdempotentFilter.cs             # 幂等过滤器
│   │   └── Program.cs
│   │
│   ├── AINC.MDM.Application/                  # 应用层
│   │   ├── Services/
│   │   │   ├── MasterDataService.cs
│   │   │   ├── ApprovalService.cs
│   │   │   ├── CodingRuleService.cs
│   │   │   ├── MatchMergeService.cs
│   │   │   ├── QualityService.cs
│   │   │   ├── VersionService.cs
│   │   │   └── IntegrationService.cs
│   │   ├── DTOs/
│   │   │   ├── ApiResponse.cs                 # 统一响应
│   │   │   ├── PagedResponse.cs               # 分页响应
│   │   │   └── Requests/                      # 请求DTO
│   │   │   └── Responses/                     # 响应DTO
│   │   ├── Interfaces/
│   │   │   ├── IMasterDataService.cs
│   │   │   └── ...
│   │   └── Mappings/
│   │       └── MappingProfile.cs              # AutoMapper配置
│   │
│   ├── AINC.MDM.Domain/                       # 领域层
│   │   ├── Entities/
│   │   │   ├── BaseEntity.cs                  # 基类
│   │   │   ├── Product.cs                     # 产品聚合根
│   │   │   ├── Dealer.cs                      # 经销商聚合根
│   │   │   ├── Organization.cs                # 组织实体
│   │   │   ├── CodingRule.cs                  # 编码规则实体
│   │   │   └── ...
│   │   ├── DomainEvents/
│   │   │   ├── MasterDataPublishedEvent.cs
│   │   │   └── MasterDataRolledBackEvent.cs
│   │   ├── Enums/
│   │   │   ├── MasterDataStatus.cs
│   │   │   └── DataLayer.cs
│   │   └── Interfaces/
│   │       ├── IMdmRepository.cs
│   │       └── IUnitOfWork.cs
│   │
│   ├── AINC.MDM.Infrastructure/               # 基础设施层
│   │   ├── Data/
│   │   │   ├── MdmDbContext.cs
│   │   │   ├── Configurations/
│   │   │   │   ├── ProductConfiguration.cs
│   │   │   │   └── ...
│   │   │   └── Interceptors/
│   │   │       ├── SoftDeleteInterceptor.cs
│   │   │       └── AuditInterceptor.cs
│   │   ├── Repositories/
│   │   │   └── MdmRepository.cs
│   │   ├── External/
│   │   │   ├── AzureAdClient.cs
│   │   │   └── ServiceBusClient.cs
│   │   └── Security/
│   │       ├── JwtService.cs
│   │       └── DataMasker.cs
│   │
│   └── AINC.MDM.Tests/                        # 测试项目
│       ├── Unit/
│       │   ├── CodingRuleServiceTests.cs
│       │   └── ProductStateTests.cs
│       ├── Integration/
│       │   └── MasterDataApiTests.cs
│       └── E2E/
│           └── ProductLifecycleTests.cs
│
├── tests/
│   ├── AINC.MDM.Tests.Unit/
│   ├── AINC.MDM.Tests.Integration/
│   └── AINC.MDM.Tests.E2E/
│
└── AINC.MDM.sln
```

### 2.2 前端项目结构（Vue 3 Composition API）

```
webui/
├── public/
├── src/
│   ├── api/
│   │   ├── index.ts
│   │   ├── masterdata.ts          # 主数据API
│   │   ├── approval.ts            # 审批API
│   │   ├── quality.ts             # 质量API
│   │   ├── version.ts             # 版本API
│   │   ├── integration.ts         # 集成API
│   │   └── system.ts              # 系统管理API
│   ├── assets/
│   ├── components/
│   │   ├── common/
│   │   │   ├── SearchBar.vue      # 搜索栏组件
│   │   │   ├── DataTable.vue      # 数据表格组件
│   │   │   ├── DiffViewer.vue     # 版本对比组件
│   │   │   └── ApprovalForm.vue   # 审批表单组件
│   │   └── layout/
│   │       ├── AppLayout.vue      # 主布局
│   │       ├── SideMenu.vue       # 侧边菜单
│   │       └── TopNav.vue         # 顶部导航
│   ├── views/
│   │   ├── Dashboard.vue          # 工作台
│   │   ├── Login.vue              # 登录页
│   │   ├── MasterData.vue         # 主数据管理
│   │   ├── Approval.vue           # 审批中心
│   │   ├── Quality.vue            # 数据质量
│   │   ├── Version.vue            # 版本管理
│   │   ├── Integration.vue        # 系统集成
│   │   └── System.vue             # 系统管理
│   ├── stores/
│   │   ├── auth.ts                # 认证状态
│   │   ├── masterdata.ts          # 主数据状态
│   │   └── app.ts                 # 全局状态
│   ├── router/
│   │   ├── index.ts               # 路由配置
│   │   └── guards.ts              # 路由守卫
│   ├── utils/
│   │   ├── request.ts             # Axios封装
│   │   └── auth.ts                # Token工具
│   ├── styles/
│   │   └── global.css
│   ├── App.vue
│   └── main.ts
├── package.json
├── tsconfig.json
├── vite.config.ts
└── .env
```

---

## 3. 数据库详细设计

### 3.1 完整DDL（31张表）

#### 3.1.1 创建Schema

```sql
-- 创建MDM Schema
IF NOT EXISTS (SELECT * FROM sys.schemas WHERE name = 'mdm')
BEGIN
    EXEC('CREATE SCHEMA mdm');
END
GO
```

#### 3.1.2 零售主数据核心表（7张）

**组织主数据** `mdm.md_organizations`:

```sql
CREATE TABLE mdm.md_organizations (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    org_code        NVARCHAR(50)    NOT NULL UNIQUE,
    name            NVARCHAR(200)   NOT NULL,
    parent_id       BIGINT          NULL,
    org_type        NVARCHAR(50)    NOT NULL
                        CHECK (org_type IN ('Headquarters','Branch','Store','Warehouse')),
    manager_id      BIGINT          NULL,
    status          NVARCHAR(20)    NOT NULL DEFAULT 'Active'
                        CHECK (status IN ('Active','Inactive')),
    is_deleted      BIT             NOT NULL DEFAULT 0,
    version         INT             NOT NULL DEFAULT 1,
    created_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    created_by      NVARCHAR(50)    NOT NULL,
    updated_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    updated_by      NVARCHAR(50)    NOT NULL,
    CONSTRAINT FK_org_parent FOREIGN KEY (parent_id) REFERENCES mdm.md_organizations(id)
);

CREATE INDEX IX_org_parent ON mdm.md_organizations(parent_id);
CREATE INDEX IX_org_type ON mdm.md_organizations(org_type, status);
```

**产品主数据** `mdm.md_products`:

```sql
CREATE TABLE mdm.md_products (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    mdm_code        NVARCHAR(50)    NOT NULL UNIQUE,
    name            NVARCHAR(200)   NOT NULL,
    category_id     BIGINT          NOT NULL,
    specification   NVARCHAR(500)   NULL,
    price           DECIMAL(18,2)   NOT NULL CHECK (price > 0),
    cost_price      DECIMAL(18,2)   NULL CHECK (cost_price >= 0),
    brand           NVARCHAR(100)   NULL,
    barcode         NVARCHAR(50)    NULL,
    status          NVARCHAR(20)    NOT NULL DEFAULT 'Draft'
                        CHECK (status IN ('Draft','Submitted','Approved','Published','Inactive')),
    data_layer      NVARCHAR(20)    NOT NULL DEFAULT 'Bronze'
                        CHECK (data_layer IN ('Bronze','Silver','Gold')),
    effective_date  DATE            NULL,
    expiry_date     DATE            NULL,
    attributes      NVARCHAR(MAX)   NULL,
    is_deleted      BIT             NOT NULL DEFAULT 0,
    version         INT             NOT NULL DEFAULT 1,
    created_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    created_by      NVARCHAR(50)    NOT NULL,
    updated_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    updated_by      NVARCHAR(50)    NOT NULL,
    CONSTRAINT CK_products_dates CHECK (expiry_date IS NULL OR effective_date IS NULL OR expiry_date >= effective_date)
);

CREATE INDEX IX_products_category ON mdm.md_products(category_id) WHERE is_deleted = 0;
CREATE INDEX IX_products_status ON mdm.md_products(status, data_layer) WHERE is_deleted = 0;
CREATE INDEX IX_products_brand ON mdm.md_products(brand) WHERE is_deleted = 0;
CREATE INDEX IX_products_barcode ON mdm.md_products(barcode) WHERE is_deleted = 0 AND barcode IS NOT NULL;
```

**经销商主数据** `mdm.md_dealers`:

```sql
CREATE TABLE mdm.md_dealers (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    mdm_code        NVARCHAR(50)    NOT NULL UNIQUE,
    name            NVARCHAR(200)   NOT NULL,
    legal_entity    NVARCHAR(200)   NULL,
    credit_code     NVARCHAR(50)    NULL,
    province        NVARCHAR(50)    NOT NULL,
    city            NVARCHAR(50)    NOT NULL,
    contact_person  NVARCHAR(50)    NULL,
    contact_phone   NVARCHAR(20)    NULL,
    license_expiry  DATE            NULL,
    dealer_level    NVARCHAR(20)    NOT NULL
                        CHECK (dealer_level IN ('Gold','Silver','Bronze','Normal')),
    annual_target   DECIMAL(18,2)   NULL CHECK (annual_target >= 0),
    status          NVARCHAR(20)    NOT NULL DEFAULT 'Draft'
                        CHECK (status IN ('Draft','Submitted','Approved','Published','Inactive')),
    data_layer      NVARCHAR(20)    NOT NULL DEFAULT 'Bronze'
                        CHECK (data_layer IN ('Bronze','Silver','Gold')),
    is_deleted      BIT             NOT NULL DEFAULT 0,
    version         INT             NOT NULL DEFAULT 1,
    created_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    created_by      NVARCHAR(50)    NOT NULL,
    updated_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    updated_by      NVARCHAR(50)    NOT NULL
);

CREATE INDEX IX_dealers_province ON mdm.md_dealers(province, city) WHERE is_deleted = 0;
CREATE INDEX IX_dealers_level ON mdm.md_dealers(dealer_level, status) WHERE is_deleted = 0;
```

**销售终端** `mdm.md_sales_terminals`:

```sql
CREATE TABLE mdm.md_sales_terminals (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    mdm_code        NVARCHAR(50)    NOT NULL UNIQUE,
    name            NVARCHAR(200)   NOT NULL,
    terminal_type   NVARCHAR(20)    NOT NULL
                        CHECK (terminal_type IN ('Flagship','Specialty','Counter','Online')),
    address         NVARCHAR(500)   NULL,
    area_sqm        DECIMAL(10,2)   NULL CHECK (area_sqm > 0),
    manager_id      BIGINT          NULL,
    org_id          BIGINT          NOT NULL,
    status          NVARCHAR(20)    NOT NULL DEFAULT 'Draft'
                        CHECK (status IN ('Draft','Submitted','Approved','Published','Inactive')),
    data_layer      NVARCHAR(20)    NOT NULL DEFAULT 'Bronze',
    is_deleted      BIT             NOT NULL DEFAULT 0,
    version         INT             NOT NULL DEFAULT 1,
    created_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    created_by      NVARCHAR(50)    NOT NULL,
    updated_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    updated_by      NVARCHAR(50)    NOT NULL,
    CONSTRAINT FK_terminal_org FOREIGN KEY (org_id) REFERENCES mdm.md_organizations(id)
);

CREATE INDEX IX_terminal_org ON mdm.md_sales_terminals(org_id) WHERE is_deleted = 0;
CREATE INDEX IX_terminal_type ON mdm.md_sales_terminals(terminal_type, status) WHERE is_deleted = 0;
```

**销售策略** `mdm.md_sales_strategies`:

```sql
CREATE TABLE mdm.md_sales_strategies (
    id                    BIGINT IDENTITY(1,1) PRIMARY KEY,
    mdm_code              NVARCHAR(50)    NOT NULL UNIQUE,
    name                  NVARCHAR(200)   NOT NULL,
    strategy_type         NVARCHAR(20)    NOT NULL
                              CHECK (strategy_type IN ('PRICE','PROMOTION','CHANNEL','BUNDLE')),
    effective_date        DATE            NOT NULL,
    expiry_date           DATE            NULL,
    discount_value        DECIMAL(18,2)   NULL CHECK (discount_value >= 0),
    applicable_products   NVARCHAR(MAX)   NULL,
    applicable_channels   NVARCHAR(MAX)   NULL,
    status                NVARCHAR(20)    NOT NULL DEFAULT 'Draft',
    data_layer            NVARCHAR(20)    NOT NULL DEFAULT 'Bronze',
    is_deleted            BIT             NOT NULL DEFAULT 0,
    version               INT             NOT NULL DEFAULT 1,
    created_at            DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    created_by            NVARCHAR(50)    NOT NULL,
    updated_at            DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    updated_by            NVARCHAR(50)    NOT NULL,
    CONSTRAINT CK_strategy_dates CHECK (expiry_date IS NULL OR expiry_date >= effective_date)
);

CREATE INDEX IX_strategy_type ON mdm.md_sales_strategies(strategy_type, status) WHERE is_deleted = 0;
CREATE INDEX IX_strategy_dates ON mdm.md_sales_strategies(effective_date, expiry_date) WHERE is_deleted = 0;
```

#### 3.1.3 数据处理域表（5张）+ SEQUENCE

```sql
-- 编码规则
CREATE TABLE mdm.coding_rules (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    rule_name       NVARCHAR(100)   NOT NULL,
    entity_type     NVARCHAR(50)    NOT NULL,
    template        NVARCHAR(200)   NOT NULL,  -- e.g. PRD-${yyyyMMdd}-${seq:4}
    prefix          NVARCHAR(20)    NOT NULL,
    date_pattern    NVARCHAR(20)    NULL,
    seq_length      INT             NOT NULL DEFAULT 4,
    is_active       BIT             NOT NULL DEFAULT 1,
    created_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    created_by      NVARCHAR(50)    NOT NULL,
    updated_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    updated_by      NVARCHAR(50)    NOT NULL
);

-- DB SEQUENCE 用于高并发唯一序列号
CREATE SEQUENCE mdm.seq_product  START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE mdm.seq_dealer   START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE mdm.seq_terminal START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE mdm.seq_strategy START WITH 1 INCREMENT BY 1;
CREATE SEQUENCE mdm.seq_org      START WITH 1 INCREMENT BY 1;

-- 匹配合并记录
CREATE TABLE mdm.match_merge_records (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    entity_type     NVARCHAR(50)    NOT NULL,
    source_id       BIGINT          NOT NULL,
    target_id       BIGINT          NOT NULL,
    match_type      NVARCHAR(20)    NOT NULL CHECK (match_type IN ('Exact','Fuzzy','Weighted')),
    match_score     DECIMAL(5,2)    NOT NULL,
    merge_action    NVARCHAR(20)    NOT NULL CHECK (merge_action IN ('Merged','Skipped','Manual')),
    created_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE()
);

CREATE INDEX IX_match_entity ON mdm.match_merge_records(entity_type, source_id);

-- 数据分层记录
CREATE TABLE mdm.data_layer_records (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    entity_type     NVARCHAR(50)    NOT NULL,
    entity_id       BIGINT          NOT NULL,
    from_layer      NVARCHAR(20)    NOT NULL,
    to_layer        NVARCHAR(20)    NOT NULL,
    transition_at   DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    transition_by   NVARCHAR(50)    NOT NULL
);

-- 调度任务
CREATE TABLE mdm.schedule_tasks (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    task_name       NVARCHAR(100)   NOT NULL,
    task_type       NVARCHAR(50)    NOT NULL,
    cron_expression NVARCHAR(50)    NOT NULL,
    is_active       BIT             NOT NULL DEFAULT 1,
    last_run_at     DATETIME2       NULL,
    next_run_at     DATETIME2       NULL,
    status          NVARCHAR(20)    NOT NULL DEFAULT 'Idle',
    created_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE()
);

-- 调度日志
CREATE TABLE mdm.schedule_logs (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    task_id         BIGINT          NOT NULL,
    started_at      DATETIME2       NOT NULL,
    finished_at     DATETIME2       NULL,
    status          NVARCHAR(20)    NOT NULL CHECK (status IN ('Running','Success','Failed')),
    error_message   NVARCHAR(MAX)   NULL,
    records_count   INT             NULL,
    CONSTRAINT FK_schedlog_task FOREIGN KEY (task_id) REFERENCES mdm.schedule_tasks(id)
);

CREATE INDEX IX_schedlog_task ON mdm.schedule_logs(task_id, started_at DESC);
```

#### 3.1.4 版本/质量/集成/系统/辅助表（17张）

```sql
-- ===== 版本管理域 =====

CREATE TABLE mdm.version_snapshots (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    entity_type     NVARCHAR(50)    NOT NULL,
    entity_id       BIGINT          NOT NULL,
    version         INT             NOT NULL,
    snapshot_data   NVARCHAR(MAX)   NOT NULL,  -- JSON序列化的实体数据
    snapshot_type   NVARCHAR(20)    NOT NULL CHECK (snapshot_type IN ('Auto','Manual','Rollback','RollbackBackup')),
    created_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    created_by      NVARCHAR(50)    NOT NULL
);

CREATE INDEX IX_snapshot_entity ON mdm.version_snapshots(entity_type, entity_id, version DESC);

CREATE TABLE mdm.version_change_logs (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    entity_type     NVARCHAR(50)    NOT NULL,
    entity_id       BIGINT          NOT NULL,
    from_version    INT             NOT NULL,
    to_version      INT             NOT NULL,
    change_type     NVARCHAR(20)    NOT NULL CHECK (change_type IN ('Create','Update','Approve','Publish','Rollback')),
    change_details  NVARCHAR(MAX)   NULL,  -- JSON格式的变更详情
    changed_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    changed_by      NVARCHAR(50)    NOT NULL
);

-- ===== 数据质量域 =====

CREATE TABLE mdm.quality_rules (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    rule_name       NVARCHAR(100)   NOT NULL,
    dimension       NVARCHAR(20)    NOT NULL CHECK (dimension IN ('Completeness','Accuracy','Consistency','Timeliness','Uniqueness')),
    entity_type     NVARCHAR(50)    NOT NULL,
    rule_expression NVARCHAR(500)   NOT NULL,  -- SQL/表达式
    threshold       DECIMAL(5,2)    NULL,
    is_active       BIT             NOT NULL DEFAULT 1,
    created_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    created_by      NVARCHAR(50)    NOT NULL
);

CREATE TABLE mdm.quality_results (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    rule_id         BIGINT          NOT NULL,
    entity_type     NVARCHAR(50)    NOT NULL,
    entity_id       BIGINT          NULL,
    check_result    NVARCHAR(20)    NOT NULL CHECK (check_result IN ('Pass','Fail','Warning')),
    detail          NVARCHAR(MAX)   NULL,
    checked_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    CONSTRAINT FK_qresult_rule FOREIGN KEY (rule_id) REFERENCES mdm.quality_rules(id)
);

CREATE INDEX IX_qresult_rule ON mdm.quality_results(rule_id, checked_at DESC);

CREATE TABLE mdm.quality_tasks (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    result_id       BIGINT          NOT NULL,
    assigned_to     NVARCHAR(50)    NULL,
    status          NVARCHAR(20)    NOT NULL DEFAULT 'Open'
                        CHECK (status IN ('Open','InProgress','Resolved','Closed')),
    sla_warning_at  DATETIME2       NULL,
    sla_critical_at DATETIME2       NULL,
    resolved_at     DATETIME2       NULL,
    created_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    CONSTRAINT FK_qtask_result FOREIGN KEY (result_id) REFERENCES mdm.quality_results(id)
);

-- ===== 集成域 =====

CREATE TABLE mdm.integration_systems (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    system_code     NVARCHAR(50)    NOT NULL UNIQUE,
    system_name     NVARCHAR(100)   NOT NULL,
    direction       NVARCHAR(10)    NOT NULL CHECK (direction IN ('Upstream','Downstream')),
    system_type     NVARCHAR(50)    NOT NULL,
    endpoint_url    NVARCHAR(500)   NULL,
    auth_type       NVARCHAR(20)    NOT NULL,
    auth_config     NVARCHAR(MAX)   NULL,  -- JSON
    is_active       BIT             NOT NULL DEFAULT 1,
    created_at      DATETIME2       NOT NULL DEFAULT GETUTCDATE()
);

CREATE TABLE mdm.field_mappings (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    system_id       BIGINT          NOT NULL,
    entity_type     NVARCHAR(50)    NOT NULL,
    source_field    NVARCHAR(100)   NOT NULL,
    target_field    NVARCHAR(100)   NOT NULL,
    transform_func  NVARCHAR(100)   NULL,  -- UPPER, TRIM, DATE_FORMAT etc.
    is_required     BIT             NOT NULL DEFAULT 0,
    CONSTRAINT FK_mapping_system FOREIGN KEY (system_id) REFERENCES mdm.integration_systems(id)
);

CREATE TABLE mdm.sync_logs (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    system_id       BIGINT          NOT NULL,
    entity_type     NVARCHAR(50)    NOT NULL,
    entity_id       BIGINT          NOT NULL,
    direction       NVARCHAR(10)    NOT NULL,
    sync_mode       NVARCHAR(20)    NOT NULL CHECK (sync_mode IN ('Push','Pull','Webhook')),
    status          NVARCHAR(20)    NOT NULL CHECK (status IN ('Success','Failed','Pending')),
    error_message   NVARCHAR(500)   NULL,
    synced_at       DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    CONSTRAINT FK_synclog_system FOREIGN KEY (system_id) REFERENCES mdm.integration_systems(id)
);

CREATE INDEX IX_synclog_system ON mdm.sync_logs(system_id, synced_at DESC);

CREATE TABLE mdm.data_lineage (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    entity_type     NVARCHAR(50)    NOT NULL,
    entity_id       BIGINT          NOT NULL,
    source_system   NVARCHAR(50)    NOT NULL,
    source_record   NVARCHAR(100)   NULL,
    process_step    NVARCHAR(50)    NOT NULL,
    lineage_data    NVARCHAR(MAX)   NULL,  -- JSON
    recorded_at     DATETIME2       NOT NULL DEFAULT GETUTCDATE()
);

CREATE INDEX IX_lineage_entity ON mdm.data_lineage(entity_type, entity_id);

-- ===== 系统管理域 =====

CREATE TABLE mdm.roles (
    id          BIGINT IDENTITY(1,1) PRIMARY KEY,
    role_code   NVARCHAR(50)    NOT NULL UNIQUE,
    role_name   NVARCHAR(100)   NOT NULL,
    description NVARCHAR(500)   NULL,
    is_active   BIT             NOT NULL DEFAULT 1,
    created_at  DATETIME2       NOT NULL DEFAULT GETUTCDATE()
);

CREATE TABLE mdm.permissions (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    permission_code NVARCHAR(100)   NOT NULL UNIQUE,
    permission_name NVARCHAR(200)   NOT NULL,
    resource_path   NVARCHAR(200)   NULL,
    action          NVARCHAR(20)    NOT NULL CHECK (action IN ('Create','Read','Update','Delete','Approve','Export'))
);

CREATE TABLE mdm.role_permissions (
    role_id         BIGINT NOT NULL,
    permission_id   BIGINT NOT NULL,
    PRIMARY KEY (role_id, permission_id),
    CONSTRAINT FK_rp_role FOREIGN KEY (role_id) REFERENCES mdm.roles(id),
    CONSTRAINT FK_rp_perm FOREIGN KEY (permission_id) REFERENCES mdm.permissions(id)
);

CREATE TABLE mdm.user_roles (
    user_id     NVARCHAR(50)    NOT NULL,
    role_id     BIGINT          NOT NULL,
    PRIMARY KEY (user_id, role_id),
    CONSTRAINT FK_ur_role FOREIGN KEY (role_id) REFERENCES mdm.roles(id)
);

CREATE TABLE mdm.audit_logs (
    id          BIGINT IDENTITY(1,1) PRIMARY KEY,
    user_id     NVARCHAR(50)    NOT NULL,
    action      NVARCHAR(50)    NOT NULL,
    entity_type NVARCHAR(50)    NOT NULL,
    entity_id   BIGINT          NULL,
    old_value   NVARCHAR(MAX)   NULL,
    new_value   NVARCHAR(MAX)   NULL,
    ip_address  NVARCHAR(50)    NULL,
    user_agent  NVARCHAR(500)   NULL,
    created_at  DATETIME2       NOT NULL DEFAULT GETUTCDATE()
);

CREATE INDEX IX_audit_user ON mdm.audit_logs(user_id, created_at DESC);
CREATE INDEX IX_audit_entity ON mdm.audit_logs(entity_type, entity_id);

CREATE TABLE mdm.api_logs (
    id              BIGINT IDENTITY(1,1) PRIMARY KEY,
    request_id      NVARCHAR(100)   NULL,
    caller_system   NVARCHAR(50)    NOT NULL,
    method          NVARCHAR(10)    NOT NULL,
    endpoint        NVARCHAR(500)   NOT NULL,
    request_body    NVARCHAR(MAX)   NULL,
    response_code   INT             NOT NULL,
    response_body   NVARCHAR(MAX)   NULL,
    duration_ms     INT             NOT NULL,
    called_at       DATETIME2       NOT NULL DEFAULT GETUTCDATE()
);

CREATE UNIQUE INDEX IX_api_request_id ON mdm.api_logs(request_id) WHERE request_id IS NOT NULL;
CREATE INDEX IX_api_caller ON mdm.api_logs(caller_system, called_at DESC);

-- ===== 字典配置域 =====

CREATE TABLE mdm.dict_categories (
    id          BIGINT IDENTITY(1,1) PRIMARY KEY,
    dict_code   NVARCHAR(50)    NOT NULL,
    dict_name   NVARCHAR(100)   NOT NULL,
    parent_id   BIGINT          NULL,
    sort_order  INT             NOT NULL DEFAULT 0,
    is_active   BIT             NOT NULL DEFAULT 1,
    CONSTRAINT FK_dict_parent FOREIGN KEY (parent_id) REFERENCES mdm.dict_categories(id)
);

CREATE TABLE mdm.dict_regions (
    id          BIGINT IDENTITY(1,1) PRIMARY KEY,
    region_code NVARCHAR(20)    NOT NULL UNIQUE,
    region_name NVARCHAR(100)   NOT NULL,
    parent_code NVARCHAR(20)    NULL,
    level       INT             NOT NULL CHECK (level BETWEEN 1 AND 4),
    is_active   BIT             NOT NULL DEFAULT 1
);

CREATE TABLE mdm.dict_status_types (
    id          BIGINT IDENTITY(1,1) PRIMARY KEY,
    status_code NVARCHAR(50)    NOT NULL UNIQUE,
    status_name NVARCHAR(100)   NOT NULL,
    entity_type NVARCHAR(50)    NOT NULL,
    sort_order  INT             NOT NULL DEFAULT 0,
    is_active   BIT             NOT NULL DEFAULT 1
);

CREATE TABLE mdm.system_configs (
    id          BIGINT IDENTITY(1,1) PRIMARY KEY,
    config_key  NVARCHAR(100)   NOT NULL UNIQUE,
    config_value NVARCHAR(500)  NOT NULL,
    description NVARCHAR(500)   NULL,
    updated_at  DATETIME2       NOT NULL DEFAULT GETUTCDATE(),
    updated_by  NVARCHAR(50)    NOT NULL
);
```

### 3.2 触发器与存储过程

**自动版本快照触发器**:

```sql
-- 在主数据表更新时自动创建版本快照
CREATE TRIGGER trg_product_snapshot
ON mdm.md_products
AFTER UPDATE
AS
BEGIN
    SET NOCOUNT ON;

    -- 仅在状态或关键字段变更时创建快照
    IF UPDATE(status) OR UPDATE(price) OR UPDATE(name)
    BEGIN
        INSERT INTO mdm.version_snapshots
            (entity_type, entity_id, version, snapshot_data, snapshot_type, created_by)
        SELECT
            'product',
            i.id,
            i.version,
            (SELECT
                i.id, i.mdm_code, i.name, i.category_id, i.price,
                i.cost_price, i.brand, i.status, i.data_layer,
                i.effective_date, i.expiry_date
             FOR JSON PATH, WITHOUT_ARRAY_WRAPPER),
            'Auto',
            i.updated_by
        FROM inserted i;
    END
END;
GO
```

**MDM编码生成存储过程**:

```sql
CREATE PROCEDURE mdm.GenerateMdmCode
    @EntityType NVARCHAR(50),
    @MdmCode NVARCHAR(50) OUTPUT
AS
BEGIN
    SET NOCOUNT ON;

    DECLARE @Prefix NVARCHAR(20);
    DECLARE @DatePattern NVARCHAR(20);
    DECLARE @SeqLength INT;
    DECLARE @NextSeq INT;
    DECLARE @DatePart NVARCHAR(20);
    DECLARE @SeqPart NVARCHAR(20);

    -- 获取编码规则
    SELECT @Prefix = prefix,
           @DatePattern = date_pattern,
           @SeqLength = seq_length
    FROM mdm.coding_rules
    WHERE entity_type = @EntityType AND is_active = 1;

    IF @Prefix IS NULL
    BEGIN
        RAISERROR('No active coding rule found for entity type: %s', 16, 1, @EntityType);
        RETURN;
    END

    -- 生成日期部分
    IF @DatePattern = 'yyyyMMdd'
        SET @DatePart = CONVERT(NVARCHAR(8), GETDATE(), 112);
    ELSE IF @DatePattern = 'yyyyMM'
        SET @DatePart = CONVERT(NVARCHAR(6), GETDATE(), 112);
    ELSE IF @DatePattern = 'yyyy'
        SET @DatePart = CONVERT(NVARCHAR(4), GETDATE(), 112);
    ELSE
        SET @DatePart = '';

    -- 获取序列号
    DECLARE @SeqName NVARCHAR(50) = 'seq_' + @EntityType;
    DECLARE @SeqSQL NVARCHAR(200) = 'SELECT @next = NEXT VALUE FOR mdm.' + @SeqName;
    EXEC sp_executesql @SeqSQL, N'@next INT OUTPUT', @next = @NextSeq OUTPUT;

    -- 格式化序列号
    SET @SeqPart = RIGHT('00000000' + CAST(@NextSeq AS NVARCHAR), @SeqLength);

    -- 拼接最终编码
    IF @DatePart <> ''
        SET @MdmCode = @Prefix + '-' + @DatePart + '-' + @SeqPart;
    ELSE
        SET @MdmCode = @Prefix + '-' + @SeqPart;
END;
GO
```

---

## 4. 领域实体详细设计

### 4.1 BaseEntity基类

```csharp
namespace AINC.MDM.Domain.Entities;

/// <summary>
/// 所有领域实体的抽象基类
/// </summary>
public abstract class BaseEntity
{
    public long Id { get; protected set; }
    public string MdmCode { get; protected set; } = string.Empty;
    public MasterDataStatus Status { get; protected set; } = MasterDataStatus.Draft;
    public DataLayer DataLayer { get; protected set; } = DataLayer.Bronze;
    public int Version { get; protected set; } = 1;
    public bool IsDeleted { get; protected set; }
    public DateTime CreatedAt { get; protected set; }
    public string CreatedBy { get; protected set; } = string.Empty;
    public DateTime UpdatedAt { get; protected set; }
    public string UpdatedBy { get; protected set; } = string.Empty;

    private readonly List<IDomainEvent> _domainEvents = new();
    public IReadOnlyCollection<IDomainEvent> DomainEvents => _domainEvents.AsReadOnly();

    protected void AddDomainEvent(IDomainEvent domainEvent)
    {
        _domainEvents.Add(domainEvent);
    }

    public void ClearDomainEvents()
    {
        _domainEvents.Clear();
    }

    /// <summary>
    /// 标记为逻辑删除
    /// </summary>
    public virtual void SoftDelete(string deletedBy)
    {
        IsDeleted = true;
        UpdatedAt = DateTime.UtcNow;
        UpdatedBy = deletedBy;
    }
}
```

### 4.2 Product聚合根

```csharp
namespace AINC.MDM.Domain.Entities;

/// <summary>
/// 产品主数据聚合根
/// </summary>
public class Product : BaseEntity
{
    public string Name { get; private set; } = string.Empty;
    public long CategoryId { get; private set; }
    public string? Specification { get; private set; }
    public decimal Price { get; private set; }
    public decimal? CostPrice { get; private set; }
    public string? Brand { get; private set; }
    public string? Barcode { get; private set; }
    public DateTime? EffectiveDate { get; private set; }
    public DateTime? ExpiryDate { get; private set; }
    public string? Attributes { get; private set; } // JSON

    protected Product() { }

    /// <summary>
    /// 创建新产品（Draft状态）
    /// </summary>
    public static Product Create(
        string mdmCode, string name, long categoryId,
        decimal price, string createdBy)
    {
        var product = new Product
        {
            MdmCode = mdmCode,
            Name = name,
            CategoryId = categoryId,
            Price = price,
            Status = MasterDataStatus.Draft,
            DataLayer = DataLayer.Bronze,
            CreatedAt = DateTime.UtcNow,
            CreatedBy = createdBy,
            UpdatedAt = DateTime.UtcNow,
            UpdatedBy = createdBy
        };

        product.AddDomainEvent(new MasterDataCreatedEvent("Product", product.Id, mdmCode));
        return product;
    }

    /// <summary>
    /// 更新产品信息
    /// </summary>
    public void Update(string name, decimal price, string? brand, string updatedBy)
    {
        Name = name;
        Price = price;
        Brand = brand;
        Version++;
        UpdatedAt = DateTime.UtcNow;
        UpdatedBy = updatedBy;
    }

    /// <summary>
    /// 提交审批
    /// </summary>
    public void SubmitForApproval(string submittedBy)
    {
        if (Status != MasterDataStatus.Draft)
            throw new InvalidOperationException($"Cannot submit product in {Status} status");

        Status = MasterDataStatus.Submitted;
        Version++;
        UpdatedAt = DateTime.UtcNow;
        UpdatedBy = submittedBy;

        AddDomainEvent(new MasterDataSubmittedEvent("Product", Id, MdmCode));
    }

    /// <summary>
    /// 审批通过
    /// </summary>
    public void Approve(string approvedBy)
    {
        if (Status != MasterDataStatus.Submitted)
            throw new InvalidOperationException($"Cannot approve product in {Status} status");

        Status = MasterDataStatus.Approved;
        Version++;
        UpdatedAt = DateTime.UtcNow;
        UpdatedBy = approvedBy;
    }

    /// <summary>
    /// 发布（变为Gold层）
    /// </summary>
    public void Publish(string publishedBy)
    {
        if (Status != MasterDataStatus.Approved)
            throw new InvalidOperationException($"Cannot publish product in {Status} status");

        Status = MasterDataStatus.Published;
        DataLayer = DataLayer.Gold;
        Version++;
        UpdatedAt = DateTime.UtcNow;
        UpdatedBy = publishedBy;

        AddDomainEvent(new MasterDataPublishedEvent("Product", Id, MdmCode));
    }

    /// <summary>
    /// 驳回
    /// </summary>
    public void Reject(string rejectedBy, string reason)
    {
        if (Status != MasterDataStatus.Submitted)
            throw new InvalidOperationException($"Cannot reject product in {Status} status");

        Status = MasterDataStatus.Draft;
        Version++;
        UpdatedAt = DateTime.UtcNow;
        UpdatedBy = rejectedBy;

        AddDomainEvent(new MasterDataRejectedEvent("Product", Id, MdmCode, reason));
    }

    /// <summary>
    /// 停用
    /// </summary>
    public void Deactivate(string deactivatedBy)
    {
        Status = MasterDataStatus.Inactive;
        Version++;
        UpdatedAt = DateTime.UtcNow;
        UpdatedBy = deactivatedBy;
    }
}
```

### 4.3 CodingRule实体

```csharp
namespace AINC.MDM.Domain.Entities;

/// <summary>
/// 编码规则实体
/// </summary>
public class CodingRule : BaseEntity
{
    public string RuleName { get; private set; } = string.Empty;
    public string EntityType { get; private set; } = string.Empty;
    public string Template { get; private set; } = string.Empty; // e.g. PRD-${yyyyMMdd}-${seq:4}
    public string Prefix { get; private set; } = string.Empty;
    public string? DatePattern { get; private set; }
    public int SeqLength { get; private set; } = 4;
    public bool IsActive { get; private set; } = true;

    /// <summary>
    /// 生成MDM编码
    /// </summary>
    public string GenerateCode(long sequenceValue)
    {
        var datePart = DatePattern switch
        {
            "yyyyMMdd" => DateTime.UtcNow.ToString("yyyyMMdd"),
            "yyyyMM"   => DateTime.UtcNow.ToString("yyyyMM"),
            "yyyy"     => DateTime.UtcNow.ToString("yyyy"),
            _          => ""
        };

        var seqPart = sequenceValue.ToString().PadLeft(SeqLength, '0');

        return datePart != ""
            ? $"{Prefix}-{datePart}-{seqPart}"
            : $"{Prefix}-{seqPart}";
    }
}
```

### 4.4 EF Core DbContext配置

```csharp
namespace AINC.MDM.Infrastructure.Data;

public class MdmDbContext : DbContext
{
    public MdmDbContext(DbContextOptions<MdmDbContext> options) : base(options) { }

    // 主数据
    public DbSet<Product> Products => Set<Product>();
    public DbSet<Dealer> Dealers => Set<Dealer>();
    public DbSet<Organization> Organizations => Set<Organization>();
    public DbSet<Personnel> Personnel => Set<Personnel>();
    public DbSet<Channel> Channels => Set<Channel>();
    public DbSet<SalesTerminal> SalesTerminals => Set<SalesTerminal>();
    public DbSet<SalesStrategy> SalesStrategies => Set<SalesStrategy>();

    // 数据处理
    public DbSet<CodingRule> CodingRules => Set<CodingRule>();
    public DbSet<MatchMergeRecord> MatchMergeRecords => Set<MatchMergeRecord>();
    public DbSet<DataLayerRecord> DataLayerRecords => Set<DataLayerRecord>();
    public DbSet<ScheduleTask> ScheduleTasks => Set<ScheduleTask>();
    public DbSet<ScheduleLog> ScheduleLogs => Set<ScheduleLog>();

    // 版本管理
    public DbSet<VersionSnapshot> VersionSnapshots => Set<VersionSnapshot>();
    public DbSet<VersionChangeLog> VersionChangeLogs => Set<VersionChangeLog>();

    // 数据质量
    public DbSet<QualityRule> QualityRules => Set<QualityRule>();
    public DbSet<QualityResult> QualityResults => Set<QualityResult>();
    public DbSet<QualityTask> QualityTasks => Set<QualityTask>();

    // 集成
    public DbSet<IntegrationSystem> IntegrationSystems => Set<IntegrationSystem>();
    public DbSet<FieldMapping> FieldMappings => Set<FieldMapping>();
    public DbSet<SyncLog> SyncLogs => Set<SyncLog>();
    public DbSet<DataLineage> DataLineages => Set<DataLineage>();

    // 系统管理
    public DbSet<Role> Roles => Set<Role>();
    public DbSet<Permission> Permissions => Set<Permission>();
    public DbSet<AuditLog> AuditLogs => Set<AuditLog>();
    public DbSet<ApiLog> ApiLogs => Set<ApiLog>();

    protected override void OnModelCreating(ModelBuilder modelBuilder)
    {
        // 应用所有IEntityTypeConfiguration
        modelBuilder.ApplyConfigurationsFromAssembly(typeof(MdmDbContext).Assembly);

        // 全局查询过滤器（软删除）
        foreach (var entityType in modelBuilder.Model.GetEntityTypes())
        {
            if (typeof(BaseEntity).IsAssignableFrom(entityType.ClrType))
            {
                modelBuilder.Entity(entityType.ClrType)
                    .HasQueryFilter(ConvertFilterExpression(entityType.ClrType, "IsDeleted"));
            }
        }

        base.OnModelCreating(modelBuilder);
    }

    /// <summary>
    /// 自动更新审计字段
    /// </summary>
    public override Task<int> SaveChangesAsync(CancellationToken cancellationToken = default)
    {
        foreach (var entry in ChangeTracker.Entries<BaseEntity>())
        {
            switch (entry.State)
            {
                case EntityState.Added:
                    entry.Entity.CreatedAt = DateTime.UtcNow;
                    entry.Entity.UpdatedAt = DateTime.UtcNow;
                    break;
                case EntityState.Modified:
                    entry.Entity.UpdatedAt = DateTime.UtcNow;
                    break;
                case EntityState.Deleted:
                    // 转换为软删除
                    entry.State = EntityState.Modified;
                    entry.Entity.SoftDelete("system");
                    break;
            }
        }

        return base.SaveChangesAsync(cancellationToken);
    }
}
```

### 4.5 Product EF配置

```csharp
namespace AINC.MDM.Infrastructure.Data.Configurations;

public class ProductConfiguration : IEntityTypeConfiguration<Product>
{
    public void Configure(EntityTypeBuilder<Product> builder)
    {
        builder.ToTable("md_products", "mdm");

        builder.HasKey(e => e.Id);
        builder.Property(e => e.Id).ValueGeneratedOnAdd();

        builder.Property(e => e.MdmCode)
            .IsRequired()
            .HasMaxLength(50);

        builder.HasIndex(e => e.MdmCode)
            .IsUnique()
            .HasFilter("[is_deleted] = 0");

        builder.Property(e => e.Name)
            .IsRequired()
            .HasMaxLength(200);

        builder.Property(e => e.Price)
            .HasColumnType("decimal(18,2)")
            .IsRequired();

        builder.Property(e => e.CostPrice)
            .HasColumnType("decimal(18,2)");

        builder.Property(e => e.Status)
            .IsRequired()
            .HasMaxLength(20)
            .HasConversion<string>();

        builder.Property(e => e.DataLayer)
            .IsRequired()
            .HasMaxLength(20)
            .HasConversion<string>();

        builder.Property(e => e.Attributes)
            .HasColumnType("nvarchar(max)");

        // CHECK约束
        builder.HasCheckConstraint("CK_products_price", "[price] > 0");
        builder.HasCheckConstraint("CK_products_cost_price", "[cost_price] IS NULL OR [cost_price] >= 0");
    }
}
```

---

## 5. API详细设计

### 5.1 统一响应格式

```csharp
namespace AINC.MDM.Application.DTOs;

/// <summary>
/// 统一API响应包装
/// </summary>
public class ApiResponse<T>
{
    public int Code { get; set; }
    public string Message { get; set; } = string.Empty;
    public T? Data { get; set; }
    public string RequestId { get; set; } = string.Empty;
    public DateTime Timestamp { get; set; } = DateTime.UtcNow;

    public static ApiResponse<T> Success(T data, string message = "操作成功")
        => new() { Code = 200, Message = message, Data = data };

    public static ApiResponse<T> Fail(int code, string message)
        => new() { Code = code, Message = message };
}

/// <summary>
/// 分页响应
/// </summary>
public class PagedResponse<T>
{
    public List<T> Items { get; set; } = new();
    public int TotalCount { get; set; }
    public int PageNumber { get; set; }
    public int PageSize { get; set; }
    public int TotalPages => (int)Math.Ceiling(TotalCount / (double)PageSize);
}
```

### 5.2 上游同步API

```csharp
namespace AINC.MDM.Api.Controllers;

[ApiController]
[Route("api/v1/external")]
[Authorize(Policy = "SystemToken")]
public class ExternalApiController : ControllerBase
{
    private readonly IMasterDataService _masterDataService;
    private readonly ILogger<ExternalApiController> _logger;

    public ExternalApiController(
        IMasterDataService masterDataService,
        ILogger<ExternalApiController> logger)
    {
        _masterDataService = masterDataService;
        _logger = logger;
    }

    /// <summary>
    /// 上游数据同步（支持幂等）
    /// </summary>
    [HttpPost("sync")]
    [ServiceFilter(typeof(IdempotentFilter))]
    public async Task<ApiResponse<SyncResultDto>> Sync(
        [FromBody] SyncRequestDto request,
        [FromHeader(Name = "X-Request-Id")] string requestId)
    {
        _logger.LogInformation(
            "Received sync request from {System}, dataType={DataType}, requestId={RequestId}",
            request.SystemCode, request.DataType, requestId);

        var result = await _masterDataService.SyncFromUpstreamAsync(
            request.SystemCode,
            request.DataType,
            request.Data,
            User.Identity?.Name ?? "system");

        return ApiResponse<SyncResultDto>.Success(result, "同步成功");
    }

    /// <summary>
    /// 下游数据查询
    /// </summary>
    [HttpGet("query")]
    public async Task<ApiResponse<PagedResponse<object>>> Query(
        [FromQuery] string dataType,
        [FromQuery] string? keyword,
        [FromQuery] string? status,
        [FromQuery] int pageNumber = 1,
        [FromQuery] int pageSize = 20)
    {
        var result = await _masterDataService.QueryForDownstreamAsync(
            dataType, keyword, status, pageNumber, pageSize);

        return ApiResponse<PagedResponse<object>>.Success(result);
    }
}
```

---

## 6. 业务流程详细设计

### 6.1 数据分层流转（Mermaid序列图）

```mermaid
sequenceDiagram
    participant Upstream as 上游系统
    participant API as ExternalApi
    participant Service as DataProcessingService
    participant Databricks as Databricks
    participant DB as Azure SQL
    participant Quality as QualityService
    participant Approval as ApprovalService
    participant SB as Service Bus
    participant Downstream as 下游系统

    Upstream->>API: POST /sync (原始数据)
    API->>Service: 接收数据
    Service->>DB: 写入Bronze层
    Service->>Databricks: 触发ETL处理
    Databricks->>Databricks: 数据清洗
    Databricks->>Databricks: 编码规则应用
    Databricks->>Databricks: 匹配合并
    Databricks->>DB: 写入Silver层
    Quality->>DB: 质量规则检测
    Quality-->>DB: 记录检测结果
    DB-->>Approval: 状态=Submitted
    Approval->>Approval: 人工审批
    Approval->>DB: 状态=Published, DataLayer=Gold
    DB->>SB: 发布MasterDataPublishedEvent
    SB->>Downstream: 推送变更通知
    Downstream-->>SB: ACK确认
```

### 6.2 审批发布流程

```mermaid
sequenceDiagram
    participant Admin as 数据管理员
    participant API as MDM API
    participant DB as Azure SQL
    participant Notify as 通知服务
    participant Approver as 审批人员
    participant SB as Service Bus

    Admin->>API: 创建产品(Draft)
    API->>DB: INSERT product
    Admin->>API: POST /submit
    API->>DB: UPDATE status=Submitted
    API->>DB: INSERT version_snapshot
    API->>Notify: 发送审批通知
    Notify->>Approver: 邮件/钉钉通知
    Approver->>API: 查看DiffViewer
    Approver->>API: POST /approve
    API->>DB: UPDATE status=Approved→Published
    API->>DB: UPDATE data_layer=Gold
    API->>DB: INSERT audit_log
    API->>SB: Publish(MasterDataPublishedEvent)
    SB-->>API: 发布成功
```

---

## 7. 前端详细设计

### 7.1 主数据列表页（Vue 3 Composition API）

```vue
<template>
  <div class="master-data-page">
    <SearchBar
      v-model:keyword="filters.keyword"
      v-model:status="filters.status"
      v-model:category="filters.category"
      @search="handleSearch"
      @reset="handleReset"
    />

    <DataTable
      :data="store.items"
      :loading="store.loading"
      :pagination="store.pagination"
      :columns="columns"
      @page-change="handlePageChange"
      @sort-change="handleSortChange"
    >
      <template #actions="{ row }">
        <el-button size="small" @click="handleView(row)">查看</el-button>
        <el-button size="small" type="primary" @click="handleEdit(row)">编辑</el-button>
        <el-button
          v-if="row.status === 'Draft'"
          size="small"
          type="success"
          @click="handleSubmit(row)"
        >提交审批</el-button>
      </template>
    </DataTable>

    <ApprovalForm
      v-model:visible="approvalVisible"
      :entity="currentEntity"
      @submit="handleApprovalSubmit"
    />
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useMasterDataStore } from '@/stores/masterdata'
import SearchBar from '@/components/common/SearchBar.vue'
import DataTable from '@/components/common/DataTable.vue'
import ApprovalForm from '@/components/common/ApprovalForm.vue'

const store = useMasterDataStore()
const approvalVisible = ref(false)
const currentEntity = ref<any>(null)

const filters = reactive({
  keyword: '',
  status: '',
  category: ''
})

const columns = [
  { prop: 'mdmCode', label: 'MDM编码', width: 180 },
  { prop: 'name', label: '名称', minWidth: 200 },
  { prop: 'category', label: '分类', width: 120 },
  { prop: 'price', label: '价格', width: 120 },
  { prop: 'status', label: '状态', width: 100 },
  { prop: 'dataLayer', label: '数据层', width: 100 },
  { prop: 'updatedAt', label: '更新时间', width: 180 }
]

onMounted(() => {
  store.fetchItems('product')
})

const handleSearch = () => {
  store.pagination.pageNumber = 1
  store.fetchItems('product')
}

const handleReset = () => {
  filters.keyword = ''
  filters.status = ''
  filters.category = ''
  handleSearch()
}

const handlePageChange = (page: number) => {
  store.pagination.pageNumber = page
  store.fetchItems('product')
}

const handleSortChange = ({ prop, order }: any) => {
  store.pagination.sortBy = prop
  store.pagination.sortOrder = order
  store.fetchItems('product')
}

const handleView = (row: any) => {
  // 跳转到详情页
}

const handleEdit = (row: any) => {
  // 打开编辑弹窗
}

const handleSubmit = (row: any) => {
  currentEntity.value = row
  approvalVisible.value = true
}

const handleApprovalSubmit = async () => {
  await store.submitForApproval('product', currentEntity.value.id)
  approvalVisible.value = false
}
</script>
```

### 7.2 路由+守卫

```typescript
// router/guards.ts
import router from './index'
import { useAuthStore } from '@/stores/auth'

router.beforeEach(async (to, from, next) => {
  const authStore = useAuthStore()

  // 白名单页面直接通过
  if (to.meta.public) {
    return next()
  }

  // 检查登录状态
  if (!authStore.isAuthenticated) {
    return next({ name: 'Login', query: { redirect: to.fullPath } })
  }

  // 检查权限
  if (to.meta.permission) {
    const hasPermission = authStore.hasPermission(to.meta.permission as string)
    if (!hasPermission) {
      return next({ name: 'Forbidden' })
    }
  }

  next()
})
```

---

## 8. Azure集成详细设计

### 8.1 Azure AD集成

```csharp
// Infrastructure/External/AzureAdClient.cs
namespace AINC.MDM.Infrastructure.External;

public class AzureAdClient
{
    private readonly ConfidentialClientApplication _app;

    public AzureAdClient(IConfiguration config)
    {
        _app = ConfidentialClientApplicationBuilder
            .Create(config["AzureAd:ClientId"])
            .WithClientSecret(config["AzureAd:ClientSecret"])
            .WithAuthority($"https://login.microsoftonline.com/{config["AzureAd:TenantId"]}")
            .Build();
    }

    public async Task<AuthenticationResult> AuthenticateAsync(string code, string redirectUri)
    {
        return await _app.AcquireTokenByAuthorizationCode(
            new[] { "User.Read" }, code)
            .WithRedirectUri(redirectUri)
            .ExecuteAsync();
    }
}
```

### 8.4 Azure Service Bus集成

```csharp
// Infrastructure/External/ServiceBusPublisher.cs
namespace AINC.MDM.Infrastructure.External;

public class ServiceBusPublisher
{
    private readonly ServiceBusClient _client;
    private readonly ServiceBusSender _sender;

    public ServiceBusPublisher(IConfiguration config)
    {
        _client = new ServiceBusClient(config["ServiceBus:ConnectionString"]);
        _sender = _client.CreateSender("mdm.masterdata.changes");
    }

    public async Task PublishMasterDataEventAsync(MasterDataEvent @event)
    {
        var message = new ServiceBusMessage(JsonSerializer.Serialize(@event))
        {
            ContentType = "application/json",
            Subject = @event.EventType,
            CorrelationId = @event.EntityType,
            MessageId = Guid.NewGuid().ToString()
        };

        // 添加CloudEvents属性
        message.ApplicationProperties.Add("ce-type", @event.EventType);
        message.ApplicationProperties.Add("ce-source", "mdm-system");
        message.ApplicationProperties.Add("ce-time", DateTime.UtcNow.ToString("o"));

        await _sender.SendMessageAsync(message);
    }
}
```

### 8.5 Databricks集成（Python Notebook）

```python
# Bronze-to-Silver Processing Notebook
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, trim, upper, current_timestamp

spark = SparkSession.builder.appName("MDM_Bronze_to_Silver").getOrCreate()

# 读取Bronze层数据
bronze_df = spark.read.format("delta") \
    .load("abfss://bronze@storage.dfs.core.windows.net/products")

# 数据清洗
silver_df = bronze_df \
    .filter(col("is_deleted") == False) \
    .withColumn("name", trim(col("name"))) \
    .withColumn("brand", upper(trim(col("brand")))) \
    .withColumn("price", col("price").cast("decimal(18,2)")) \
    .withColumn("updated_at", current_timestamp()) \
    .withColumn("data_layer", lit("Silver"))

# 写入Silver层
silver_df.write.format("delta") \
    .mode("overwrite") \
    .save("abfss://silver@storage.dfs.core.windows.net/products")

print(f"Processed {silver_df.count()} records from Bronze to Silver")
```

---

## 9. 安全详细设计

### 9.1 JWT签发与验证

```csharp
// Infrastructure/Security/JwtService.cs
namespace AINC.MDM.Infrastructure.Security;

public class JwtService
{
    private readonly IConfiguration _config;

    public JwtService(IConfiguration config)
    {
        _config = config;
    }

    public string GenerateAccessToken(string userId, string[] roles, string[] permissions)
    {
        var claims = new List<Claim>
        {
            new(ClaimTypes.NameIdentifier, userId),
            new(JwtRegisteredClaimNames.Jti, Guid.NewGuid().ToString()),
            new(JwtRegisteredClaimNames.Iat, DateTimeOffset.UtcNow.ToUnixTimeSeconds().ToString(), ClaimValueTypes.Integer64)
        };

        foreach (var role in roles)
            claims.Add(new Claim(ClaimTypes.Role, role));

        foreach (var perm in permissions)
            claims.Add(new Claim("permission", perm));

        var key = new SymmetricSecurityKey(
            Encoding.UTF8.GetBytes(_config["Jwt:SecretKey"]!));

        var token = new JwtSecurityToken(
            issuer: _config["Jwt:Issuer"],
            audience: _config["Jwt:Audience"],
            claims: claims,
            expires: DateTime.UtcNow.AddHours(1),
            signingCredentials: new SigningCredentials(key, SecurityAlgorithms.HmacSha256));

        return new JwtSecurityTokenHandler().WriteToken(token);
    }

    public string GenerateRefreshToken()
    {
        return Convert.ToBase64String(RandomNumberGenerator.GetBytes(64));
    }
}
```

### 9.3 数据脱敏

```csharp
// Infrastructure/Security/DataMasker.cs
namespace AINC.MDM.Infrastructure.Security;

public static class DataMasker
{
    /// <summary>
    /// 手机号脱敏: 13812345678 → 138****5678
    /// </summary>
    public static string MaskPhone(string phone)
    {
        if (string.IsNullOrEmpty(phone) || phone.Length != 11)
            return phone;
        return phone[..3] + "****" + phone[^4..];
    }

    /// <summary>
    /// 身份证脱敏: 310101199001011234 → 310***********1234
    /// </summary>
    public static string MaskIdCard(string idCard)
    {
        if (string.IsNullOrEmpty(idCard) || idCard.Length < 8)
            return idCard;
        return idCard[..3] + new string('*', idCard.Length - 7) + idCard[^4..];
    }

    /// <summary>
    /// 银行卡脱敏: 6222021234567890 → **** **** **** 7890
    /// </summary>
    public static string MaskBankCard(string bankCard)
    {
        if (string.IsNullOrEmpty(bankCard) || bankCard.Length < 4)
            return bankCard;
        return "**** **** **** " + bankCard[^4..];
    }
}
```

---

## 10. 测试策略

### 10.1 单元测试（xUnit）

```csharp
// Tests/Unit/CodingRuleServiceTests.cs
public class CodingRuleServiceTests
{
    [Fact]
    public async Task GenerateCode_ShouldReturnUniqueCode()
    {
        // Arrange
        var mockRepo = new Mock<ICodingRuleRepository>();
        mockRepo.Setup(r => r.GetNextSequenceAsync("product"))
            .ReturnsAsync(1L);

        var rule = new CodingRule
        {
            Prefix = "PRD",
            DatePattern = "yyyyMMdd",
            SeqLength = 4
        };

        var service = new CodingRuleService(mockRepo.Object);

        // Act
        var code1 = await service.GenerateCodeAsync(rule);
        var code2 = await service.GenerateCodeAsync(rule);

        // Assert
        Assert.Matches(@"^PRD-\\d{8}-\\d{4}$", code1);
        Assert.NotEqual(code1, code2);
    }

    [Theory]
    [InlineData(MasterDataStatus.Draft, MasterDataStatus.Submitted, true)]
    [InlineData(MasterDataStatus.Submitted, MasterDataStatus.Submitted, false)]
    [InlineData(MasterDataStatus.Published, MasterDataStatus.Submitted, false)]
    public void Product_CanSubmitForApproval_FromDraftOnly(
        MasterDataStatus fromStatus, MasterDataStatus toStatus, bool shouldSucceed)
    {
        // Arrange
        var product = CreateProductWithStatus(fromStatus);

        // Act & Assert
        if (shouldSucceed)
        {
            product.SubmitForApproval("test_user");
            Assert.Equal(toStatus, product.Status);
        }
        else
        {
            Assert.Throws<InvalidOperationException>(
                () => product.SubmitForApproval("test_user"));
        }
    }
}
```

### 10.2 集成测试

| 场景 | 验证内容 | 工具 | 前置条件 |
|------|----------|------|----------|
| 上游同步→发布→下游通知 | 端到端数据流转 | Postman + Newman | 系统运行中 |
| 审批流程完整链路 | 创建→提交→审批→发布 | 自动化脚本 | 测试数据就绪 |
| 版本回滚完整链路 | 快照→回滚→验证 | 自动化脚本 | 历史快照存在 |
| API幂等性 | 重复请求不产生重复数据 | Postman | - |

### 10.3 E2E测试

| 场景 | 步骤 | 验证点 | 工具 |
|------|------|--------|------|
| 产品上新全流程 | 1.登录 2.创建产品 3.提交审批 4.审批通过 5.查看发布状态 | 状态正确流转，下游收到通知 | Playwright |
| 数据质量整改 | 1.触发质量检测 2.查看不合格项 3.整改 4.复检 | 整改闭环完成 | Playwright |
| 版本回滚 | 1.查看版本历史 2.选择历史版本 3.回滚 4.验证数据 | 数据恢复到历史状态 | Playwright |

---

**文档编制完成日期**: {date}
**文档编制单位**: [编制单位]
"""


class DocsAgent(BaseAgent):
    name = "docs_agent"
    system_prompt_template = _SYSTEM_PROMPT_ZH

    def build_user_prompt(self, context: AgentContext) -> str:
        parts = []
        if context.idea:
            parts.append(f"产品想法: {context.idea}")
        if context.incremental_idea and context.incremental_idea != context.idea:
            self._append_context(parts, "新增需求/变更", context.incremental_idea)
        self._append_context(parts, "用户需求说明（URS）", context.urs, max_len=1500)
        self._append_context(parts, "产品需求文档（PRD）", context.prd, max_len=2000)
        self._append_context(parts, "功能规格说明（FSD）", context.fsd, max_len=2000)
        self._append_context(parts, "概要设计说明（HLD）", context.hld, max_len=3000)
        prev = context.previous_docs.get(self.name)
        if prev:
            self._append_context(parts, "上一版本 LLD 参考", prev, max_len=3000)
        return "\n\n".join(parts) if parts else context.idea

    def run(self, context: AgentContext) -> str:
        response = super().run(context)
        context.lld = response
        return response
