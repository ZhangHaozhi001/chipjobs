# ChipJobs — 提交前精品化复检记录（TapeOut Accelerate）

> 起因：用户亲令「这种花钱的你给我好好检查优化，做成精品」+ 纠正「1 OKB = 约 $72 USD，
> 不是小钱」。本轮**只核查与优化，未部署、未签名、未花钱**。
> 口径：OKB 价格按提交包既定口径 $73/USD（2026-12-05 用户确认约 $72–73）。
> 用户钱包：`0x333333386231bad0d5c1819205adeaf3c62df7da`（X Layer, chainId 196）。

---

## 第 1 轮（2026-12-05 09:3x–09:5x CST）：花费测算 + 链上实况 + 材料终审

### 1. 链上实况（双 RPC 共识：rpc.xlayer.tech + xlayerrpc.okx.com，两边读数一致）

测量时间：2026-12-05 约 09:35 CST（区块 77,665,149 / 77,665,153）。

| 项 | 实测 | 与旧材料对照 |
|---|---|---|
| 用户余额 | **0.014883284 OKB**（14,883,284,000,000,000 wei） | 与任务书口径 0.0149 一致 |
| gasPrice | 20,000,001 wei（≈0.02 gwei） | X Layer gas 极低 |
| factory.cpuCount | **485** | ⚠️ 提交包 §6 写的 435（2026-11-20）已过时，见下方改动 |
| factory.cpuAt(0) | `0x839bdD6fa7A66416A609A735e11DE5411B98574e` | 与旧记录一致 |
| factory.isCPU(cpuAt(0)) | true | 工厂在营 ✓ |
| CPU 0 名称 | "OnlyTestXLayer" | 一致 |
| CPU 0 nextId | 119（已铸电路 118 个） | 2026-10-23 第三方快照为 103 个，持续在产 |
| ChipJobsEscrow.FEE_BPS | 500 / 10,000 = **5%**（合约常量实读） | §2/§3 的 95/5 口径属实 ✓ |

脚本：`scripts/recheck-gas-mainnet.js`、`scripts/recheck-cpu-price.js`（只读）。

### 2. 花费精确测算

方法：
- 部署：主网 `eth_estimateGas` 模拟从用户地址部署（bytecode + constructor(factory, feeRecipient=用户地址)），双 RPC 同值 **1,171,139 gas**；本地 ganache 实部署 gasUsed 1,160,759，互证（差 0.9%）。
- 发单/领单/取消/退款：托管合约尚未部署，主网无法直接 estimate；用本地 ganache 跑完整旅程实测 gasUsed（与项目自身 demo 同法：接口一致的 Mock 工厂/CPU）。主网真实工厂 + 真实 ERC-721 的外部调用比 Mock 略贵，下表已按 +30% 冗余列上限。
- 单价：gasPrice 实测 0.02 gwei；钱包实际扣费以钱包给的 gasPrice 为准，若钱包默认更高，下表「冗余上限」列已按 gas 用量 +30% 估，gasPrice 风险另注。

| 步骤 | gas（实测/估算） | gas（+30% 冗余） | 费用 OKB（冗余口径） | 折 USD |
|---|---|---|---|---|
| 部署 ChipJobsEscrow | 1,171,139（主网 estimate） | 1,522,481 | 0.0000304 | $0.0022 |
| 发单 postBounty（锁 0.01 OKB 赏金） | 151,012（本地实测） | 196,316 | 0.0000039 | $0.0003 |
| 领单 submitAndClaim | 114,551（本地实测） | 148,916 | 0.0000030 | $0.0002 |
| （可选）取消 cancel | 65,609 | 85,291 | 0.0000017 | $0.0001 |
| （可选）退款 refundExpired | 67,145 | 87,289 | 0.0000017 | $0.0001 |
| **gas 合计（部署+发单+领单）** | — | — | **≈ 0.0000374 OKB** | **≈ $0.003** |

赏金本身不是消耗：合约**没有**「发单人≠领单人」限制（源码实读 submitAndClaim 只校验电路归属）。
演示由用户同一钱包自发自领时，0.01 OKB 全额回流（95% 以 solver 身份 + 5% 以 feeRecipient 身份，
两者都是用户自己）。**全程净花费 = gas ≈ 0.00004 OKB（约 $0.003），外加流片成本（见第 3 节）。**

余额充足性（第 2 轮复算修正）：现有 0.014883284 OKB 覆盖「0.01 赏金锁定 + 全部 gas」
的 **1.48 倍**，锁单+gas 后余 0.0048459 OKB。**gas 与赏金部分不需要再转入 OKB，
更不需要 1 OKB**；提交包 §7 第 1 步原写「suggested: deploy gas + 1 OKB bounty」
是高估约 100 倍，已改（见第 5 节）。
⚠️ 但流片部分单独看：余量 0.00485 OKB 按全网中位单价 0.00066 OKB/晶体管只够约 7 个
晶体管，从零搭 8 位比较器（约 100–200 个）需 0.066–0.132 OKB，**不够**。
流片到底花多少取决于所选处理器的实际单价——已定案为**未核实项**（追踪过程与
兜底路线见第 3 节）：若选到免费或极低价处理器（如头部一家 0.000001/个），全程无忧；
若按中位价全自搭，须改用免费处理器、缩小演示电路，或小额补入（差额量级
0.05–0.12 OKB ≈ $4–9，不是 $72）。部署本身只花 $0.002、不受此项影响；
卡点只在流片签名前——先报数、再签。

注：gasPrice 若被钱包拉高（例如 1 gwei，即实测的 50 倍），全程 gas 也仅约 0.0019 OKB（约 $0.14），
仍在余额内。真正的大头只有流片的元件价格。

### 3. tapeout.net 流片收费（演示电路）

机制（一手/链上实证）：
- 处理器 = 一家「店」：开店费 0.0066 OKB（与我们无关，我们用现成处理器）；店主自定**每晶体管价格**，
  用户在画布上搭电路 → 点 Tape Out → 烧掉所用晶体管（ERC-1155 元件）铸出电路 NFT（ERC-721）。
  （机制来源：tapeout.net 官网画布说明的二手转述 + 链上结构实读：CPU 合约 = ERC-721、nextId 递增铸造。）
- 第三方全链普查（openwitness，2026-10-23 区块 74,007,424 快照，389 个处理器）：
  每晶体管价格**中位数 0.00066 OKB**；358 家收费、31 家免费；头部三家价格 0.0005 / 0.00066 / 0.000001 OKB。
- 8 位比较器元件量：画布可把现成电路当黑盒拼装，不必从 NAND 从零搭；按从零搭的保守估算约
  100–200 个晶体管（1 位比较器约 15–20 门 × 8 位 + 等值链）。

