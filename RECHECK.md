# Fiber 黑客松 RECHECK

硬闸：≥2 轮逐轮记录+查库查重+方案对比，未齐提交不许启动；剩短板不许写最后一轮无可改。

## 第 0 轮（2026-12-13 报名前置）

- 核查轮（VERIFY.md）：官方帖直读+CKBoost 文档+往届两届结果；第二遍换角度查帖内回复/身份验证口径/CKB 可售路径/评审节奏。
- 查库查重：深扫报告 FULLWEB-1213-0702 存档 grep 0 命中、留言板无占位（#329 同步）；选题避开已确认同题 AI API 计费（Fiber AI Meter）。
- 方案对比：付费提问托管解锁（hold invoice 独有卖点）vs 小商家收款码（往届同类多）vs 按次付费游戏（市场叙事弱、撞题）→ 选付费提问。
- 短板：收款币种未明文、quest 字段未逐项实测、hold invoice 未实跑。报名后逐项清。

## 待补轮次

- 报名完成轮：报名证据回读、收款答复、字段实测清单。
- 技术实跑轮：hold invoice 闭环证据或降级结论。
- 提交前两轮：第二遍换角度（表单字段逐项对、视频与托管链接可达、真/mock 标注、文案 AI 痕迹清理）。

## 技术实跑轮（2026-12-13 09:22 CST 完成）

- hold invoice 三路径本机 testnet 双节点实证：settle 1 CKB Paid、cancel 2 CKB Cancelled 退款、未付过期 Expired；通道 funding tx 0xff6c639e…a2b4 committed 区块 23,373,894。证据 TECH-PRESEARCH.md + pretech/evidence.json。
- 第二遍换角度：fnn-cli 独立复查三发票终态一致、直连 RPC 复核 funding tx、余额对平。
- 设计约束：协议超时最小 160 分钟，超时退款由平台主动 cancel；平台托管 preimage 须明文标注信任模型；demo 用 CKB 计价不用 RUSD。
- 短板：浏览器 WASM settle 未验（开工第一天实测 invokeCommand）、bottle 多跳未验。

## 报名轮（2026-12-13 Quest 1 Registration 已提交，$0.00 USD）

- 前置核实：上一执行者只写了脚本（submit.ts/nostr_publish.py/src），无钱包、无 state.json、无 node_modules、无链上记录，未重复建档/提交；复用脚本补了 nevent 编码、CCC 强制 https+240s 超时（默认 wss 不走代理必超时）、executor 240s 超时。
- 隔离 testnet 钱包 ckt1qzda0cr08m85hc8jlnfp3zer7xulejywt49kt2rr0vthywaa50xwsq2tf6utmtsrhjlgdn5hk9aa9qs9d8e73mg9764pk（私钥 0600 存 ~/workspace/fiber-hackathon/ckboost-wallet.json），Pudge 水龙头领 100,000 testnet CKB（claim id 709430，$0.00 USD）。
- Nostr kind 30078 事件 47a0659cf8f44a57c49f247e21aa453368f49ff5957c1977c960b8ab76eae8a1（Telegram @ZhangHaozhi + Email [email-redacted]），3 relay 回读一致（relay.primal.net/relay.nostr.net/nos.lol，damus 握手超时），nevent1qvzqqqr40cpzpj2jfm2rpwkfrjep3953m3hm2mw03r93ac2emk0anfkp52pqc9wgqyt8wumn8ghj7un9d3shjtnswf5k6ctv9ehx2aqpz4mhxue69uhhyetvv9ujumn0wd68ytnwv46qqgz85pjee785fftuf8ey0cs653fndr6flav40svh0jtqhz4hd6hg5y9jttcg。
- SSRI executor https://ssri.ckb.dev/ 组 CKBoostUser.submit_quest，@ckb-ccc/shell 签名广播，tx 0x0f52a029576757dcfde679261ffd1265d15a8c245895c910784e0ad9a80f5443 已 committed；User cell 建档（648 testnet CKB，userTypeId 0x4c6df2090a708dae18ff9dc55c58f485e3507a98059a17936f4a8d93e016e7e5，profile name 0xMogul），submission_records[0]={campaign 0x279c…a450, quest_id 1, nevent 同上}。
- 状态：staff accepted 人工审核 pending——campaign participants/Quest1 accepted 仍 133，accepted 列表不含我方 userTypeId，如实报 pending，不冒充已 accepted。welcome 邮件待主办方按 [email-redacted] 发。
- 第二遍换角度：curl 直连 testnet RPC get_transaction 独立回读 tx（hash/cell_deps/outputs type args 与 CCC 路径一致）+ indexer 按 lock 回读 User cell 解码 submission_record + campaign cell 解码 accepted 计数，三路对账一致。
- 短板：accepted 须 staff 人工审核（不可程序化保证）；收款币种仍无明文，须进 Build on CKB 群问；Quest 2/3 未交。

