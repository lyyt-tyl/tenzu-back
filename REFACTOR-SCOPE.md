# REFACTOR-SCOPE.md

软件工程 · 第 1 周 · 交付物 1
代码库：BIRU-Scop/tenzu-back（fork：lyyt-yl/tenzu-back）　本地：D:\DESKTOP\rjgc\tenzu-back
结构化制品：docs/agent/api/repo/

## 一、选定区域及其引用位置

靶点：用户/认证模块的序列化层（候选区域 1，重构类型：将散落的序列化逻辑收敛为显式的 contracts.yaml 定义）。

- repo-inventory.yaml（artifact_id: repo:repo-inventory）：dir:src/users、dir:src/auth、dir:src/base、entry:api（NinjaAPI /api/v1）、command:task-test、config:pytest-ini
- architecture.yaml（artifact_id: repo:architecture）：component:users、component:auth、component:base、component:configurations；architecture.boundaries.http_api；evidence ev:api、ev:conf-auth
- data-model.yaml：serialized_formats.rest-envelope（{data: ...} 包装、camelCase 别名、UUID base64url、文件字段绝对 URL）
- invariants.yaml：invariant:email-lowercase、invariant:user-identity-unique、invariant:user-username-format、invariant:uuidv7-primary-keys、invariant:jwt-rotate-blacklist
- dependency-rules.yaml：rule-api-to-services、rule-shared-no-domain
- testing-strategy.yaml：coverage_gaps.contract-e2e、known_blockers.integration-unit-excluded
- 涉及代码：src/users/serializers/、src/users/api/、src/base/serializers.py；现有测试：src/tests/users/

## 二、打算修改什么、不修改什么

改：

1. 把 src/users/serializers/ 与 src/users/api/ 中散落的响应 schema 收敛为 contracts.yaml 显式条目，逐字段登记名称、类型、别名、必填性，并标注代码位置与 evidence ID。
2. 按 rest-envelope 统一 {data: ...} 包装、camelCase 别名、UUID base64url、文件字段绝对 URL，消除重复定义。
3. 新增显式规则：password 及密码哈希等内部字段不得以明文或任何形式出现在序列化输出中。

不改：数据库模型与 migration、认证流程、JWT 签发/刷新/黑名单、LDAP 与 allauth 适配器、路由、权限框架、service / repository 业务逻辑、其他模块，以及与声明范围无关的顺手改动。invariants.yaml 中 invariant:email-lowercase、invariant:user-identity-unique、invariant:user-username-format、invariant:uuidv7-primary-keys、invariant:jwt-rotate-blacklist 标记为「禁止变更」，Agent 不得放宽；如需放宽须作为显式设计决策提交教师审核。任何代码变更在 commit message 中注明关联的 contracts.yaml / architecture.yaml 条目 ID。

## 三、初步验证策略（计划）

本节为第 1 周计划；契约测试、对比脚本及其运行日志与快照将于第 2 周中作为交付物 2 提交。

现有基线：task test 运行记录 1555 passed / 8 failed / 1254 warnings。8 个失败为 Node/BlockNote 子进程被系统终止（code -15）及其连带用例，属本地环境既有失败，与本靶点无关；重构前后保持同一失败集合即视为行为等价。

1. 契约测试（新增）：对 /api/v1 用户/认证端点写输入/输出对，只断言状态码与 JSON 字段名、类型、值，不依赖内部实现；含反例断言：不得出现新增字段、不得出现 password / 哈希 / 内部字段。放 src/tests/users/。
2. 对比脚本（新增）：对同一组请求（登录、获取当前用户、用户搜索、删除信息查询）记录重构前后状态码与 JSON，逐字段 diff，为空即通过；脚本与两组快照一并提交，可复现。
3. 回归：task test 全量重跑，通过数与失败集合不变；显式补跑被 pytest.ini 忽略的 integration / unit 套件。
4. 校验与审查：/validate-structured-docs 确认制品与代码一致；人工检查无「只改测试断言不改实现」、序列化输出无新增字段、rule-api-to-services 未被违反。

## 附录：第 1 周前置准备记录

- Fork：github.com/lyyt-yl/tenzu-back；按 INSTALL.md 以 Docker Compose 启动 dev-env，服务健康检查通过
- 测试套件：task test 可运行，1555 passed（详见第三节）
- 工具：pi install npm:pi-agent-codebase-workflows
- 侦察工作流：/recon-02-architecture、/recon-03-data-invariants、/recon-04-dependency-rules、/recon-10-risk-tests
- 生成制品：docs/agent/api/repo/ 下 architecture.yaml、data-model.yaml、invariants.yaml、dependency-rules.yaml、design-issues.yaml、testing-strategy.yaml、repo-inventory.yaml