CPU 0 确切单价 = **未核实项**（不猜，定案如下）：
- 追踪过程：CPU 合约为代理合约、无公开价格 getter（常见函数名逐个 eth_call 探测均 revert）；
  OKX 公开 RPC 的 eth_getLogs 范围上限仅 100 块，稀疏铸造事件无法扫；
  tapeout.net 自家 RPC 经本机降速出口多次超时未取到数。二分定位铸造区块方案因归档调用
  过慢中途放弃。以上均如实记录，未用估算冒充实测。
- 可下结论的边界：①流片**不是免费就是按晶体管计价**，价格由所选处理器店主自定；
  ②全网中位 0.00066 OKB/个、约 8% 处理器免费、最低 0.000001 OKB/个（2026-10-23 普查）；
  ③流片交易的 gas 与其他 X Layer 交易同量级（0.02 gwei 下可忽略，≤约 0.0001 OKB）；
  ④画布在点 Tape Out 签名**之前**会显示本次消耗与价格（GO-NOGO 既定口径「先报数再动」），
  号主执行时以页面实价为准、超预算就停。
- 兜底路线（按优先级）：a) 优先在画布里选**免费或低价处理器**完成同一演示（485 个可选，
  演示电路不必非用 CPU 0——发单时把 bounty 的 cpuIndex 指向实际流片的处理器即可）；
  b) 缩小演示电路（用画布现成电路当黑盒拼装，晶体管数可压到几十以内）；
  c) 仍不够时小额补入 0.05–0.12 OKB（约 $4–9 USD），**须先报用户点头**，不许直接动。

### 4. 官方提交入口与表单（2026-12-05 复核，一手 = web3.okx.com 官方活动页）

- 入口：官方活动页的 submission form（多家目录一致称 Google Form，从 Build X 活动页进入）；
  **表单逐字段清单未拿到**——活动页抓取文本不含表单 URL，目录站只给要素级口径。
  → 未核实项：提交当天打开表单现场核对，提交包已按官方要素备齐（见下）。
- 官方硬性要素（活动页 Requirements + 条款第 4 条）：
  - 项目描述必须讲清：产品/服务、目标用户及触达方式、收入模型、用户为何付费并留存。→ §2 四段正好全覆盖 ✓
  - 电路类项目：**处理器合约地址 + 电路 ID** 必交 → 对应 §4「Demo circuit」占位（流片后回填）。
  - 网站/App/工具类：访问链接 + 说明用了哪些 TapeOut 生态能力 → §4 网站链接 + §3 全段 ✓
  - 演示视频：评分标准单列一项，**推荐** ≤3 分钟（覆盖问题、核心功能、目标用户与商业模式、
    TapeOut 用法）——不是必填，但计分。§5 脚本六镜正好覆盖全部要点 ✓
  - 截止：2026-12-07 23:59 UTC（暂定，活动页确认制）→ §包首行口径一致 ✓

### 5. 材料终审与已做改动（第 1 轮）

链接实测（2026-12-05）：
- GitHub 仓库 https://github.com/ZhangHaozhi001/chipjobs ：HTTP 200，API 确认 **public**，
  最后推送 2026-11-18 ✓
- https 站点 …/chipjobs/tapekit-site/ ：200 ✓；根路径 …/chipjobs/ ：200（跳转 tapekit-site）✓
- DeWEB bundle：重建后 manifest SHA-256 **7/7 全对**、字节数全对 ✓

数字一致性：
- 工厂地址、cpuAt(0)、95/5：与链上实况一致 ✓
- ⚠️ cpuCount：§6 写 427（11-18）/435（11-20），现已 **485** → 已改 §6（见下）。
- ⚠️ DEPLOY-PRECHECK 写 bytecode 5,414 B，artifact 实测 **5,415 B**（10,830 hex 字符）→ 已改预检包。
- 测试：本轮重跑 `npm test` fail 0（12/12）✓；本地 gas 旅程全程跑通 ✓

改动清单（已落盘）：
1. SUBMISSION-PACKAGE §7 第 1 步：删「1 OKB bounty」建议，改为实测口径
   （现有余额 0.0149 OKB 已够：0.01 赏金 + 全程 gas ≈ 0.00004，勿再转入）。