## 建造轮（2026-12-13 核心闭环，$0.00 USD testnet）

- AskVault 建成：askvault/server.py（Python 标准库）+ index.html 双视角单页，真接双 fnn 节点 RPC；提问发单→hold invoice→支付 held→回答 settle/取消退款/超时自动退款/未付过期四路径 e2e 全通（e2e_test.py ALL PASS，证据 e2e-evidence.json+e2e.log；余额 asker 196→193、expert 4→7 testnet CKB，held 时 TLC 锁定 3 CKB 可见）。
- 方案对比：服务端 fnn 平台托管 preimage（已实证、最稳、明文标注信任模型）vs 浏览器 WASM+bottle（settle 未验、6 天赛程风险高）vs 专家自持 preimage（可不答直接 settle，信任更差）→ 选平台托管，WASM 作路线图。
- 第二遍换角度：直连 RPC 独立回读四发票终态（Paid/Cancelled/Cancelled/Expired）+ 付款终态（Success/Failed/Failed）一致；异常路径实测（未付先答被拒、重复 cancel 被拒）；前端 4,491 字节可达。
- Q2 15 字段定稿 Q2-DRAFT.md（未提交）；README 真/mock 明文。
- 短板：托管 demo 未部署（本机 127.0.0.1:8791）、视频未录、身份 mock、RUSD 未接、WASM 未验、accepted 仍 pending、收款币种未问（用户令不问直接做）。

## 收尾轮（2026-12-13 托管+UI+视频，$0.00 USD）

- 托管：Vercel 连接器需团队授权（list_teams 空、create_deployment 返回 authorize_team_access 指引，属用户步未做）→ 改 GitHub Pages 免费托管：公开仓 ZhangHaozhi001/askvault-fiber（index/README/server/e2e/证据/脚本），Pages 已启用，https://zhanghaozhi001.github.io/askvault-fiber/ 实读 200、11082 字节与源文件一致、含 simulated node 明文标注。
- UI 打磨：托管版单页（四步流程卡、双钱包余额卡、状态徽章、证据面板四哈希+funding tx、真/mock 横幅、信任模型明文）；模拟引擎复刻 open→held(Received)→answered(Paid)/refunded(Cancelled)/expired，含 30 秒截止自动退款演示档。
- 视频：SCRIPT.md 75–90 秒英文旁白稿+中文对照；已渲染字幕版 askvault-demo.mp4（92 秒、508KB、9 镜），Q3 前建议真人录屏替换。
- 第二遍换角度：JS 语法 node --check 通过、页面关键断言（mock 标注/证据哈希/自动退款文案）grep 全中、Pages 线上回读字节对账；上传失败的 e2e-evidence.json 已重试补传回读 sha。
- 短板：托管版为模拟节点（fnn 无法托管，已明文标注）；视频为字幕幻灯非真录屏；Vercel 部署待用户团队授权（Pages 已可替代）；Q2/Q3 未提交等复检；accepted 仍 pending。

## 精品打磨轮（2026-12-13，用户令复检30遍也得完美）
- 方案对比反思：叙事三案（无信任托管暗示版/平台托管明说版/专家自持preimage版）→选平台托管明说版，信任披露前置到 Q2#3 首句与 demo 页头，删「answer is the key / neither side can touch」暗示文案；竞品补点名 Clarity.fm/Intro/Minnect + 正面回答 Lightning hold invoice；市场账改诚实口径（1%×3%≈$600/月是楔子非生意，须约100倍流水）。
- 落地改法：全材料统一 3 CKB（原 demo/视频 5 vs 真实证据 3 混排）；fee 0 全加「direct demo channel」限定；held 后 asker 不可单方取消（server+demo+Q2+README 四处统一，原随时取消与专家保障叙事冲突）；demo 页修每秒重渲染抹掉专家输入的真 bug、pay 校验 locked 余额、删预填答案、换真实感示例问题、加评委60秒快路径与已答橱窗示例；server 加输入校验（空/超长问题、价格域、未知 id、空答案）。
- 异常全测：新增 test_offline.py（mock RPC）14 项边界全 PASS（空/超长/零负价、未付先答、未知id、重复pay、空答案、settle后cancel、held单方cancel拒、open cancel、重复cancel）。
- 视频 v2：UI 卡片式 9 镜+字幕条 90 秒 askvault-demo-v2.mp4（原纯文字幻灯），文案同步信任口径与 3 CKB；仍非真录屏，Q3 前真录屏替换为剩余项。
- 第二遍换角度：独立子代理评委视角挑刺（P0 信任矛盾/数字混排/市场账/fee限定/Q2无链接，P1 随时取消/自动退款依赖在线/模拟bug/答案可见性/Lightning对手/假三步/3%无路径），P0 全清、P1 落地可落项。
- 短板：视频非真录屏；答案可见性/通知/专家主页未建（Q2 已明说）；3% 扣费机制未实现；accepted pending；Q2/Q3 未提交等终检。

## 第二轮深度打磨（2026-12-13，用户令做完美）
- 短板落地：答案可见性（公开橱窗/私密仅提问者+专家，server 默认遮蔽、viewer=asker 才可见）、双角色通知流（ask/pay/answer/refund/expiry 全覆盖，模拟 in-page 投递）、专家主页卡（主题/已答数/demo slug 明说非真链接）、3% 结算扣费（托管页余额分账 97/3、本地 server 费账本明文、退款免费）。
- 视频 v3：浏览器窗仿真录屏 88 秒 8 镜（帧上标注 simulated screencast），脚本口径同步（3 CKB、fee direct-channel 限定、拆分标注模拟）；仍非真录屏。
- 评委60秒路径自动化实测 test_judge_path.js 9/9 PASS；离线边界 test_offline.py 扩至 23 项全 PASS。
- 独立挑刺子代理（评委角度）P0 七项全清：私密默认遮蔽+无鉴权明说、server 常驻 deadline worker（不依赖轮询）、Working now 拆真实版/模拟版、3% 与证据余额口径对齐（证据专家全额 3.00）、删专家自持 preimage 缓解（改 threshold）、示例订单改 illustrative 不挂真哈希不计数、deadline 上限 25 分钟+三时钟说明；P1/P2 可落项全落（通知全覆盖、单专家明说、竞品差异讲透、RUSD 移出差异点、slug 降级、README v3、默认价统一 3、available 余额、meta 模拟标注、preimage 明文落盘明说）。
- 同步：留言板 #329 已回帖；GitHub 推送后回读 Pages 线上字节对账。
- 短板：视频非真录屏；通知非真投递（in-page）；私密为遮蔽非访问控制（无鉴权）；本地费为账本非链上分账；accepted pending；Q2/Q3 未提交等终检。未冒充无可改。