2. SUBMISSION-PACKAGE §6：cpuCount 证据行追加 2026-12-05 实测 485（双 RPC），保留历史读数链。
3. SUBMISSION-PACKAGE §2：「(processor index, #ID)」改为「(processor index, circuit ID)」（评委视角去占位符话术）。
4. DEPLOY-PRECHECK：bytecode 5,414 B → 5,415 B；部署 gas 补主网 estimate 实测 1,171,139。

---

## 第 2 轮（2026-12-05 09:5x–10:0x CST）：评委视角通读 + 花费表独立复算

换角度做了三件事：

1. **花费表独立复算**（python 另算一遍，不沿用第 1 轮手写数字）：
   部署 0.0000304 / 发单 0.0000039 / 领单 0.0000030 / 合计 0.0000374 OKB ≈ $0.0027，
   与第 1 轮表一致（合计末位 373→374 已修正）。复算中发现并修正两处：
   余额覆盖比 1.35 倍 → **1.48 倍**；「算上流片也够」的旧结论**撤回**——流片充足性
   取决于所选处理器单价，未核实前不下结论（见第 3 节定案与兜底路线）。
2. **评委视角通读 §2–§4 定稿**：对照官方评分四项（用户价值与商业潜力 / 创新 /
   生态整合 / 产品完成度与体验）+ 描述四要素逐项核——四要素全覆盖、生态整合段
   （工厂/cpuAt/ownerOf/DeWEB/TapeKit）具体不空泛、「主网写路径未部署」的现状在
   §2 末段如实交代（mocks 验证 + 只读主网），无夸大表述。占位符话术已清
   （「#ID」→「circuit ID」）。剩余 ⟦USER⟧ 占位均为执行后回填项（escrow 地址、
   电路号、tape:// 名、视频 URL），位置与格式已就位。
3. **官方口径再核**：截止 2026-12-07 23:59 UTC（暂定）与包首行一致；视频是
   评分项非必填，与 §5 按「必做精品」准备不冲突（做了只加分）。

第 2 轮结论：材料已改无可改；钱的口径已全部换成实测数；唯一悬项 = CPU 0 流片
单价（未核实，兜底路线已备，执行时先报数再动）。

---

## 号主执行清单（最少步数版，全程约 15–25 分钟 + 录视频时间）

> 前提：钱包 `0x3333…f7da` 现有 0.014883284 OKB，**不用再转钱**。
> 每步花费已含 gas（0.02 gwei 实测价，钱包价更高也仍可忽略）。

| # | 号主动作 | 花费 | 备注 |
|---|---|---|---|
| 1 | 在我给的部署页连接钱包、确认部署 ChipJobsEscrow（参数已预填：factory `0x1f09…760761`、feeRecipient=本人地址），把部署出的合约地址发我 | ≈0.00003 OKB（$0.002） | 我随即把地址接线进站点并回读验证 |
| 2 | 打开 tapeout.net 画布、连钱包，选一个处理器（优先免费/低价），搭 8 位比较器示例电路（或用现成电路黑盒拼装），**先看页面报价、截图发我确认**，再点 Tape Out 签名；把（处理器序号, 电路 #ID）发我 | 元件价以页面为准（免费处理器 = 仅 gas ≈$0.001；中位价全自搭约 0.066–0.132 OKB，超余额时先停、等我换路线） | 这是唯一价格未定项，必须先报数再签 |
| 3 | 在 ChipJobs 站点（我给的 `?escrow=` 链接）发一单 0.01 OKB 演示悬赏（规格指向第 2 步电路），再以同一钱包点提交领单 | gas ≈0.00001 OKB；0.01 OKB 全额回流本人（95%+5%） | 一条龙演示证据，净花费≈0 |
| 4 | 按 §5 脚本录 ≤3 分钟视频（我方可代录屏，号主只需配合第 1–3 步的签名画面），上传 YouTube 不公开，把链接发我 | $0 | 也可号主自己录 |
| 5 | （可选）DeWEB 发布：TapeKit 里对 bundle 发布签名一次，把 tape:// 名发我 | gas 级别，约 $0.001 | 不做不扣分主项，做了加生态整合分 |
| 6 | 打开官方提交表单（Google Form，从 web3.okx.com/xlayer/build-x-series 活动页进入），按提交包 §1–§4 粘贴 + 填第 1/2 步回填的地址与电路号，点提交 | $0 | 表单逐字段以现场为准；粘贴文本已备齐 |

**号主总花费（确定部分）：约 $0.01 USD 以内**（部署+发单+领单+发布 gas 合计
≈0.00005 OKB）。**不确定部分只有第 2 步流片元件价**：免费处理器 = $0；
最坏情形（中位价 + 全自搭大电路）约 $5–10 且超出现有余额，执行时先报数、
由用户点头才签，绝不先斩后奏。

---

## 第 3 轮（一键部署页，2026-12-05）

为号主清单第 1 步做了单页一键部署页 `deploy-page/deploy.html`（源码模板
`deploy-page/deploy.template.html`，生成+验证脚本
`scripts/gen-and-verify-deploy-page.mjs`），发布于 gh-pages 根目录：
https://zhanghaozhi001.github.io/chipjobs/deploy.html

页面行为：打开自动检测 `window.ethereum`；「Connect wallet」连接并自动
切链/加链到 X Layer（chainId 0xc4、RPC https://rpc.xlayer.tech、OKB、
浏览器 https://www.okx.com/web3/explorer/xlayer）；部署前明文展示网络、
两个 constructor 参数全文、预计 gas 与费用（约 0.0000234 OKB ≈ $0.0017）；
「Deploy」用连接钱包以 create 交易发出（bytecode + AbiCoder 编码参数），
显示 tx hash 并等待确认，确认后大字显示合约地址 + 复制按钮。另加了
防错：连接钱包 ≠ feeRecipient 预定地址时页面警告并拒绝进入部署。

本地验证（未碰主网、未签名）：
- 静态：页面内嵌 bytecode 与 artifact 逐字一致，SHA-256 同为
  `118b4c6bd8a2b4d8c05d47c1e3bbe35479df8043b26e010583d282f90497546d`；
  页面内 FACTORY / FEE_RECIPIENT 常量与写死参数一致。
- 实部署：以页面同款编码逻辑在本地 ganache 部署成功（status 1，
  gasUsed 1,160,759，与既往本地实测一致），读回 `factory()` /
  `feeRecipient()` 与参数逐一相符。
- ⚠️ 数字纠错：artifact bytecode 实测 **5,414 字节**（10,828 个 hex 位），
  第 2 轮把 DEPLOY-PRECHECK 的「5,414 B → 5,415 B」改错了——原值才对。
  部署页已按 5,414 展示；DEPLOY-PRECHECK.md 的 5,415 B 待回改。

---

## 第 4 轮（主网部署核验，2026-12-05）

部署事实：号主本人于 2026-12-05 约 09:57 CST 经一键部署页在 Coinbase
钱包完成主网部署，部署账户 `0x333333386231bad0d5c1819205adeaf3c62df7da`，
页面显示 gas 实际用 **1,160,759**（与本地 ganache 实部署 gasUsed 逐一
相同）。合约地址 **`0x1104969465cfEe9d874aCd997D4a4B3E78986dab`**。
本轮只做只读核验，未发任何交易。

链上核验（RPC https://rpc.xlayer.tech，curl 直读 eth_getCode / eth_call）：

- `eth_getCode(0x1104…6dab)` 返回非空运行时字节码（0x6080604052…），
  地址确为已部署合约。
- `factory()` → `0x1f09daefa827f02cbb40967cc91b259763760761` ✅ 与写死值一致。
- `feeRecipient()` → `0x333333386231bad0d5c1819205adeaf3c62df7da` ✅ 与部署账户一致。
- `FEE_BPS()` → 0x1f4 = **500** ✅（95/5 分账属实）。
- `bountyCount()` → **0**（新部署、尚无悬赏，属实）。

站点接线核验：正式链接
https://zhanghaozhi001.github.io/chipjobs/tapekit-site/?escrow=0x1104969465cfEe9d874aCd997D4a4B3E78986dab
实测 HTTP 200；线上 `app.js` 第 14 行从 URL 参数读 `escrow`，第 59–60 行
`btn-post` / `btn-claim` 的 disabled = `!escrowAddr` —— 带参打开后两按钮
不再置灰（连钱包后可用）；线上 `data/escrow-read.js` 的 `listBounties`
= 先调 `bountyCount()`（选择器 0x3e362c96）再逐个 `getBounty(i)`，与本轮
链上直读同一调用互证：调用成功不报错、返回 0、悬赏板为空属实。

回填：SUBMISSION-PACKAGE §4 escrow 占位已换真实地址；DEPLOY-PRECHECK
部署后清单第 1 项已标完成（第 2、3 项本轮一并验过）；IN-FLIGHT TapeOut
条目已更新。下一步：流片演示电路（处理器 + 电路 ID），再回填 §4 Demo
circuit 行与录演示视频。

---

## 第 5 轮（流片演示电路执行前备料，2026-12-05）

目标：把号主动作压到最少、签名前价格算清。产物：`TAPEOUT-RUNBOOK.md`
（执行单）、`demo-circuit/`（BLIF + 生成器 + 自检）、
`scripts/enumerate-cpus.js`、`scripts/verify-top-cpus.js`、
`cpus-snapshot-20261205.json`（全量枚举快照）。本轮只读，未发交易。

### 1. 价格机制终于挖到底（纠正第 1 轮探测方向）

- 钥匙在官网 app 包（`index-C7k74P3a.js`，tapeout.net 现行前端）里：
  三合约 ABI 全文实读——工厂 `createCPU/cpuAt/isCPU`；**Circuits**
  `transistors() / tapeout(bytes,uint32,uint32) payable / TAPEOUT_FEE()
  / eval / step / circuitInfo / netlist`；**Transistors（ERC-1155）**
  `mintPrice() / protocolFee() / supplyCap() / minted() / mint(id,amount)
  payable / balanceOf(a,id)`（id 0 = NAND、id 1 = LATCH，app 源码实读）。
- **第 1 轮对 Circuits 合约探价格 getter 注定无果**：价格在配套
  Transistors 合约上；且当时探的 CPU 0 恰好免费又铸满，双重误导。
- 计价公式（app 源码实读）：`need = max(0, 设计用量 − 已持有)`；
  `cost = need>0 ? mintPrice×need + protocolFee : 0`（protocolFee
  **按铸造笔数收、非按个**）；流片总价 = 铸造成本 + TAPEOUT_FEE。

### 2. 全量枚举 485 台（Multicall3 aggregate3，与官网同法）

测量：2026-12-05，区块约 77,669,456，双轮读数一致（枚举 + 定点复读）。

- **TAPEOUT_FEE 全网统一 = 0.0013 OKB**（485/485 同值，链上实读；
  取代 BSC 口径 0.0002 BNB 在 X Layer 的对应值）。
- mintPrice：83 台为 0；其中**有余量可铸的免费台 41 台**；付费台
  mintPrice 中位数 0.00066 OKB/个（与第 1 轮 openwitness 普查的
  「中位 0.00066」吻合，但那是 BSC 侧口径，本轮为 X Layer 逐台实读）。
- protocolFee 两档：0.00066 OKB（早期台）/ 0.000001 OKB（后期台）。
- **最优路线（免费台）**：#419 Lingxi —— mintPrice 0、protocolFee
  0.000001、余量 99,931,743、nextId 25（已有 24 个电路、在营）。
  139 个 NAND 总价 = 0 + 0.000001 + 0.0013 = **0.001301 OKB ≈ $0.095**；
  同价备选 #423 Forkcast / #436 Stamp / #466 Darwin；次选 #215
  ICAT-Flame Chip（protocolFee 0.00066 档，总价 $0.143）。
- 号主余额复读 **0.014860 OKB**，覆盖总价约 11 倍。**第 1 轮「余额
  按中位价只够约 7 个晶体管、需补 $4–9」的结论作废**——那是没找到
  免费台时的悲观假设；现定案：不补钱。

### 3. 画布流程与 BLIF 导入（官网一手）

- 画布地址 https://tapeout.net/canvas （实测 200）。流程：选链
  （X Layer）连钱包 → 画布设计/导入（免费）→ 选目标处理器 →
  Tape Out 确认框（显示元件需求、单价、费用）→ 铸造签（元件不足时）
  → 流片签 → 得电路 ID。
- **能导入文件**：官网原生支持 BLIF（app 文案实读："Import a BLIF
  netlist (Yosys / ABC / SIS can all export it)"、"Imported circuits
  go through exactly the same compile path as hand-drawn ones"）。
  导入器规矩（app 报错文案实读）：单一 `.model`、只认 `.names`/`.latch`、
  **真值表不许 0/1 混排**（须纯 ON-set 或纯 OFF-set）、官方建议先
  "flatten and map to NAND"；导入预览逐项显示 Pins / 网表门数 /
  **Output buffers (+2 per output)** / **Transistors actually burned**
  / 上链字节数——预览读数就是签名前检查点 A 的依据。
- 内置示例（4/8 位加法器、8 位乘法器、4 位 CPU）存在但与提交包
  承诺的比较器不符，不用。

### 4. 8 位比较器 BLIF（已生成 + 穷举自检）

- 设计：逐位 g/l/e 单元 + e 前缀与 + GT 优先项 OR 归约 + LT=NOR，
  全 NAND 映射，**133 门**；加输出缓冲 6 → **实际烧毁约 139**。
- 自检 `demo-circuit/verify_blif.py`：解析 BLIF 后穷举全部 65,536
  组 (A,B) 输入，`mismatches=0 PASS`。迭代中自检抓出并修正 2 处
  公式错误（XNOR 写成 NAND 形式、NOR 写成 NAND 形式各一）——
  未自检直接流片必废，留档备查。

### 5. 未核实残项（执行时以页面为准，不猜）

- 导入器对本 BLIF 的逐门映射数以**导入预览读数**为最终准绳
  （预期 139；执行单检查点 A 设了停线）。
- 铸造与流片在页面上是 1 签还是 2 签以现场为准（执行单按 2 签
  预备，总价上限不变）。
- BSC 侧的「设计承诺/MEV 防护」在本轮 X Layer app 源码里只见于
  挖矿（chain 56）路径，X Layer 流片流程未见该步；若现场出现，
  按检查点 B 的总价上限处理（防护本身应为 gas 级）。

## 第 5 轮（2026-12-05 17:09，换角度：链上模拟复现钱包失败）
- 用户点「流片上链」后 OKX 钱包模拟报「第三方合约执行失败」、确认按钮灰。子代理按官网 app 源码调用路径在链上 eth_call 原样复现：流片共 3 笔（BEM 授权 → Transistors.mint(0,484) → Circuits.tapeout，value=0.0013 OKB）。
- 根因定案：#419 铸造协议费不收 OKB、收 BEM 代币（Transistors.BEM()=0x60e62efa9405d6873c5deabd4e6cc91c25363952，X Layer，8 位小数），每笔固定 0.01 BEM，合约用 transferFrom 拉款；用户 BEM 余额 0、授权 0 → revert ERC20InsufficientAllowance(needed=1000000)。带 OKB value 与 0 值模拟均 revert，eth_estimateGas 同样失败，与钱包表现一致。页面「0.000000000001 OKB」是把原始数 1,000,000 当 wei 的误导展示（数字同、币种错）。
- 用户现状：NAND/LATCH 持有 0、BEM 0、OKB 0.01486 充足、nextId 仍 25。
- 修复：先在 X Layer 备 ≥0.01 BEM（建议 0.1 BEM 以内，OKX 钱包兑换 OKB→BEM），再回画布点流片上链依次签三笔。总花费 ≈ 0.0013 OKB（约 $0.095）+ gas ≲$0.01 + 0.01 BEM。
- 全文：TAPEOUT-TX-DIAGNOSIS.md。未验：tapeout 本体未模拟（缺官网编译网表原文）；备选 CPU 未逐台查 BEM()。

## 第 6 轮（2026-12-05 17:35，诊断第二轮：官网前端 bug 定案）
- 授权完成后 mint 仍 revert。双端点交叉复测：mint(0,484) value=0 双端点均 OK（gas 111,858）；value≥1 wei 即无原因 revert。根因 = 官网现行 L2 流片前端把协议费当原生币塞进 mint 的 value（=1,000,000 wei），且 L2 路径全程无 BEM 处理；而 #419 合约是 BEM 拉款模式、严格要求 msg.value==0。属官方前端 bug，非链上状态、非用户操作问题。
- 备选 #423/#436/#466 三台 BEM()/protocolFee 与 #419 完全一致，换台零收益，不换。
- 修复：辅助页 approve-bem.html 加「铸造 484 个 NAND」按钮（mint(0,484) value=0），已发 gh-pages 上线验证。铸出 NAND 后回官网画布点流片，前端将跳过 mint 直接发 tapeout（0.0013 OKB）。

## 第 7 轮（2026-12-05 17:51，流片成功 + 链上对账）
- 用户在画布完成流片，页面回执：电路 ID **26.2.419**（CPU #419 Lingxi）。
- 链上对账：晶体管合约中用户 NAND 余额 484 → 0（已被流片消耗）✓；BEM 余额 0.09103958（铸造扣 0.01 协议费）✓；与页面回执一致。
- SUBMISSION-PACKAGE §4 Demo circuit 行已回填（26.2.419）。
- 注：快照 nextId=25 与实际 ID 26 差一位（期间他人流片或口径差），以页面回执 + 链上消耗为准。

---

## 第 8 轮（2026-12-05 18:0x–18:3x）——提交前精品化全量复检（用户亲令「好好检查做精品」）

逐项实测，不引用旧轮结论充数（旧轮数据只作对照）。

### 1. 合约链上复核（双 RPC 共识，curl 直读 rpc.xlayer.tech + xlayerrpc.okx.com）

- 查了什么：escrow 四个只读值在两个独立 RPC 端点各读一遍；Lingxi Circuits 的 nextId / ownerOf(26)；号主钱包 OKB 余额。
- 发现：factory()=0x1f09daefa827f02cbb40967cc91b259763760761 ✓、feeRecipient()=0x3333…f7da ✓、FEE_BPS=500 ✓、**bountyCount=0**（两端点一致）；**ownerOf(26)=0x3333…f7da ✓**——电路 26.2.419（该合约第 26 号电路、处理器 419）归号主所有，链上硬证据齐；nextId=26 与之一致。号主钱包 OKB 余额实读 **0.004424619617 OKB**（部署后 0.014860 → 流片全程共花约 0.0104 OKB，仍够后续 gas，不需补入）。
- 缺口（如实）：**主网 escrow 的发单→领单全环从未实跑**（bountyCount=0；全环只在本地 mock 链验证过，12/12 测试本轮重跑仍全过）。§2 口径与此一致（明说 mocks + read-only mainnet），不算虚假宣传，但评委若深挖「产品完成度」，这是唯一的完成度短板。补法（须号主点头+签名）：主网发一笔最小悬赏再自领，净花费 ≈ 两笔 gas。
- 脚本存档：scripts/recheck-round8.js（ethers 版因本机出口超时未跑通，实际证据为 curl 双端点直读，结论等价）。

### 2. 提交包完整性与文案（§1–§7 逐节通读 + 数字对账）

- 查了什么：占位符清点；英文拼写逐词程序化筛查（python 提取 §1–§4 全部英文词与标准词表比对 + 人工复核）；全部链上数字与第 1 项实读对账；§6 历史断言抽查。
- 发现：占位符只剩 3 处——§4 Demo video URL（本轮已产出成片，只剩上传，见第 5 项）、§4 DeWEB tape:// 名、§7 第 4 项视频 URL（与 §4 同一件事）。其余 §1/§2/§3/§4 全部实填。
- 拼写：**「Refund shot」经 python repr 实证为正确拼写**（先前肉眼疑似的「Refound」是渲染假象，未误改）；真可疑词仅 TapeOut/Lingxi/escrow 等专名，无错。
- 数字：95/5、FEE 500bps、两地址、26.2.419、484 NAND、12/12 测试（本轮重跑实证）、86% 覆盖（本轮未重测，以第 1 轮记录为准）全部与实测一致；奖池 100,000 USDT 与档位与官方活动页当日抓取一致。
- 当场修复并已推送（master commit 7c2eb28）：§4 仓库行「first pushed 2026-11-18, latest push 2026-12-05」；§7 第 1 项余额补注实读现值；§7 第 2/3 项标注 ✅ DONE 2026-12-05（附合约地址与电路 ID）；README「#ID」→「circuit ID」、删除已过时的「mainnet read paths are exercised read-only」表述、新增 Live on mainnet 事实块、Status 改为 M1–M4 complete（保留 M5 诚实口径：hosted escrow write flow not yet executed on mainnet）。

### 3. 站点与仓库实测

- 查了什么：5 个线上 URL 逐个 curl；gh-pages/src/dist-deweb 四个站点文件 sha256 三方比对；GitHub API 查仓库可见性/描述/主页/默认分支；线上 cmp8.blif 与本地 sha256 比对。
- 发现：站点、根路径（302→tapekit-site ✓）、cmp8.blif、approve-bem.html、deploy.html 全部 HTTP 200；四个站点文件三方哈希完全一致；线上 blif 与本地一致（83792783…）；仓库 public、默认分支 master、gh-pages 头 = 61211a188c。
- 当场修复：仓库 description 与 homepage 原为空——已用 API 补上（description 写明 ChipJobs/TapeOut/X Layer/95-5，homepage = 站点 URL），评委打开仓库第一眼不再是空白。

### 4. 官方提交表单预检（重点）

- 查了什么：官方活动页（web3.okx.com/xlayer/build-x-series）当日全文抓取 + 条款页（web3.okx.com/help/okx-xlayer-tapeout-accelerate-terms-and-conditions）+ 官方页 HTML 源码挖表单链接。
- 发现：**官方提交入口 = Google 表单** https://forms.gle/EoDNbxQ65dev1wFd9（全址 forms/d/e/1FAIpQLScyVnDmyzxRyBxszLUWbwV5kVbpmZJ3JS6oyOxqjALRvhR1kg）。截止 **2026-12-07 23:59 UTC**（活动页明示 tentative），与包内口径一致。
- 卡点（如实）：表单 curl 与文本抓取均回 401，**必须 Google 登录**，本轮无实况浏览器，字段全表未能枚举。官方已公开的提交要素（活动页原文）与材料对表：
  - 项目描述须覆盖：产品/服务、目标用户及触达方式、收入模型、为何付费留存 → §2 全覆盖 ✓
  - 电路类必交：处理器合约地址 + 电路 ID → §4 已备（0xf70d…43c4e / 26.2.419）✓
  - 网站类：访问链接 + 用了哪些 TapeOut 生态能力 → §4 + §3 ✓
  - 存量项目须写活动期新增内容 → §2 末段 ✓（本项目全新建）
  - 演示视频：评分项、推荐 ≤3 分钟、须覆盖问题/核心功能/目标用户与商业模式/TapeOut 用法 → 成片已备（第 5 项），上传后回填 ✓（待上传）
  - 评审四维：用户价值与商业潜力 / 创新 / 生态整合 / 产品完成度与体验 + 视频；奖金按里程碑逐队协商分期；获奖需 KYC。
- 待办：须用号主 Google 登录态打开表单逐字段抄录核对（浏览器任务），若表单有「项目名/联系邮箱/钱包地址」类字段，值已备齐（§1 + 号主邮箱 + 0x3333…f7da）。

### 5. 演示视频（本机自产，完成）

- 查了什么/做了什么：工具链实测齐全（ffmpeg 8.1.2、PIL、playwright chromium）。本机出口代理挡 headless 浏览器的直连 RPC，搭了本地中继（video-assets/relay/）+ 本地站点副本，用 CDP 驱动等主网数据真渲染后截图（「486 processors on TapeOut today」+ 实时名单 + 空白悬赏板，与 bountyCount=0 一致）；高潮镜头用号主 2026-12-05 流片成功原截图（电路 ID 26.2.419 放大特写）；PIL 烧录英文字幕（按 §5 六镜脚本改写，无旁白）；ffmpeg 拼接。
- 产物：**demo-video.mp4（仓库根目录）——165.0 秒（≤3 分钟 ✓）、1920×1080、H.264 + 静音 AAC、1.7 MB**；ffprobe 实测 + 抽帧（t=100s）目检通过。分镜素材与脚本存 video-assets/（f1–f6.png、site-live2.png、make_frames.py、cdp-shot.mjs）。
- 剩余：号主上传（YouTube/Bilibili 任一）后把 URL 回填 §4/§7 即闭环。

### 6. 查库查重（GitHub 全网搜）

- 查了什么：GitHub 代码/仓库搜索 "tapeout bounty"、"chipjobs"、TapeOut 话题与同赛事关键词多组（经出口代理，REST API）。
- 发现：同赛事同主题竞品 1 个——**MELcodes99/tapeearn（TapeEarn，2026-12-02 建仓）**：同为「悬赏+托管」主题，但机制不同（通用任务悬赏、放款规则写进电路 1.2.474、评委投票裁决、USDT0 结算、自建处理器 #474）；ChipJobs 的差异点 = 结算规则在托管合约层、验 NFT 所有权自动放款、无人工裁决、OKB 原生。非雷同、非抄袭。"chipjobs" 搜索仅我方仓库。
- 建议（未擅自改）：§2 可加一句与「投票裁决型悬赏」的差异化表述，留待号主/顶层定夺。

### 本轮改动清单（全部已推送 master，除注明外）

1. SUBMISSION-PACKAGE.md：§4 仓库行日期、§7 余额注记与 2/3 项 DONE 标注、§4 视频行注记成片已产出（commit 7c2eb28 + 本轮续 commit）。
2. README.md：circuit ID 措辞、Live on mainnet 事实块、Status 更新（commit 7c2eb28）。
3. GitHub 仓库 description + homepage 补齐（API）。
4. demo-video.mp4 新增（165s/1080p）；scripts/recheck-round8.js、video-assets/ 工具链存档。
5. 本 RECHECK 第 8 轮。

### 离可提交还差什么（一句话）

材料侧只剩两件号主动作：①把 demo-video.mp4 上传拿 URL 回填 §4；②用 Google 登录打开官方表单、按 §1–§4 粘贴提交（顺带逐字段终核）——其余（合约、电路、站点、仓库、查重、视频成片）本轮全部实测闭环；可选加分：DeWEB tape:// 发布、主网发单→领单全环实跑（各须号主签名）。

## 第 9 轮（2026-12-05 19:4x，视频上传回填）

- 视频已上传：号主本人于 2026-12-05 将 demo-video.mp4 上传 YouTube，正式链接 https://youtu.be/G4kxDNsNdH8（已去掉分享参数 si 的干净版）。
- 链接核验：经出口代理 curl -m 120 打开该链接，HTTP 200，页面标题实测为「ChipJobs — Circuit-Design Bounties on TapeOut, Settled by On-Chain Proof - YouTube」，与预期标题一字不差；未登录状态可打开，公开访问成立。
- 本轮改动：SUBMISSION-PACKAGE.md §4 视频行占位回填为上述链接（附核验注记）；本 RECHECK 第 9 轮。其余文件未动；官方表单尚未提交（仍待号主 Google 登录逐字段终核后粘贴提交）。

## 第 10 轮（2026-12-05 19:50，官方表单正式提交——TapeOut 线完结）

- 提交完成：官方 Google 表单「OKX X Layer TapeOut Accelerate: Tapeout Registration」已于 **2026-12-05 19:50 CST** 用号主 Google 账号 **022888@gmail.com** 正式提交，确认页显示 **「您的回复已记录」**，无报错；表单不提供回执编号（无 submission id）。官方截止 2026-12-07 23:59 UTC，提前约 2 天交件。
- 字段终核（13 项，与提交前逐项回读一致）：Full Name = Zhang Haozhi / Nationality = China / Project name = ChipJobs / Logo = logo-256.png（256×256，已上传成功）/ Telegram handle = @ZhangHaozhi / Project X Account = @0xMogul / Team contact email = 022888@gmail.com / Team size = 1 / 团队背景长文本（完整，无截断）/ 电梯介绍长文本（完整，无截断）/ GitHub = https://github.com/ZhangHaozhi001/chipjobs / Demo Video = https://youtu.be/G4kxDNsNdH8 / Website = https://zhanghaozhi001.github.io/chipjobs/tapekit-site/ 。
- 用户在提交前问「检查了吗，别有纰漏」——提交后复核确认：字段与提交前回读清单逐项一致、无纰漏（本轮记录即该次复核的落盘）。
- **TapeOut 线至此全部完结**：合约部署核验 ✓、流片 26.2.419 ✓、视频上线 ✓、官方表单已交 ✓。后续只等官方评审/公布结果，无我方待办（可选加分项 DeWEB 发布、主网全环实跑未做，不影响已交件）。

---

## 第 11 轮（2026-12-05 22:4x，提交后深度复检：评委视角逐项实测）

背景：表单已于第 10 轮提交，本轮以评委身份从公开面逐项实测，不引用旧轮结论充数。

### 1. 外链可达性（curl -L 实测，经出口代理）

| 链接 | 结果 |
|---|---|
| https://zhanghaozhi001.github.io/chipjobs/tapekit-site/ | **200**，text/html，4,736 B |
| https://zhanghaozhi001.github.io/chipjobs/（根） | **200**，跳转页（「Redirecting to the ChipJobs app」实测渲染） |
| https://github.com/ZhangHaozhi001/chipjobs | **200** |
| https://youtu.be/G4kxDNsNdH8 | **200**（1 次跳转至 watch 页）；标题实测「ChipJobs — Circuit-Design Bounties on TapeOut, Settled by On-Chain Proof」，描述含站点/合约 `0x1104969465cfEe9d874aCd997D4a4B3E78986dab`/电路 26.2.419，与提交包一致 ✓ |
| logo-256.png（仓库 raw，master） | **200**，image/png，14,224 B ✓ |
| logo-256.png（gh-pages 根路径 …/chipjobs/logo-256.png） | **404** ⚠️ —— 表单是直接上传文件、不受影响；但自然 URL 打不开，本轮已补发 gh-pages（见第 5 节） |

### 2. 站点页面与内链

- 页面实抓渲染正常：标题、95%/5% 文案、Post/Claim 表单、How it works（submitAndClaim / cpuAt / ownerOf / 全额退款）全在。
- 页面内链接逐个点验：外链 tapeout.net 1 个；模块相对路径按 gh-pages 实际结构逐个实测——`tapekit-site/app.js` 200、`data/escrow-read.js` 200（1,774 B）、`data/tapeout-data.js` 200、`data/escrow-write.js` 200、`tapekit-site/tapekit-adapter.js` 200、`tapekit-site/tapeout-flow.js` 200，`../data/…` 拼接正确、无断链。（注：本轮一度按错误猜测路径 `tapekit-site/data/…` 测出 404，核对 gh-pages 树后确认是探测路径错、非站点问题。）

### 3. 文案声称 vs 代码/测试对账

- **「测试 12/12」**：本轮实跑 `npm test` —— tests 12 / pass 12 / fail 0 ✓（含 95/5 放款、他人电路 revert、不存在电路 revert、错处理器 revert、anyCpu、过期全退+防双领、仅发单人可取消、向不存在处理器发单 revert、站点模块全旅程等）。
- **合约功能**：`contracts/ChipJobsEscrow.sol` 逐项实读——`postBounty`（payable 锁 OKB、校验截止与处理器存在）、`verifyCircuit`（factory.cpuAt → isCPU → ownerOf == 提交者）、`submitAndClaim`（验真后即时放款）、`refundExpired`（到期全额退）、`cancel`（仅 poster、全额退），与 §2 声称逐项对上 ✓。
- **95%/5% 分账**：源码 `FEE_BPS = 500`、`BPS = 10_000`，`fee = reward * FEE_BPS / BPS`、`payout = reward - fee` —— 95/5 属实 ✓；链上 FEE_BPS() 实读 0x1f4 = 500 互证 ✓。

### 4. 合约链上复核（rpc.xlayer.tech，curl JSON-RPC 直读）

- `eth_getCode(0x1104969465cfEe9d874aCd997D4a4B3E78986dab)` → 非空运行时字节码（0x6080604052…）✓ 地址确为已部署合约。
- `factory()` → `0x1f09daefa827f02cbb40967cc91b259763760761` ✓；`feeRecipient()` → `0x333333386231bad0d5c1819205adeaf3c62df7da` ✓；`FEE_BPS()` → 500 ✓；`bountyCount()` → **0**（与已知短板一致）。

### 5. 发现与修复

- ⚠️ **中：站点默认打开（无 `?escrow=` 参数）显示过时文案**——app.js 无参数时悬赏板写「mainnet deployment is a pending user-wallet step」、发单/领单按钮置灰，与「合约已部署」的提交事实矛盾；而已交表单里的 Website 字段正是无参数链接，评委点开第一眼即中招。**已修**：app.js 默认 escrow = 已部署地址 `0x1104969465cfEe9d874aCd997D4a4B3E78986dab`（参数仍可覆盖），过时文案改为中性提示；src 与 dist-deweb 同步修改、manifest 重算（7/7 哈希校验通过）；改后重跑 `npm test` 仍 12/12；master 与 gh-pages 均已推送、线上复验通过。
- ⚠️ **低：README Status 过时**——仍写「Remaining: record the demo video, and submit the form」，与视频已上线、表单已交的事实不符。**已修**：Status 改为已提交口径，并明写主网发单→领单全环未实跑（bountyCount=0）。
- ⚠️ **低：gh-pages 根路径无 logo-256.png**（自然 URL 404）。**已修**：补发到 gh-pages 根目录，线上复验 200。
- **已知短板披露口径复核**：提交包 §2 明写 write paths 经 interface-identical local mocks 验证；README Key facts 明写 bounty loop 仅本地验证、部署与流片才是真主网交易——披露还在、未被美化 ✓。主网全环未实跑属已交表单内容与链上状态，无法事后修改，只能记录（补跑须号主签名，见第 8 轮口径）。

### 第 11 轮结论

公开面全部实测通过：五大外链 200、站点内链无断、测试 12/12 本轮实跑、合约功能与 95/5 与源码+链上双对账、短板披露未美化。本轮修掉 3 处（1 中 2 低），均为仓库/站点侧可改项；已交表单内容本身无错、无可改项。

---

## 第 12 轮（2026-12-09 06:1x，文案角度：全站措辞清扫）

通读站点全部页面（index.html / app.js / tapeout-flow.js）+ README + docs/USER-GUIDE.md，挑错与过时表述，当场改：

1. **「#ID」旧措辞清扫**（第 8 轮已把提交包与 README 英文的「#ID」改成「circuit ID」，但站点与指南漏改）：index.html 表单标签「Circuit #ID minted to you」、tapeout-flow.js 两条用户指引 + 一条报错文案、README 中文「电路 #ID」、USER-GUIDE 中英共 5 处——全部统一为「circuit ID / 电路 ID」。
2. **app.js 过时分支文案**：连钱包日志里还留着「escrow not deployed yet — writes stay disabled」的条件文案——自第 11 轮默认 escrow 写死已部署地址后该分支永假、属误导残留，已删，日志只报连接地址。
3. **领单日志含糊表述**：「if the circuit is yours, the payout is already on its way」改为准确口径「ownership verified on-chain; the payout was sent in this transaction」（合约验真与放款在同一笔交易内完成，不存在「在路上」）。
4. 夸大表述复核：站点首段「pays out automatically — 95% / 5%」「No screenshots as proof, no disputes」与合约行为一致；全文无任何暗示主网发单→领单已实跑的句子，悬赏板空板文案为中性「No bounties yet — post the first one.」✓ 未动。
- 改后 `npm test` 12/12 全过。

## 第 13 轮（2026-12-09 06:2x，链上信息角度：关键事实逐字对账）

方法：curl JSON-RPC 直读（rpc.xlayer.tech；eth_getCode 另经 xlayer.drpc.org 双端点互证），不引用旧轮结论。

| 核对项 | 任务书关键事实 | 链上实读 | 结论 |
|---|---|---|---|
| ChipJobsEscrow | `0x1104969465cfEe9d874aCd997D4a4B3E78986dab` | eth_getCode 非空（5,109 B 运行时码，双端点一致） | ✓ |
| escrow.factory() | `0x1f09daefa827f02cbb40967cc91b259763760761` | 同左 | ✓ |
| escrow.feeRecipient() | （项目钱包 `0x3333…f7da`） | `0x333333386231bad0d5c1819205adeaf3c62df7da` | ✓ |
| escrow.FEE_BPS() | 500 | 0x1f4 = 500 | ✓ |
| escrow.bountyCount() | 0（已知短板） | 0 | ✓ 短板属实、未变 |
| CPU #419 合约 | `0xf70d324da8c1c4cb0de3ff147e53e7e9db543c4e` | eth_getCode 非空（代理 295 B） | ✓ |
| CPU #419.ownerOf(26) | 电路 26.2.419 归项目钱包 | `0x3333…f7da` | ✓ |
| CPU #419.transistors() | `0x92dfda52386386be40efd7becb545139372c7139` | 同左，一字不差 | ✓ |
| 晶体管合约本体 | 同上 | eth_getCode 非空（代理 295 B，双端点一致） | ✓ |

- 站点/README/提交包内出现的地址逐个 grep 对照：escrow、factory、CPU #419、26.2.419、视频链接与关键事实**全部一字不差**，无错位、无旧地址残留。
- **发现缺口**：站点与 README 此前**没有任何 X Layer 浏览器链接**，评委无法一键验约。本轮先验证链接格式：OKLink `https://www.oklink.com/x-layer/address/<地址>` 实测 301 跳转到其规范路径 `/x-layer/evm/address/<地址>`，路由成立；修复动作并入第 15 轮（评委视角）。

## 第 14 轮（2026-12-09 06:2x，可达性角度：全链接实测）

curl -L（经出口代理、大超时）逐个实测，**13/13 全部 HTTP 200**：
站点主页、站点根路径（跳转页）、app.js、data/escrow-read.js、data/tapeout-data.js、data/escrow-write.js、cmp8.blif、deploy.html、approve-bem.html、logo-256.png、GitHub 仓库、演示视频 https://youtu.be/G4kxDNsNdH8 、tapeout.net。
（注：OKLink 地址页为纯 JS 渲染，文本抓取无内容属其常态，HTTP 层 301→规范路径已证路由有效，不作断链论。）

## 第 15 轮（2026-12-09 06:3x，评委视角通读：补证据锚点 + 可读性）

以评委身份打开站点：此前首页只有功能表单，**没有任何已部署证据**——合约地址、演示电路、视频、源码全要评委自己去 README 找。本轮当场改：

1. **index.html 新增「Live on X Layer mainnet」卡片**（置于功能区之前）：escrow 地址 + OKLink 链接、演示电路（#419 Lingxi 合约 + OKLink、电路 ID 26.2.419、晶体管合约 + OKLink）、演示视频与 GitHub 源码链接；并在卡片内**如实写明短板**：「No bounty has been posted on mainnet yet (bountyCount = 0), so the post → claim loop has not been run on mainnet — it is verified locally against interface-identical mocks (12/12 tests)」。未把文案改成「已实跑」口径。
2. **悬赏板金额可读性**：原表头「Reward (wei)」直接展示 wei 原始大数，评委无法直读；app.js 新增 fmtOkb（BigInt 精确换算），表头改「Reward (OKB)」。
3. **README「Live on mainnet」块补 OKLink 链接**（escrow 与 CPU #419 合约各一），与站点口径一致。
4. 同步：dist-deweb 重建（manifest 7/7 哈希复验通过；构建脚本误删的 dist-deweb/approve-bem.html 已从 git 恢复）；`npm test` 改后重跑 12/12。

## 第 16 轮（2026-12-09 06:4x，终轮复核：线上回读 + 全仓夸大表述扫描）

换角度：不看源码、只看评委实际打开的线上页面与全仓文本。
- 线上回读：gh-pages 推送后实抓线上 index.html / app.js——「Live on X Layer mainnet」卡片、26.2.419、OKLink 链接、fmtOkb、「Reward (OKB)」全部在线上生效；旧「Circuit #ID」与「escrow not deployed yet」线上计数均为 0。再经文本渲染通读整页：卡片渲染正常、诚实短板段落（bountyCount = 0、主网全环未实跑、本地 mock 验证 12/12）位于首屏证据区、措辞未美化。
- 全仓扫描：对 src/、README、SUBMISSION-PACKAGE、docs/ 扫「executed on mainnet / proven / guaranteed」等夸大词组——零命中（仅有的两处 bountyCount 披露均为「未实跑」口径，README 与站点一致）。
- 本轮**无新改动**——第 12–15 轮改动经线上回读确认全部生效，迭代收敛。

### 本轮（12–16）推送记录
- master `3bb3173`（第 12–15 轮改动 + RECHECK 第 12–15 轮），其后本轮 RECHECK 第 16 轮续推。
- gh-pages `1f6f52f`（站点三文件同步），线上回读通过。

### 剩余短板（如实，未变）
主网 escrow 发单→领单全环从未实跑、bountyCount = 0，全环仅本地 mock 验证（12/12 测试）。站点与 README 均已明示此口径；补跑须号主钱包签名，不在本轮权限内。