## Codex 红队复检修复轮（2026-12-13 14:48 CST 派活）
- 原文来源：askvault-fiber PR #1 Codex review（3 P0/5 P1/1 P2，逐条读原文核对）。
- 修复 commit 4f3a795 推 codex-redteam-review 分支（未合并 main，等 Codex 复核+主会话汇报 diff 后定）：
  P0① pending_answer+settle intent 结算前落盘、结果不明确幂等对账（Paid 提升答案/Received 保留待重试）、结算后 balances 失败不丢答案；
  P0② 新增 local.html API-backed 页（server 根路径服务，fetch /api/* 接 live 节点），模拟页本地改 /sim.html 并标注；
  P0③ e2e 改取消在支付前、断言 held 单方取消被拒 400、deadline 证 held 退款；
  P1④ 同步失败/过 deadline 阻断结算；P1⑤ 私密全处标注 simulated visibility 无保密性；
  P1⑥ README 双节点复现配方（fnn v0.10.1 固定版/官方 releases+config/水龙头/开通道/ChannelReady 就绪检查/快慢路径分离）；
  P1⑦ test_judge_path.js 改读 index.html；P1⑧ 证据/视频路径修正（删 e2e.log 承诺、SCRIPT.md+mp4 在根目录）；
  P2⑨ slug 全处改 demo placeholder 措辞。
- 测试：test_offline.py ALL PASS（含新增 5 条 P0/P1 回归：结算响应丢失保答案、结算失败可重试对账、同步失败阻断、过 deadline 阻断）；node test_judge_path.js 9/9 PASS；本地根路径冒烟（API-backed 页真服务）过。
- 我方复检第二遍：grep 残留误导措辞（asker+expert only/shareable slug/video//e2e.log/hosted/index）零命中；diff 全读。
- 已 PR 评论 @codex review 附官方链接请逐项复核：https://github.com/ZhangHaozhi001/askvault-fiber/pull/1#issuecomment-7667731932
- 短板：e2e 真节点重跑未做（本机节点状态未验，证据文件仍为旧录制 run，README 已注重新生成口径）；Q2-DRAFT 宣称口径需同步私密/slug/local 页新表述；合并 main 与 Pages 更新待 Codex 复核回来。

## 2026-12-13 18:1x Codex 复核新 P1 修复轮
- Codex 复核 4f3a795：原 9 项未再报出，新增 P1：local.html 5 秒 innerHTML 重建清专家答题草稿/焦点。
- 用户批准继续修（自有仓库自有代码）。修复 commit 4a73c4b：drafts 按 id 保存（input 事件委托）、重建后回填、焦点/选区恢复、编辑中非空草稿跳过列表重建（余额/通知照常）、提交成功清草稿。
- 验证：JS 语法 node --check 通过；草稿逻辑断言 5 项通过；test_offline.py ALL PASS；test_judge_path.js 完成。
- 已 push codex-redteam-review，PR #1 评论 @codex review 附官方链接请复核（comment 7670423428）。等 verdict：全过合并 main+更新 Pages+同步 Q2 稿；有问题继续互检。

## 2026-12-13 18:41 Codex 新 P1 修复轮（提交视频须含 live Fiber 流程）
- Codex 18:20 verdict（discussion_r4903521553）：原 9 项+草稿 P1 未再报，新增 P1——v3 视频为模拟 hosted UI 录屏+旧证据哈希，未演示 API-backed 真节点 held→结算→deadline refund；官方帖原文「The video should show the product in action, including Fiber-connected functionality that may not be available through the hosted interface.」
- 真跑：本地双 fnn v0.10.1 节点（Pudge testnet，直连通道 ChannelReady）+ 本地 server，2026-12-13 18:46:34–18:47:16 CST 实跑 held 3 CKB（Received，TLC 锁定）→回答 settle（Paid，asker 190→187 / expert 10→13 testnet CKB）→第二单 held 2 CKB 35 秒截止→deadline auto-refund（Cancelled，TLC 清零）；直连 RPC 复核 settle Paid/Success、refund Cancelled/Failed、fee 0。settle hash 0x3456783b00e4082af704b8f5ca2d098c70da06f7369dc99ab76f12b94b0357e6，refund hash 0x965a28adefe2cdb11e35b6c7baa63ff80e4012eec567ddbeecaee400a42d3a2f。材料 live-video/（live_demo.py、live-evidence.json、live-run.log、snapshots.json）。
- 视频 v4：askvault-demo-v4-live.mp4（99 秒、9 镜、1.22MB）由实跑时间戳快照渲染，帧上含 invoice 状态/余额/哈希；SCRIPT.md 改 v4 镜头表，README 提交视频节+证据更新、v3 标 superseded。短板如实：帧为实跑输出快照渲染，非 local.html 点击原始录屏。
- Q2-DRAFT 口径同步：private=simulated visibility（遮蔽非保密）、slug=demo placeholder、local.html 真 API 页 vs sim.html/托管模拟页、视频改 v4 live、证据补新哈希与余额。
- 安全：上传文件密钥扫描干净（无私钥/助记词/API key/preimage）；克隆仓触发执行风险检查，未运行克隆内容，改本地既有代码真跑+GitHub REST API 上传至 codex-redteam-review（不合并 main）。
- 第二遍换角度：证据算术独立断言（余额差 3/3、held TLC 3/2、直连 RPC 终态、9 镜时间戳、log 含双哈希）全过；视频帧逐镜目检修溢出与措辞后重渲染；Q2 残留旧措辞 grep 零命中。
- 已 push codex-redteam-review（6 文件逐个 Contents API 提交，head d1151afd，未合并 main），PR #1 评论 @codex review 附官方链接+逐项清单请复核（comment 7670960774，已回读）。等 verdict：全过合并 main+更新 Pages+Q2/Q3 提交；有问题继续互检。

## 集中复检回交轮（2026-12-15 02:0x CST，PR#1 集中复检 7700767261）
- P2 on-chain 误述全族清扫：SCRIPT.md:18、live_demo.py 字幕、snapshots.json、README 费用行、server.py 用户通知（Settled on-chain→via Fiber channel）全改 channel balance 口径；grep on-chain 在上述文件零命中。
- 取消=解锁口径：SCRIPT/README 改明 locked TLC unlocks back、not a separate refund payment；两条结局同一 payment_hash（0x3456783b… Paid、0x965a28ad… Cancelled）+前后余额 190/10→187/13 在 SCRIPT/README 对照表齐。
- 成片：snapshots 改字幕后重渲染 askvault-demo-v5-live.mp4（99s，同一实跑快照），v4 作废标注；test_offline ALL PASS、test_judge_path 全过。
- 第二遍换角度：查 refund 同族措辞（refund itself/full refund）改解锁表述；查 README:12 摘要行同步。
- 短板：v5 成片未上传/未替换提交链接（浏览器步）；最终提交未做；未登录窗口验收待提交时做。
复检状态：集中复检轮 / 本轮换角度查 refund 同族措辞+摘要行同步 / 文案与成片闭合，上传与提交短板如实保留
