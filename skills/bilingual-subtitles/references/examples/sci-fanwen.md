# 硬核科普九片精翻范文与译者手记（修订版）

> **配套规范**：[科普双语字幕规范](../sci-style.md)
> **来历**：初版范文经逐条核查（事实、引语、出处等）后按规范重写。
> **字幕源**：每期的英文行都取自 YouTube 人工字幕（`real/human/`）。改动过的地方另作标注：
> - **［勘误］**：已按自动识别、定义或上下文改正，原文附在要点栏；
> - **（合并）/（拆分）**：拆分的切点时间取自自动识别的逐词时间（`ytclean.py`）。
> **时间码**：都是字幕条目的起止时间（时:分:秒.厘秒），与 ASS 的 `Start/End` 一一对应。
> **排版**：中文每条 1 行，不超过 18 字（半角字母和数字按 0.5 字计）；英文不超过 2 行 × 42 字符。
> **机械核对**（原工作区 `audit/check_fanwen.py`，对白 321 条 + 屏注 3 条，0 问题）：
> - 296 条英文与人工字幕区分大小写逐字一致，只忽略说话人标签和换行；
> - 6 条合并、10 条拆分验证了拼接守恒；
> - 9 条勘误单列，不做逐字比对。
> **屏注**：译者的话放在 `Note` 样式（顶部、浅黄），以“屏注”表列出，和对白表分开；对白行里没有译者的话。屏注同样经机械核对（开头标识、2 行 × 22 字、3–10 秒、文献编号存在）。
> **勘误与说话人的依据**：只用两份字幕源、学科定义、上下文和公开资料，不听音、不看画面（科普档案第一节）。
> **独立审校**：已由未参与翻译的审校代理抽查 121 条译文、18 段字幕上下文；它提出的问题已全部修改，修改见本文各处标注。
> **说话人**：访谈换人只在同一条里有两人时，才用行首 `-`。手记中点名的人，都注明了依据。

---

## 范文一：气尖发动机（Everyday Astronaut, *Are Aerospikes Better Than Bell Nozzles?*, [D4SaofKCYwo](https://www.youtube.com/watch?v=D4SaofKCYwo)）

**语域**：A 旁白推导 + 结尾类比。**术语**：aerospike 统一译“气尖”（科普别称），专业名“塞式喷管”写进术语表和译注；bell nozzle 译“钟形喷管”；throat 译“喉部”。

### 1A 平方-立方关系（00:25:23–00:25:47）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:25:23.67–0:25:25.31 | This is where a larger engine | 这时候，大发动机 | 跨条顺译：主语先出 |
| 0:25:25.31–0:25:28.38 | actually has a big advantage over a small engine. | 反而比小发动机更有优势 | actually 译“反而”，点出反直觉；big advantage 不译“占尽”，以免夸大成全面占优 |
| 0:25:28.38–0:25:30.12 | The volume of an engine, and therefore | 发动机的体积——因而还有 | and therefore 后面跟的是并列主语，不是结论；破折号把下一条接上 |
| 0:25:30.12–0:25:32.96 | the amount of propellant per second in the engine, | 每秒流过发动机的推进剂量—— | |
| 0:25:32.96–0:25:36.63 | goes up by the cube of the engine's radius, | 都随半径的立方增长， | |
| 0:25:36.63–0:25:39.34 | but the surface area needed to cool the area | 而需要冷却的表面积 | |
| 0:25:39.34–0:25:42.11 | only goes up by the radius squared, | 只随半径的平方增长， | |
| 0:25:42.11–0:25:44.70 | so larger rocket engines have a lot more propellant | 所以发动机越大，可用的推进剂多得多， | propellant 在这里兼作冷却剂（再生冷却），所以补“可用的” |
| 0:25:44.70–0:25:47.47 | to cool only a little more surface area. | 要冷却的面积却只多一点。 | |

> 译注：Tim 先用“体积 ∝ r³、表面积 ∝ r²”说明规律，接下来的算例换成了喉部截面（00:26:16：喉径 100 毫米的发动机“流量 4 倍，要冷却的面积只 2 倍”）。片中用的是两组不同的缩放关系做定性说明，两者是否在同一假设下成立（流速、轴向尺度如何随之变化），片中没有展开，本文也没有另做工程核实。字幕照原话翻译，不替他改写或“统一”。

### 1B 结语：地球不是它的星球（00:56:03–00:57:31）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:56:03.94–0:56:06.78 | It's not really the aerospikes that suck, | 其实不是气尖不行， | suck 译“不行”，口语但不粗 |
| 0:56:06.78–0:56:09.89 | but it's their application here on Earth that sucks, | 而是把它用在地球上不行， | 两个 suck 用同一个词对应 |
| 0:56:09.89–0:56:13.06 | 'cause Earth is kinda just the wrong planet to utilize them. | 因为地球偏偏不是适合用它的星球。 | |
| 0:56:13.06–0:56:15.75 | Ironically, if Earth's atmosphere was any thicker, | 讽刺的是，地球大气要是再厚一点， | |
| 0:56:15.75–0:56:16.88 | the aerospike would actually become | 气尖反倒会 | 人工字幕作 would；初版引作 could |
| 0:56:16.88–0:56:19.09 | significantly more advantageous, | 明显更有优势， | |
| 0:56:19.09–0:56:21.01 | even for a multistage rocket. | 哪怕是用在多级火箭上。 | |
| 0:56:21.01–0:56:23.29 | But with Earth's atmosphere as it is, | 可就地球现在的大气而言， | |
| 0:56:23.29–0:56:26.47 | the bell nozzle is just too close to the same performance, | 钟形喷管的性能和它差不太多， | |
| 0:56:26.47–0:56:30.90（合并） | making it a much easier and less risky choice / in the aerospace industry. | 所以在航天业，它省事又稳妥得多。 | 中文必须把“在航天业”提前，故合并两条 |
| 0:56:30.90–0:56:33.79 | If it wasn't for their thermally backwards nature, | 要不是它在热的问题上天生“反着来”， | 见译注 |
| 0:56:33.79–0:56:37.10 | their advantages may actually outweigh their disadvantages, | 它的优点说不定真能盖过缺点， | |
| 0:56:37.10–0:56:40.80 | but perhaps their tendency to melt is the biggest reason | 可动不动就熔掉，或许才是主因—— | 人工字幕无 themselves，初版多引了一个词 |
| 0:56:40.80–0:56:42.33 | why we just simply haven't really seen one | 让我们一直没见过哪台 | |
| 0:56:42.33–0:56:43.73 | leave Earth's atmosphere. | 飞出地球大气层。 | |
| 0:56:43.73–0:56:45.53 | But all in all, I think the best way | 不过总的来说，我觉得 | |
| 0:56:45.53–0:56:48.52 | that I can summarize the Aerospike is to compare it | 概括气尖最好的办法，就是拿它 | |
| 0:56:48.52–0:56:50.52 | to like the rotary engine seen on cars | 跟汽车上的转子发动机比一比， | |
| 0:56:50.52–0:56:53.42 | like the RX-7 and RX-8 and their predecessors. | 比如马自达RX-7、RX-8及其前代车型。 | 最小显化：补“马自达”，事实正确 [A4] |
| 0:56:53.42–0:56:55.54 | For those of you familiar with car engines, | 熟悉汽车发动机的朋友 | |
| 0:56:55.54–0:56:57.36 | you may know about the rotary engine. | 应该听说过转子发动机。 | |
| 0:56:57.36–0:57:00.50 | They're super simple; there's only three moving parts, | 它结构极简，只有三个运动部件， | |
| 0:57:00.50–0:57:03.63 | They're small, lightweight and very powerful. | 体积小、重量轻，动力还猛。 | |
| 0:57:03.63–0:57:05.58 | On paper, the rotary engine really should have been | 按理说，转子发动机本该 | |
| 0:57:05.58–0:57:07.96 | a more popular choice in the automotive world, | 在汽车界更流行才对， | |
| 0:57:07.96–0:57:11.65 | but in practice, they're a nightmare to cool and lubricate | 可实际上，冷却和润滑都是噩梦， | on paper / in practice 对仗：按理说 / 实际上 |
| 0:57:11.65–0:57:13.71 | and have awful fuel economy | 油耗还高得吓人， | |
| 0:57:13.71–0:57:15.92 | and poor lifespan and reliability. | 寿命和可靠性也差。 | |
| 0:57:15.92–0:57:18.94 | That being said, they've maintained a major cult following, | 话虽如此，它一直有一大批死忠粉， | |
| 0:57:18.94–0:57:21.81 | and in some aspects, they still are a good choice. | 某些方面也仍不失为好选择。 | |
| 0:57:21.81–0:57:23.46 | People have always argued that if there was | 一直有人说，要是 | |
| 0:57:23.46–0:57:25.45 | as much engineering put into the rotary engine | 在转子发动机上下的工程功夫 | |
| 0:57:25.45–0:57:27.81 | as there has been for the piston engine, | 和活塞发动机一样多， | |
| 0:57:27.81–0:57:29.92 | maybe the rotary would be about as efficient | 说不定转子也能做到 | |
| 0:57:29.92–0:57:31.62 | and reliable as a piston engine. | 和活塞机一样高效可靠。 | |

> 译注：“热的问题上天生反着来”（thermally backwards），指钟形喷管最难冷却的喉部在外壁上，冷却剂容易绕过去；气尖的喉部却贴着中央塞体，又要冷却一整根伸进燃气里的“尖”，需要冷却的面积随之暴增（见本片 00:26:55 起）。

#### 译者手记
气尖确实好玩：它让外界大气充当喷管的“另一半壁面”，海拔越高、气压越低，喷流自己就张得越开，这就是“高度补偿”。可惜它在热的问题上处处吃亏。Tim 拿转子发动机来比，比得准：纸面完美，落地全是麻烦，偏偏还有一批死忠粉。
关于车圈对马自达的调侃，可查证的说法有新浪汽车 2019 年给马自达贴的“弯道王、技术宅、偏科生”标签（搜索索引可见，原页现会重定向），以及汽车之家论坛里的“转子信仰”[A5]。初版写的“执着研究转子的偏科生是经典调侃，出自维基”，出处是挂错的。

---

## 范文二：星际工厂走拍（Everyday Astronaut, *First Look Inside SpaceX's Starfactory w/ Elon Musk*, [aFqjoCbZ4ik](https://www.youtube.com/watch?v=aFqjoCbZ4ik)）

**语域**：B 走拍访谈。**这一期的关键**：人工字幕碎得厉害，YouTube 自动识别**没有** `>>` 换人标记，换没换人只能靠人工字幕的破折号判断，换成了谁要找文字证据（科普档案第一节第 4 条）。

### 2A 片头谐音梗（00:00:41–00:00:49）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:00:41.04–0:00:44.13 | But once was tents is now a permanent looking factory. | 当年的帐篷，如今成了像样的厂房。 | |
| 0:00:44.13–0:00:45.90 | Yeah. It used to be intense in tents, | 是啊，以前帐篷里可紧“帐”了， | in tents / intense 谐音，用“紧张→紧帐”再现；1.77 秒内 15 字，合规 |
| 0:00:45.90–0:00:49.35 | and now it's in a building. | 现在搬进正经厂房了。 | |

| 轨 | 时间码 | 屏注 | 依据 |
|---|---|---|---|
| 屏注 | 0:00:44.13–0:00:49.35 | 注：in tents 与 intense 谐音 | 见下方译注 |

> 译注：原文 It used to be intense in tents，“在帐篷里”（in tents）与“紧张”（intense）同音。人工字幕用破折号标示，这句与上一句不是同一人说的；字幕里没有能确定姓名的线索，所以不点名。初版把它引成 “in tents, intense”，并直接归到马斯克名下，两点都没有依据。

### 2B Tim 又扯到气尖（00:18:23–00:18:52）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:18:23.73–0:18:26.58 | Have you seen what, what Stoke Space out in Washington is | 你看过华盛顿州那家Stoke Space | 单人条，不加 `-`；公司名没有通行中译，保留英文 |
| 0:18:26.58–0:18:28.47 | working on where they have a, it's | 在搞的东西吗？他们那个…… | |
| 0:18:28.47–0:18:31.02 | of course a aerospike's gonna come, come outta my mouth. | 当然啦，我嘴里又要蹦出“气尖”了， | |
| 0:18:31.02–0:18:31.92 | 'cause for some reason Aerospike | 不知怎么回事， | |
| 0:18:31.92–0:18:33.15 | comes out every time we talk about anything. | 聊啥我都能扯到气尖。 | 9 字 / 1.23 秒 = 7.3 |
| 0:18:33.15–0:18:34.36 | But it's a aerospike, | 总之是个气尖， | |
| 0:18:34.36–0:18:38.25 | but the base plug is actually the active **regen** heat shield. ［勘误］ | 但底部塞体本身就是再生冷却隔热罩。 | 人工字幕作 active **region** heat shield；自动识别作 “active regen uh heat shield”，与 Stoke 官网“用液氢主动冷却”一致 [B3]；勘误依据：自动识别 + 公开资料 |
| 0:18:38.25–0:18:40.62 | And so as it, and it's expander cycle, so as it comes back | 它是膨胀循环，所以返回时 | “膨胀循环”是 Tim 口述，Stoke 资料未单独核实，照译 |
| 0:18:40.62–0:18:43.20 | through the atmosphere, it's actually, you know, heating, | 穿过大气层，隔热罩受热， | |
| 0:18:43.20–0:18:47.58 | they're using hydrogen to, to actively regenerate, you know, | 他们就用氢来主动再生冷却， | |
| 0:18:47.58–0:18:49.89 | and cool the heat shield and just gets dumped out the, | 给隔热罩降温，然后氢就 | |
| 0:18:49.89–0:18:52.68 | the nozzles basically as it's, you know, as it's going. | 边飞边从喷口直接排掉。 | |

### 2C “那就切开”（00:43:36–00:44:03）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:43:36.11–0:43:40.64 | So Yeah. The, the next gen Raptor engine | 所以，新一代猛禽发动机 | 英文行保持原样，口癖只在中文里删 |
| 0:43:42.29–0:43:44.03 | is actually a little difficult to service | 其实不太好维修， | |
| 0:43:44.03–0:43:46.43 | because there are parts that are, | 因为有些部件 | |
| 0:43:46.43–0:43:47.60 | that don't have a flange anymore, | 已经不用法兰了， | |
| 0:43:47.60–0:43:48.80 | it's just welded shut. Right, | 直接焊死。 | 句尾 Right 疑为对方附和，中文不译 |
| 0:43:49.80–0:43:51.68 | Yeah. So you're just hoping to be able to get the design up | 所以你们就指望把设计 | 换人（据人工字幕破折号） |
| 0:43:51.68–0:43:53.45 | to be so reliable, hopefully | 做得足够可靠， | |
| 0:43:53.45–0:43:54.92 | that Yeah, you just don't need a service | 可靠到根本不用维修。 | |
| 0:43:54.92–0:43:57.47（合并） | Result. / You need to change the part, / you need to literally cut it open. | 要换零件，就得直接切开。 | 换人。人工字幕有一个单独的 “Result.”，自动识别没有，定义和上下文都裁决不了，按科普档案第一节第 3 条第③项**保留英文原文**，中文不硬译 |
| 0:43:57.47–0:43:59.48 | Wow. So you'll probably, at this point you might | 哇，那到这一步， | 换人 |
| 0:43:59.48–0:44:02.09（合并） | as well just like swap out the whole / engine, I assume and just ah, | 还不如整台发动机换掉吧？ | |
| 0:44:02.09–0:44:03.53 | No, we cut it open. Yeah, | 不，我们就切开。 | 换人 |

> 说话人：人工字幕只有换人破折号，没有姓名标签。按破折号，“要换零件，就得直接切开”和“哇，那还不如整台换掉”之间换了人，“不，我们就切开”又换回来。字幕里没有能确定姓名的线索，所以字幕和手记都不点名。初版能确定的问题有两点：① 把这两句被换人标记隔开的话，合成了 Tim 的同一句话；② 中文栏多出了英文栏没有列出的句子。

#### 译者手记
“Tim 还是这么喜欢 aerospike（笑）”，这点 Tim 自己最清楚：00:18:28 他自嘲“当然啦，我嘴里又要蹦出气尖了”。这一处得看准事实：这段话是在 SpaceX 的工厂里**主动聊起**另一家公司 Stoke Space，并不是看到了 Stoke 的实物。（字幕没有姓名标签；认定是 Tim，依据是“我嘴里又要蹦出气尖”这句自嘲和公开逐字稿。）他说 Stoke 的方案“本质上是个气尖”，也不全是情怀：Stoke 在 2024-11-26 获得授权的美国专利，标题就叫 *Annular aerospike nozzle with widely-spaced thrust chambers…*（环形塞式喷管）。该专利的公开申请日是 2024-06-20，比这期视频（2024-06-22）早两天 [B4]。Stoke 官网介绍 Andromeda 上面级发动机的文章发布于 2025-02-13 [B5]，只能当事后佐证。
关于缺瓦：片中 00:15:36 说试飞四号“我想是缺了三块瓦”；公开逐字稿显示这是 Tim 说的。SpaceX 的任务说明是“一块换成更薄的瓦，另有两块完全移除”[B2]。字幕照片中原话翻译，事实写在译注里。

---

## 范文三：液氦超流（Veritasium, *I finally saw quantum physics with my own eyes...*, [KfODG5REyss](https://www.youtube.com/watch?v=KfODG5REyss)）

**语域**：C 人物叙事 + E 书信引文 + A 理论推导。**引号规则**：引语跨条时，每一条都带引号；引号结构跟随原字幕，避免两层嵌套；每条引语内的句末不加句号，以节省字数。

### 3A 卡皮察救朗道（00:44:56–00:46:08）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:44:56.10–0:44:59.25 | But fortunately for him, he had someone defending him. | 好在，有人替他出头。 | |
| 0:44:59.25–0:45:00.62 | The morning Landau got arrested, | 朗道被捕当天上午， | 1938-04-28 [C4] |
| 0:45:00.62–0:45:03.39 | Kapitsa immediately wrote to Stalin. | 卡皮察立刻给斯大林写了信： | |
| 0:45:03.39–0:45:05.97 | His character, to put it simply, is nasty. | “说白了，他的性格很糟糕” | 俄文原信：«попросту говоря, скверный» [C4] |
| 0:45:05.97–0:45:07.83 | He is a bully and a brawler, | “他爱挑衅，又好跟人争斗” | «задира и забияка» |
| 0:45:07.83–0:45:09.21 | but I find it very hard to believe | “但我实在难以相信” | |
| 0:45:09.21–0:45:12.03 | that Landau was capable of anything dishonest. | “朗道会做出什么不诚实的事” | |
| 0:45:12.03–0:45:13.05 | Landau is young | “朗道还年轻” | |
| 0:45:13.05–0:45:16.02 | and he still has much to accomplish in science. | “在科学上还大有可为” | |
| 0:45:16.02–0:45:17.85 | No one else can write about all of this, | “这些事没人能代我写” | can 是“能”，不是“会”；俄文原信亦作 написать не может（不能写） |
| 0:45:17.85–0:45:19.45 | which is why I'm writing to you. | “所以我才写信给您” | |
| 0:45:20.94–0:45:22.95 | Now, Stalin never replied. | 斯大林始终没有回信。 | |
| 0:45:22.95–0:45:24.06 | So a year later, | 于是一年后， | |
| 0:45:24.06–0:45:26.76 | Kapitsa wrote to one of Stalin's closest allies. | 卡皮察又写信给斯大林的一位心腹， | 史料：1939 年 4 月致莫洛托夫（Balibar 2018 引述 [C1]；具体日期待一手文献定位）；字幕不补名字，放进译注 |
| 0:45:26.76–0:45:29.22 | He told him how he had discovered superfluidity | 说自己发现了超流， | |
| 0:45:29.22–0:45:32.19 | and that no theorist other than Landau could explain it. | 而除了朗道，没有哪位理论家能解释它。 | 这是视频的概括；Balibar 引述的信文是“我需要理论上的帮助，苏联在这方面最精通的是朗道” [C1] |
| 0:45:33.33–0:45:36.18 | Three weeks later, Kapitsa was summoned to the prison. | 三周后，卡皮察被叫到了监狱。 | |
| 0:45:36.18–0:45:38.82 | As he recalled, "I was summoned at 1:00 AM. | 他回忆道：“我是凌晨一点被叫去的” | |
| 0:45:38.82–0:45:42.36 | They escorted me to a big office occupied by two men. | “我被带进一间大办公室，屋里有两人” | 引号也计字数，压到 18 字 |
| 0:45:42.36–0:45:44.55 | Do you understand for whom you are pleading? | “你知道自己在替什么人求情吗？” | 原字幕此处没有嵌套引号，照原结构；上屏实测两层引号会叠成四个符号 |
| 0:45:44.55–0:45:46.02 | He's a most dangerous criminal, | “他是极度危险的罪犯” | |
| 0:45:46.02–0:45:47.91 | a spy who confessed to everything." | “是个全都招了的间谍” | 回忆引语到此结束 |
| 0:45:48.93–0:45:50.64 | We talked till four in the morning. | 我们一直谈到凌晨四点。 | 原字幕此句在引号外 |
| 0:45:50.64–0:45:53.31 | Towards the end, one of them said, "All right, Kapitsa, | 末了有人说：“好吧，卡皮察” | |
| 0:45:53.31–0:45:55.05 | if you pledge your word for Landau, | “你若愿为朗道作保” | if 是条件，不能译成“既然”（那等于说卡皮察已经同意担保） |
| 0:45:55.05–0:45:56.97 | then give us a written guarantee. | “就给我们写份书面担保” | |
| 0:45:56.97–0:46:00.69 | If anything happens, you will be held responsible." | “出了任何事，都由你负责” | |
| 0:46:00.69–0:46:03.57 | Kapitsa wrote the letter and two days later, | 卡皮察写下担保书，两天后， | 照译“两天后”。所引史料中，致贝利亚的担保信为 1939-04-26 [C4]，朗道 04-29 获释，相隔三天；视频所说的 the letter 对应哪份文书，待核 |
| 0:46:03.57–0:46:05.49 | Landau turned up at the institute, | 朗道出现在了研究所， | |
| 0:46:05.49–0:46:08.85 | ready to get back to what he loved doing most, physics. | 准备重拾他最爱的事——物理。 | |

### 3B 摩擦被禁止（00:50:40–00:50:52）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:50:40.29–0:50:42.06 | The atoms all stay in the ground state | 原子全都待在基态， | |
| 0:50:42.06–0:50:43.83 | and no energy is lost. | 能量一点也不损失。 | |
| 0:50:43.83–0:50:47.25（合并） | So it's not that the friction / is vanishingly small in a superfluid. | 所以超流体的摩擦，不是“几乎为零”， | in a superfluid 要在中文前面出现，故合并 |
| 0:50:47.25–0:50:50.10 | Landau proved that it's strictly zero. | 朗道证明了：它严格为零。 | |
| 0:50:50.10–0:50:52.11 | Friction is forbidden. | 摩擦，是被禁止的。 | 短句定音，不加“物理学直接” |

> 译注：这里的“零摩擦”是理想条件下朗道判据给出的极限。视频下一句（00:50:52）就说明，实际流动在更低的速度下会产生其他激发。旋子对应的朗道临界速度约为每秒 60 米，He II 中的声速约为每秒 238 米 [C5]。

### 3C 先信，才能看见（01:02:26–01:02:45）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 1:02:26.97–1:02:29.31 | I think it goes to show a lot of people think | 我觉得这正说明，很多人以为 | |
| 1:02:29.31–1:02:30.57 | you got to see it to believe it. | 眼见才能为实， | |
| 1:02:30.57–1:02:35.49 | And I think often you have to believe it in order to see it. | 可我觉得，往往得先相信，才能看见。 | |
| 1:02:35.49–1:02:38.38 | It makes me think a lot about Kuhn's | 这让我常想起库恩的 | |
| 1:02:38.38–1:02:41.31 | "The Structure of Scientific Revolutions," | 《科学革命的结构》， | 通行中译名 [C7] |
| 1:02:41.31–1:02:43.05 | because it focuses a lot on, | 这本书着重讲的是， | |
| 1:02:43.05–1:02:44.61 | you know, you have the existing science, | 你有现成的科学， | |
| 1:02:44.61–1:02:45.69 | you have the existing paradigms, | 有现成的范式， | |

#### 译者手记
“这期估计要查不少参考文献”，确实如此，而且最容易翻车的就是“考据”本身。初版说视频把 Misener 的年份“口误成 1945”，可原片 00:28:40 说的就是 **1935**；1935 年多伦多的黏度测量也有一手出处：同年 Burton 在 *Nature* 135 卷发表的通讯，以及 Wilhelm、Misener、Clark 发表在 *Proc. R. Soc. A* 151 卷的论文 [C2]。真正值得注意的是两封信：骂朗道“性格糟糕”的那封写给斯大林，没有回音；一年后写给莫洛托夫的那封才奏效。初版把两封信拼成了一句引语。
1938 年 1 月，卡皮察与 Allen & Misener 的两篇通讯在 *Nature* 141 卷第 74、75 页同期刊出 [C3]。这段“谁先发现超流”的公案，Balibar 写过两篇科学史文章，可以接着读 [C1]。

---

## 范文四：史密斯圆图（Veritasium, *The Scariest Chart in Electrical Engineering*, [GK2pZ_oVU1o](https://www.youtube.com/watch?v=GK2pZ_oVU1o)）

**语域**：A 推导（射频教材腔要“去课本化”）。**术语**：特性阻抗、入射波、反射波、反射系数、无耗传输线 [D1]。

### 4A 反射系数（00:23:00–00:23:31）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:23:00.40–0:23:02.41 | But think back to those two waves, | 不过，回想一下那两列波， | |
| 0:23:02.41–0:23:04.36 | and instead of dividing voltage by current, | 别拿电压除以电流， | |
| 0:23:04.36–0:23:07.30 | try dividing the **reflected** wave by the **forward** one. ［勘误］ | 试试拿反射波除以入射波。 | 人工字幕作 “the forward wave by the reflected one”；自动识别作 “dividing the reflected wave by the forward one”，与定义 Γ = 反射波/入射波一致 [D1]；勘误依据：定义 + 自动识别 |
| 0:23:07.30–0:23:09.37 | That gives you the reflection coefficient. | 得到的就是反射系数。 | |
| 0:23:09.37–0:23:10.57 | Now, on a lossless line, | 在无耗传输线上， | |
| 0:23:10.57–0:23:12.42 | the amplitude of our forward wave stays | 入射波的振幅 | |
| 0:23:12.42–0:23:13.94 | the same size everywhere. | 处处都一样大， | |
| 0:23:13.94–0:23:15.41 | So does the reflected wave. ［勘误］ | 反射波也是。 | 人工字幕作 “So, does”，逗号多余 |
| 0:23:15.41–0:23:17.58 | So, the magnitude of our reflection coefficient | 所以反射系数的模 | |
| 0:23:17.58–0:23:19.07 | is constant along the line. | 沿线保持不变。 | |
| 0:23:19.07–0:23:21.95 | The only thing that changes as you move is the phase. | 沿线移动时，唯一变的是相位。 | |
| 0:23:21.95–0:23:24.38 | So, the phase angle of the reflection coefficient | 于是，反射系数的相角 | |
| 0:23:24.38–0:23:26.20 | picks out an impedance on the line. | 就对应着线上的一个阻抗。 | |
| 0:23:26.20–0:23:28.48 | The two quantities then carry the same information. | 这两个量携带的信息是一样的。 | |
| 0:23:28.48–0:23:31.08 | But unlike impedance, it's a lot more tame. | 但和阻抗不同，它“乖”得多。 | tame 拟人，加引号 |

### 4B 结尾（00:38:17–00:38:50）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:38:17.96–0:38:21.08 | For me, it brings to mind Mendeleev and the Periodic Table ［勘误］ | 它让我想起门捷列夫的元素周期表， | 人工字幕作 Periodice |
| 0:38:21.08–0:38:23.19 | or Feynman and his diagrams. | 或是费曼和他的费曼图。 | |
| 0:38:23.19–0:38:25.44 | The Smith Chart is in that same vein. | 史密斯圆图与它们一脉相承。 | |
| 0:38:25.44–0:38:26.97 | So much of scientific progress ［勘误］ | 科学上的许多进步 | 人工字幕作 “So, much of”，逗号会改变语义 |
| 0:38:26.97–0:38:28.73 | comes not from new discoveries | 并非来自新发现， | |
| 0:38:28.73–0:38:31.04 | but from new forms of representation. | 而是来自新的表示方法。 | |
| 0:38:31.04–0:38:33.22 | They make hard problems easier to solve | 它们让难题变得更好解， | |
| 0:38:33.22–0:38:36.04 | and make further innovation and discovery possible. | 也让进一步的创新与发现成为可能。 | |
| 0:38:36.04–0:38:38.86 | The Smith Chart helped advance radio frequency engineering. | 史密斯圆图推动了射频工程的发展。 | |
| 0:38:38.86–0:38:42.23 | It was crucial in building modern radar and sensing systems, | 对现代雷达和传感系统的建造至关重要， | |
| 0:38:42.23–0:38:44.43 | and the communication networks we rely on today | 而我们今天离不开的通信网络， | rely on 译“离不开”，不译“赖以生存” |
| 0:38:44.43–0:38:47.23 | were in no small part built from this chart. | 很大程度上也是靠这张图建起来的。 | |
| 0:38:47.23–0:38:50.62 | So yes, it's scary, but it's also damn useful. | 所以没错，它吓人，可也好用得要命。 | damn 为轻度粗口，等强度对应；初版“真他妈”过头 |

#### 译者手记
“本科通信工程，你猜我用得多不多？”我猜：课本上画得最多，考试前算得最多，工作以后多半是在矢网屏幕上“看”它，而不是拿尺规去“算”它。这正好是视频最后的论点：计算机能给出答案，圆图给的是直觉。
射频圈确实流传“射频是玄学”的说法，中文电子媒体里不难找到用例 [D3]；英文的 “RF is black magic” 至少能追到 1991 年 7 月的 *Popular Electronics*：“Radio frequency (RF) projects are widely believed to be difficult, or perhaps ‘black magic’” [D3]。但初版写的“出自 EEVblog、知乎经典梗”和“手靠近电路板一厘米，S11 曲线就飘了”，找不到可以对应的出处，所以这里不用。
这期字幕还有个小彩蛋：人工字幕把反射系数写成了“入射波除以反射波”，正好拿来当“字幕源也会错”的教材。另外，初版拿来当反向突跳那期标题的 “This Circuit Gets Better When You Break It”，其实是**这一期** 30:42 的章节名 [D4]。

---

## 范文五：蓝光 LED 与中村修二（Veritasium, *Why It Was Almost Impossible to Make the Blue LED*, [AF8d72mA41M](https://www.youtube.com/watch?v=AF8d72mA41M)）

**语域**：C 人物志。克制白描，用数字说话。

### 5A 诉讼（00:26:22–00:27:23）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:26:22.26–0:26:24.36 | This was all while the blue LED | 而这一切发生时，蓝光LED | |
| 0:26:24.36–0:26:28.32 | was generating hundreds of millions of dollars in sales. | 正带来数亿美元的销售额。 | |
| 0:26:28.32–0:26:32.01 | **Eiji** Ogawa had always seen Nakamura's stubborn individuality ［勘误］ | 小川英治一直把中村倔强的个性 | 人工字幕作 Eji；小川英治是创始人小川信雄的女婿、第二代社长 [E2] |
| 0:26:32.01–0:26:34.32 | as a liability, not a strength. | 看作包袱，而非长处。 | |
| 0:26:34.32–0:26:36.30 | The message was clear. | 意思再明白不过了。 | |
| 0:26:36.30–0:26:39.75 | In 2000, after more than 20 years at Nichia, | 2000年，在日亚干了20多年后， | |
| 0:26:39.75–0:26:42.00 | Nakamura left the company for the US, | 中村离开公司去了美国， | |
| 0:26:42.00–0:26:44.79 | where job offers had been pouring in. | 那边的工作邀约早已纷至沓来。 | |
| 0:26:44.79–0:26:46.98 | But his troubles with Nichia weren't over. | 但他和日亚的纠葛还没完。 | |
| 0:26:47.82–0:26:51.30 | He began consulting for Cree, another LED company. | 他开始给另一家LED公司科锐当顾问。 | Cree 用通行中文名“科锐” |
| 0:26:51.30–0:26:55.62 | Nichia was furious and sued him for leaking company secrets. | 日亚大怒，告他泄露公司机密。 | |
| 0:26:55.62–0:26:58.17 | Nakamura responded by counter-suing Nichia | 中村随即反诉日亚， | |
| 0:26:58.17–0:27:01.20 | for never properly compensating him for his invention, | 称公司从未为他的发明给过合理报酬， | |
| 0:27:01.20–0:27:03.46 | seeking $20 million. | 索赔2000万美元。 | 货币不换算 |
| 0:27:05.12–0:27:08.91 | In 2001, the Japanese courts ruled with Nakamura | 2001年，日本法院判中村胜诉， | **原片事实错误**，对白照译，更正走屏注，详见译注 |
| 0:27:08.91–0:27:12.93 | and ordered Nichia to pay him 10 times his initial request. | 判日亚支付他最初索赔额的10倍。 | “10 倍”对应最初的请求额，原始起诉书未见，未能独立核实 |
| 0:27:12.93–0:27:14.40 | But Nichia appealed | 但日亚提起上诉， | |
| 0:27:14.40–0:27:15.94 | and the case was eventually settled | 案子最终以和解收场， | |
| 0:27:15.94–0:27:18.26 | with a payout of $8 million. | 赔付800万美元。 | |
| 0:27:19.59–0:27:21.30 | In the end, this was only enough | 到头来，这笔钱 | |
| 0:27:21.30–0:27:23.28 | to cover Nakamura's legal fees. | 只够付中村的律师费。 | |

| 轨 | 时间码 | 屏注 | 依据 |
|---|---|---|---|
| 屏注 | 0:27:05.12–0:27:12.93 | 注：判决实为2004年1月，\N2001年是起诉年份 | [E1] |

> 译注（00:27:05）：2001 年是中村起诉的年份。东京地方法院判日亚支付 200 亿日元，是在 **2004 年 1 月 30 日**；2005 年 1 月 11 日双方在东京高等法院和解，日亚支付“合理报酬”6.0857 亿日元，另加利息损害金 2.3534 亿日元，合计 8.4391 亿日元 [E1]。顺带一提，日经中文网那篇人物稿的导语把“2004 年判决”写成了“2004 年起诉”，可见权威媒体也要回到一手来源去核。

### 5B 诺奖之后，蓝色（00:31:19–00:32:08）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:31:19.32–0:31:22.35 | Shortly afterwards, Nakamura publicly thanked Nichia | 获奖后不久，中村公开感谢日亚 | |
| 0:31:22.35–0:31:23.82 | for supporting his work, | 对他研究的支持， | |
| 0:31:23.82–0:31:26.13 | and he offered to visit and make amends, | 还提出登门拜访、修复关系， | 有直接采访佐证 [E3] |
| 0:31:26.13–0:31:28.77 | but they turned down his offer | 却被日亚拒绝了， | |
| 0:31:28.77–0:31:31.95 | and today their relationship is still cold. | 双方关系至今依然冷淡。 | |
| 0:31:48.78–0:31:51.21 | Throughout his entire journey, | 在这一路上， | |
| 0:31:51.21–0:31:53.34 | one thing has never changed. | 有一样东西从没变过。 | |
| 0:31:53.34–0:31:55.53 | What is your favorite color? | 你最喜欢什么颜色？ | |
| 0:31:55.53–0:31:56.36 | Oh, blue. | 哦，蓝色。 | 0.83 秒，正好达到最短时长 |
| 0:31:58.98–0:31:59.91 | Was it always blue? | 一直是蓝色吗？ | |
| 0:31:59.91–0:32:01.44 | Or only after you made the LED? | 还是做出LED之后才喜欢？ | |
| 0:32:01.44–0:32:03.97 | I was born in a fishing village. | 我出生在一个渔村。 | 初版作“海边”，丢了“渔村” |
| 0:32:03.97–0:32:04.80 | Fishing village. | 渔村。 | 重复照打时间，但只占 3 字 |
| 0:32:04.80–0:32:07.35 | In front of the house is awesome like, ocean. | 家门口就是大海，美极了。 | 非母语英语，中文译得自然，不模仿病句 |
| 0:32:07.35–0:32:08.43 | Blue always. | 一直是蓝色。 | |

#### 译者手记
“有点偏人物志？”是的，这期的骨架就是人物志，所以译法上要“少说一句”。最狠的一句是“到头来，这笔钱只够付中村的律师费”，不用加任何形容词。他后来想登门修复关系，日亚以“宝贵的时间应当留给研究”为由婉拒（Physics World 2014 年的直接采访）[E3]。至于他为什么喜欢蓝色，答案朴素得很：渔村，家门口就是海。初版把这句改写成“我出生在海边，最喜欢的颜色一直是蓝色”，还当作引文放进去，这是不行的：中村原话里没有“最喜欢”，那是 Derek 问的。

---

## 范文六：Veritasium 的未来（Veritasium, *The Future of Veritasium*, [piHGnG4LsmQ](https://www.youtube.com/watch?v=piHGnG4LsmQ)）

**语域**：D 第一人称独白。像朋友当面说话，不用公关腔。

### 6A 朝不保夕（00:03:42–00:04:50，节选）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:03:42.09–0:03:44.67 | But I have to acknowledge my biggest fear | 但我得承认我最大的恐惧， | |
| 0:03:44.67–0:03:46.44 | and what I think is the biggest challenge | 也是我眼中 | |
| 0:03:46.44–0:03:50.28 | facing any creator, which is precariousness. | 每个创作者面对的最大挑战：朝不保夕。 | precariousness 与下一句的 uncertainty 是两个概念，要分开译 |
| 0:03:50.28–0:03:53.13 | This is a job that comes with a lot of uncertainty. | 这份工作充满了不确定性。 | |
| 0:03:53.13–0:03:54.90 | I mean, how much you make in any given month | 你某个月能赚多少， | |
| 0:03:54.90–0:03:57.96 | depends on how many views your channel got in that month. | 取决于频道那个月的播放量。 | |
| 0:03:57.96–0:03:59.70 | And then, there's the comment section | 还有评论区， | |
| 0:03:59.70–0:04:01.74 | and the fact that your sense of self worth | 而且你对自身价值的感受， | |
| 0:04:01.74–0:04:05.58 | is basically tied to how well your videos are received. | 基本跟视频的反响绑在一起。 | |
| 0:04:05.58–0:04:07.95 | But by far, the biggest source of uncertainty | 但最大的不确定， | |
| 0:04:07.95–0:04:10.98 | is just not knowing when this is all going to end, | 是不知道这一切何时会结束： | |
| 0:04:10.98–0:04:12.87 | like when are you going to upload | 你什么时候会发出 | |
| 0:04:12.87–0:04:14.67 | your last successful video, | 最后一个火了的视频， | |
| 0:04:14.67–0:04:17.52 | when are you no longer going to be able to make a living | 什么时候再也没法 | |
| 0:04:17.52–0:04:20.01 | doing what you have been doing. | 靠现在做的事养活自己。 | |
| 0:04:20.01–0:04:23.22 | In 2018, I had a call with my contact at YouTube | 2018年，我和YouTube的对接人通电话， | |
| 0:04:23.22–0:04:26.91 | who told me I needed to quote, "Stay relevant." | 对方说，用他原话讲，我得“别过气”。 | quote 是“引用原话”的口头标记，译出来并加引号（Netflix 规范：空中引号） |
| 0:04:26.91–0:04:28.86 | Yeah, that stung a bit. | 嗯，这话有点扎心。 | |
| 0:04:40.38–0:04:41.49 | I know of other YouTubers | 我知道有些YouTuber | 半角字母按 0.5 计，9 字 / 1.11 秒 = 8.1 |
| 0:04:41.49–0:04:43.53 | who've been canceled or demonetized. | 有的遭到抵制，有的被取消了变现资格。 | 不用“塌房”“黄标”[F4]；18 字 / 2.04 秒 = 8.8 |
| 0:04:43.53–0:04:46.83 | I mean, there's just a million ways for things to go wrong | 事情出岔子的方式有一百万种， | |
| 0:04:46.83–0:04:50.85 | and only really one way for them to continue to go right. | 能一直顺下去的却只有一种。 | |

### 6B 半夜取硬盘（00:08:30–00:09:16）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:08:30.30–0:08:32.85 | You know, I was still editing about half of the videos, | 那时差不多一半视频还是我自己剪， | |
| 0:08:32.85–0:08:34.05 | and for the other half, | 另一半呢， | |
| 0:08:34.05–0:08:36.00 | I would often drive across Los Angeles | 我常常开车横穿洛杉矶， | |
| 0:08:36.00–0:08:36.83 | in the middle of the night | 大半夜的， | |
| 0:08:36.83–0:08:38.85 | to pick up a hard drive from my editor, | 去剪辑师那儿取硬盘， | |
| 0:08:38.85–0:08:41.34 | because this is the fastest method of data transfer | 因为我们发现，最快的传输方式 | 同句内有限重排（科普档案 3.2）：0.83 秒的下一条只能放 7 字以内 |
| 0:08:41.34–0:08:42.17 | that we worked out. | 就是这个。 | |
| 0:08:42.17–0:08:44.85 | And then I would drive back home, upload the file, | 然后开车回家，上传文件， | |
| 0:08:44.85–0:08:47.34 | and launch the video by 6:00 AM. | 赶在早上六点前发布视频。 | |
| 0:08:47.34–0:08:49.77 | I pulled more all-nighters that year | 那一年我熬的通宵， | |
| 0:08:49.77–0:08:51.87 | than any other year of my life, | 比我人生中任何一年都多， | |
| 0:08:51.87–0:08:53.61 | including university. | 包括大学时期。 | |
| 0:08:53.61–0:08:54.87 | There were many nights | 有很多个晚上， | |
| 0:08:54.87–0:08:57.06 | where instead of tucking my kids into bed, | 我没有哄孩子睡觉， | |
| 0:08:57.06–0:08:59.10 | I was downstairs in the office | 而是待在楼下办公室里 | |
| 0:08:59.10–0:09:01.47 | making videos for this channel. | 给这个频道做视频。 | |
| 0:09:01.47–0:09:03.87 | So, that is when my fiance told me something | 就在那时，我未婚妻说了一件 | |
| 0:09:03.87–0:09:04.86 | that I already knew, | 我早就清楚的事： | |
| 0:09:04.86–0:09:07.80 | which was that this was not sustainable. | 这样下去撑不住。 | |
| 0:09:07.80–0:09:09.96 | And yes, she was still my fiance | 没错，那时她还是我未婚妻， | |
| 0:09:09.96–0:09:12.48 | because even though we got engaged seven years previous | 因为虽然我们七年前就订了婚， | |
| 0:09:12.48–0:09:13.95 | and had three kids together, | 还有了三个孩子， | |
| 0:09:13.95–0:09:16.53 | we hadn't found the time to have a wedding. | 却一直没抽出空办婚礼。 | |

| 轨 | 时间码 | 屏注 | 依据 |
|---|---|---|---|
| 屏注 | 0:08:38.85–0:08:47.34 | 译者：“永远不要低估一辆满载磁带、\N在高速上飞驰的旅行车的带宽”——Tanenbaum | [F2] |

### 6C 巨石与列车（00:16:48–00:17:08）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:16:48.63–0:16:50.67 | And that's when it hit me | 就在那一刻，我突然意识到 | |
| 0:16:50.67–0:16:53.22 | that I am no longer doing this alone. | 我不再是一个人在干这件事了。 | |
| 0:16:53.22–0:16:56.43 | It's no longer just one guy pushing a boulder uphill. | 不再只是一个人推着巨石上山。 | 原片没点名西西弗斯，字幕不点 |
| 0:16:56.43–0:16:58.56 | Now, the team is like a juggernaut. | 如今，这支团队势不可挡， | |
| 0:16:58.56–0:17:01.08 | They're like this train barreling down the tracks | 像一列在铁轨上飞驰的火车， | |
| 0:17:01.08–0:17:02.64 | with their own momentum. | 凭着自己的势头一路向前。 | |
| 0:17:02.64–0:17:05.73 | So, I genuinely can't wait to see | 所以，我真的很期待看到 | |
| 0:17:05.73–0:17:08.22 | what we're able to accomplish together. | 我们一起能做成什么。 | |

#### 译者手记
“一开始听到 Derek 把它卖了很生气，看完释怀了”，我能理解。先把事实摆清楚：这不是整个卖掉。Electrify 在 2023-04-21 宣布完成对 Veritasium 的**多数股权投资**，Derek 本人保留部分股权，并成为 Electrify 的股东 [F1]。从片子里看，这是一次“把肉身扛着的苦差变成团队”的交接：他自己说，开支翻了两番，大部分花在团队身上（00:13:03）。
半夜开车横穿洛杉矶去取硬盘，“因为这是最快的数据传输方式”，计算机网络课上有句老话正好对应：“永远不要低估一辆满载磁带、在高速公路上飞驰的旅行车的带宽。”这句话出自 Andrew S. Tanenbaum 的教材《计算机网络》（*Computer Networks*），xkcd 的 *What If?* 第 31 期《FedEx Bandwidth》开篇就引用了它，注明“Andrew Tanenbaum, 1981”[F2]。Derek 的“硬盘快递”，正是这句话的家用版。
“一个人推着巨石上山”会让人想到西西弗斯（加缪《西西弗神话》，1942），但原片没有点名，所以字幕只译“推着巨石上山”，典故留在这里讲。

---

## 范文七：ASML 与“不理性的人”（Veritasium, *The Closest Thing We Have to Alien Technology*, [MiUHjLxm3V0](https://www.youtube.com/watch?v=MiUHjLxm3V0)）

**语域**：C 人物 + E 名言。**关键词**：reasonable / unreasonable 全片统一译“理性 / 不理性”。

### 7A 被笑下台（00:16:35–00:17:15）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:16:35.10–0:16:38.04 | Around five months later, Andy presented his findings | 大约五个月后，安迪在一场会议上 | Andrew（Andy）Hawryluk；“在一场会议上”提前一条，属同句内修饰语的有限重排（科普档案 3.2） |
| 0:16:38.04–0:16:39.60 | at a conference. | 公布了自己的成果。 | |
| 0:16:39.60–0:16:42.06 | But like Kinoshita, it was not the response | 可和木下一样， | 木下博雄，NTT；1986 年秋在日本应用物理学会发表 EUV 缩小投影成像 [G2] |
| 0:16:42.06–0:16:43.20 | he was hoping for. | 反响并非他所期待的。 | |
| 0:16:44.13–0:16:47.04 | It was extremely negative. | 反响极其负面。 | |
| 0:16:47.04–0:16:48.87 | That was the low point in my career. | 那是我职业生涯的最低谷。 | |
| 0:16:49.92–0:16:52.32 | I was literally laughed off the stage. | 我真是被人笑着轰下台的。 | |
| 0:16:52.32–0:16:56.70 | And I kid you not, every person who I looked up to | 不骗你，这个领域里 | 同句内有限重排（科普档案 3.2）：in the field 是修饰语，提前不泄露后文信息 |
| 0:16:56.70–0:16:57.53 | in the field, | 我仰慕的每个人 | 7 字 / 0.83 秒 = 8.4 |
| 0:16:57.53–0:16:58.62 | they were listening to my talk | 都在听我的报告， | |
| 0:16:58.62–0:17:00.75 | and they came up to the microphone | 然后一个个走到麦克风前， | |
| 0:17:00.75–0:17:04.32 | and told me basically why it wouldn't work, | 基本上就是告诉我这为什么行不通， | |
| 0:17:04.32–0:17:06.90 | how stupid an idea it was. | 这个想法有多蠢。 | |
| 0:17:06.90–0:17:09.78 | Later that week, I flew back and the following Monday, | 那周晚些时候我飞了回去，下周一， | |
| 0:17:09.78–0:17:11.76 | my boss asked me, "How did it go?" | 老板问我：“怎么样？” | |
| 0:17:12.66–0:17:13.96 | And I looked at him and I said, | 我看着他说： | |
| 0:17:13.96–0:17:15.87 | "I will never speak of it again." | “这事我再也不提了” | 引号内句末不加句号 |

### 7B 理性的人与不理性的人（00:51:38–00:52:50，节选）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:51:38.13–0:51:40.74 | It's completely unreasonable to think | 这么想完全不理性： | 关键词第一次出现，定为“不理性” |
| 0:51:40.74–0:51:43.05 | that you could make this artificial sun in a lab, | 以为能在实验室造出人造太阳， | |
| 0:51:43.05–0:51:45.33（合并） | that you could make these mirrors / that are this smooth | 能做出这么光滑的镜子， | |
| 0:51:45.33–0:51:49.62 | and that you could get the required overlay accuracy. | 还能达到所需的套刻精度。 | overlay accuracy 用半导体术语“套刻精度” |
| 0:51:49.62–0:51:50.94 | The reasonable thing is to think | 理性的想法是， | |
| 0:51:50.94–0:51:52.35 | that none of that is possible | 这些全都不可能， | |
| 0:51:52.35–0:51:55.29 | and to point out all the problems with each of them. | 再把每一项的问题都挑出来。 | |
| 0:51:55.29–0:51:57.57 | Which reminds me of this quote, | 这让我想起一句话： | **不补“萧伯纳说”**，出处放进译注 |
| 0:51:57.57–0:52:00.42 | the reasonable man adapts himself to the world. | “理性的人让自己适应世界” | |
| 0:52:00.42–0:52:02.58 | The unreasonable one persists | “不理性的人则执意” | |
| 0:52:02.58–0:52:05.34 | in trying to adapt the world to himself. | “让世界适应自己” | |
| 0:52:05.34–0:52:07.86 | Therefore, all progress depends | “因此，一切进步” | |
| 0:52:07.86–0:52:09.45 | on the unreasonable man. | “都有赖于不理性的人” | |
| 0:52:09.45–0:52:12.81 | Imagine if Andy and Kinoshita and all the others | 想象一下，如果安迪、木下和其他人 | |
| 0:52:12.81–0:52:14.40 | had been reasonable, | 当初都很理性， | 与名言同一个词，前后呼应 |
| 0:52:14.40–0:52:16.47 | we would have none of this. | 这一切都不会存在。 | |
| 0:52:16.47–0:52:18.51 | In fact, imagine what the world would be like | 甚至想象一下，如果世上 | |
| 0:52:18.51–0:52:21.18 | if everyone on it was reasonable. | 每个人都很理性，会是什么样？ | |
| 0:52:21.18–0:52:23.22 | It would probably be extremely boring. | 大概会无聊透顶。 | |
| 0:52:45.09–0:52:46.89 | And maybe at least to me, | 也许，至少对我来说， | |
| 0:52:46.89–0:52:50.22 | it's a reminder that it's good to be a little unreasonable, | 这提醒我，人不妨有点不理性， | |

> 译注（00:51:57）：这句名言出自萧伯纳《人与超人》（*Man and Superman*, 1903）的附录《革命者箴言》（*Maxims for Revolutionists*）“理性”（Reason）一节 [G1]。目前没有找到可核实译者和版本的通行中译，上面的译文为自译。“理性 / 不理性”是本片采用的**语境译法**，目的是让关键词前后呼应；“合乎常理 / 不循常理”等成对译法同样可行，只要全片统一。

#### 译者手记
“讲得好”，好就好在 Casper 把一句名言放进了整整 50 分钟的叙事里：一开头所有“理性”的人都说 EUV 不可能，结尾这句名言把局面翻了过来。初版把这句译成“理智的人 / 不讲理的人”：reasonable 与 unreasonable 本是一对反义词，译出来却成了不成对的两个词，而且“不讲理”带有原文没有的贬义。片子前后还会反复用到这对词，选一对成对的译法并贯穿全片，才能让结尾的翻转落地。这属于译法建议，不是事实错误。

---

## 范文八：反向突跳（Veritasium, *The most counterintuitive device you'll ever see*, [-QTkPfq7w1A](https://www.youtube.com/watch?v=-QTkPfq7w1A)）

**语域**：A 推导 + 实验现场。这一期的人工字幕是 **en-US 单行长条**（一条最长 131 字符），必须拆分，切点取自自动识别的逐词时间。

### 8A 开场（00:00:00–00:00:43）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:00:00.03–0:00:03.37 | This little mechanism shrinks when you try to stretch it. | 这个小装置，你一拉它，它反而缩短。 | |
| 0:00:03.63–0:00:06.97 | You try to pull it apart and all of a sudden it pulls back on you. | 你想把它拉开，它却突然往回拽你。 | |
| 0:00:07.01–0:00:08.39 | That's so weird, right? | 是不是很怪？ | |
| 0:00:09.61–0:00:11.49 | Here it is under controlled conditions. | 来看看受控条件下的实验。 | |
| 0:00:11.69–0:00:13.88（拆分） | There's a cup hanging from the mechanism, | 装置下挂着一个杯子， | 切点：“But” 13.92 秒 |
| 0:00:13.92–0:00:16.37（拆分） | but now look what happens as you add water to it. | 看看往里加水会怎样。 | |
| 0:00:16.73–0:00:18.63 | All of a sudden the cup shoots up. ［勘误］ | 杯子突然往上一蹿。 | 人工字幕作 All of a suddenly |
| 0:00:19.11–0:00:21.16（拆分） | The amount it shoots up is tiny, | 蹿的幅度很小， | 切点：“But” 21.20 秒 |
| 0:00:21.20–0:00:23.80（拆分） | but the physics behind it is so counterintuitive, | 但背后的物理太反直觉了， | 再拆一刀：原后半条按词断行首行 50 字符；切点取 “nobody” 23.84 秒 |
| 0:00:23.84–0:00:25.45（拆分） | nobody thought it was possible. | 谁都没想到能实现。 | |
| 0:00:25.55–0:00:27.17 | It feels like it violates physics. | 感觉就像违反了物理定律。 | |
| 0:00:27.35–0:00:28.35 | That's why it's fun. | 这才好玩。 | |
| 0:00:28.67–0:00:30.84（拆分） | The paradox that controls this mechanism | 支配这个装置的悖论， | 切点：“governs” 30.88 秒 |
| 0:00:30.88–0:00:34.36（拆分） | governs everything from mechanical systems to food chains, | 支配着一切：从机械系统到食物链， | 切点：“from” 34.40 秒 |
| 0:00:34.40–0:00:36.71（拆分） | from traffic jams to power grids. | 从交通拥堵到电网。 | |
| 0:00:37.09–0:00:40.11 | And to understand it, you just need to ask a simple question. | 而要理解它，只需问一个简单的问题： | |
| 0:00:40.11–0:00:43.65 | What will happen to this weight if you cut the green rope? | 剪断这根绿绳，这个重物会怎样？ | |

### 8B 命名：反向突跳（00:16:35–00:17:13）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:16:35.52–0:16:37.68 | And this is the way all things snap. | 所有东西的突跳都是这样。 | snap(-through) 用力学术语“突跳” |
| 0:16:38.12–0:16:41.27 | Everything used to fail in the direction of the applied force | 过去，一切失稳都顺着外力的方向， | |
| 0:16:41.27–0:16:46.44 | until this mechanism came about, doing the exact opposite of snapping. | 直到这个装置出现，跟突跳反着来。 | |
| 0:16:46.92–0:16:48.74 | Call it counter-snapping. | 不妨叫它“反向突跳”。 | 论文术语 countersnapping [H1]；中文为解释性译名 |
| 0:16:49.12–0:16:53.68 | Imagine that gust of wind blows under your umbrella, but instead of flipping out, | 想象一阵风吹进伞底，伞没有往外翻， | |
| 0:16:53.68–0:16:55.92 | your umbrella suddenly closes in. | 反而突然合拢了。 | |
| 0:16:56.18–0:16:59.56 | Or you try to pull apart a straw and the joints suddenly contract. | 或者你去拉一根吸管，关节却突然收缩。 | |
| 0:17:00.18–0:17:03.08 | The wind is pushing on my umbrella, but instead of it folding out... | 风推着我的伞，可伞没往外翻… | 话被接过去，用省略号 |
| 0:17:03.08–0:17:06.64 | It would push itself against the wind to close itself. | 它会顶着风自己合上。 | 换人，但一条只有一人，不加 `-` |
| 0:17:06.71–0:17:08.57 | But it feels like it violates physics. | 可感觉像是违反了物理定律。 | |
| 0:17:09.27–0:17:11.24（拆分） | It's just so counterintuitive | 这太反直觉了： | 原条 91 字符，超过英文 2×42 的上限；切点取 “that” 1031.28 秒 |
| 0:17:11.28–0:17:13.84（拆分） | that the displacement is in the other direction to the force. | 位移竟和力的方向相反。 | |

#### 译者手记
“有趣”，而且这期的考据比我原先以为的要扎实。我一开始怀疑初版的“AMOLF 2025 PNAS”是编的，查下来是真的：Ducarme、Weber、van Hecke、Overvelde，*Exotic mechanical properties enabled by countersnapping instabilities*，PNAS 122(16), 2025 [H1]。“反向收缩”的思想还可以追到 2012 年 Nicolaou 和 Motter 在 *Nature Materials* 上的理论工作。片子开头那个“剪绳反升”的弹簧装置，出自 Cohen 和 Horowitz 1991 年发表在 *Nature* 上的论文 [H2]；背后的交通版本就是布雷斯悖论（Braess, 1968）。1990 年纽约封闭 42 街的故事，最常被引用的是 Gina Kolata 当年 12 月 25 日在《纽约时报》的报道 [H3]（原网页需要 JavaScript，题名和日期经学术机构页面交叉确认）。
初版在这里出的错是**张冠李戴**：把《史密斯圆图》那期的章节名 “This Circuit Gets Better When You Break It” 挂到了这期上。

---

## 范文九：Starbase 之旅（Everyday Astronaut, *Starbase Tour with Elon Musk [PART 1]*, [t705r8ICkRw](https://www.youtube.com/watch?v=t705r8ICkRw)）

**语域**：B 走拍访谈 + 工程方法论。**注意**：常被归到这期的 “The best part is no part”，在本片的人工字幕和自动识别里**都检索不到**，不要说成出自这期。

### 9A 五步法：前两步（00:13:34–00:14:01）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:13:34.67–0:13:36.81 | the sort of five step process. | 就是那个五步流程。 | |
| 0:13:36.81–0:13:38.74 | First make your requirements less dumb, | 第一步，让你的需求别那么蠢， | 保留 dumb 的冲劲，不译成“优化需求” |
| 0:13:38.74–0:13:40.36 | your requirements are definitely dumb. | 你的需求肯定是蠢的。 | |
| 0:13:40.36–0:13:42.88 | It does not matter who gave them to you. | 不管是谁给你提的。 | |
| 0:13:42.88–0:13:44.25 | It's particularly dangerous, | 尤其危险的是， | |
| 0:13:44.25–0:13:46.31 | if a smart person gave you the requirements, | 需求要是聪明人提的， | |
| 0:13:46.31–0:13:48.26 | because you might not question them enough. | 因为你可能不会充分质疑。 | |
| 0:13:48.26–0:13:50.63（合并） | Yeah, you might take it as like gospel. / Like you have to do this. | 是，可能会奉为圭臬，非照做不可。 | 换人（人工字幕标 [Tim]）；整条只有一人，不加 `-` |
| 0:13:50.63–0:13:52.49 | Everyone's wrong, no matter who you are, | 不管你是谁，都会出错， | |
| 0:13:52.49–0:13:54.74 | everyone's wrong some of the time. | 每个人都有错的时候。 | |
| 0:13:54.74–0:13:56.93 | So **make** requirements less dumb, ［勘误］ | 所以先让需求别那么蠢， | 人工字幕作 “So mega requirements is less dumb” |
| 0:13:56.93–0:14:00.52 | then try very hard to delete the part or process. | 然后，尽全力删掉零件或流程。 | |
| 0:14:00.52–0:14:01.84 | This is actually very important. | 这一点非常重要。 | |

### 9B 需求要署名（00:16:00–00:16:23）

| 时间码 | 英文 | 中文 | 要点 |
|---|---|---|---|
| 0:16:00.87–0:16:02.78 | Whatever requirement or constraint you have, | 不管你有什么需求或约束， | |
| 0:16:02.78–0:16:04.80 | it must come with a name, not a department. | 都得落到具体的人名上，而不是部门。 | |
| 0:16:04.80–0:16:06.87 | 'Cause you can't ask the departments, | 因为你没法去问一个部门， | |
| 0:16:06.87–0:16:08.61 | you have to ask a person, | 你得去问一个人， | |
| 0:16:08.61–0:16:10.71 | and that person who's putting forward, | 而提出这项需求 | |
| 0:16:10.71–0:16:13.34 | the requirement or constraint must agree that | 或约束的人必须同意， | |
| 0:16:13.34–0:16:16.04 | they must take responsibility for that requirement. | 由自己为这项需求负责。 | |
| 0:16:16.04–0:16:18.24 | Otherwise you could have a requirement that basically | 不然，你可能会碰上这种需求： | |
| 0:16:18.24–0:16:20.58 | an intern two years ago randomly came up with, | 两年前某个实习生随口提的， | |
| 0:16:20.58–0:16:23.53 | off the cuff and they're not even at the company anymore. ［勘误］ | 而那人早就不在公司了。 | 人工字幕作 “they're not even have the company anymore” |

#### 译者手记
马斯克的五步法：质疑并改进需求 → 删除零件或流程 → 简化、优化 → 缩短迭代周期 → 自动化。这是 CleanTechnica 对这期视频 13:32–28:24 的整理 [I1]，中文是归纳译法，没有官方定译。马斯克自己也强调顺序：前面没删干净，后面加速、自动化只会更快地做错事（00:21:57 起，他说自己“亲手犯过这个错”）。

---

## 附录 A：片级术语表（节选）

| 英文 | 中文 | 说明与出处 |
|---|---|---|
| aerospike (engine) | 气尖发动机（科普）／塞式喷管（发动机）（专业） | 北航学报 2007, 33(09)；中文维基“气尖引擎”条目 [A1] |
| toroidal / linear aerospike | 环形／直排式（线性）塞式喷管 | 航空学报 2023 [A2] |
| bell nozzle | 钟形喷管 | 同上 |
| throat | 喉部 | 北航专利 CN1224779C [A3] |
| altitude compensation | 高度补偿 | [A1][A2] |
| regenerative cooling (regen) | 再生冷却 | [A1] |
| cryogenic (propellant) | 低温（推进剂）；极低温热控场景才用“深低温/深冷” | 《空间科学学报》2024 |
| unpressurized region | 非增压区 | 民航局 CTSO-C79 |
| flange | 法兰 | 《导弹与航天运载技术》 |
| reflection coefficient | 反射系数（= 反射波/入射波） | ADI 中文资料；GB/T 11313.201—2018 [D1] |
| characteristic impedance | 特性阻抗 | ADI 中文资料 [D1] |
| forward / reflected wave | 入射波／反射波 | [D1] |
| lossless line | 无耗传输线（ADI 作“无损传输线”） | 本规范取“无耗传输线”，全片统一 |
| overlay accuracy | 套刻精度 | 半导体光刻通行用语 |
| phonon / roton | 声子／旋子 | 凝聚态通行用语 |
| superfluid(ity) | 超流体／超流 | |
| snap(-through) / countersnapping | 突跳／反向突跳 | 后者为解释性译名 [H1] |
| reasonable / unreasonable（ASML 期） | 理性／不理性 | 全片统一 |

## 附录 B：参考文献（访问日期均为 2026-11-28；“检索可见”表示正文只在搜索索引中读到）

**A 气尖**
- [A1] 王长辉, 刘宇, 廖云飞. 塞式喷管热试实验和数值模拟. 北京航空航天大学学报, 2007, 33(09): 1009–1012. https://bhxb.buaa.edu.cn/bhzk/article/id/9412 —— 支撑：塞式喷管、高度补偿、再生冷却等术语
- [A2] 两相流对固体火箭发动机塞式喷管性能的影响. 航空学报, 2023, 44(16). https://hkxb.buaa.edu.cn/CN/Y2023/V44/I16/127890 —— 支撑：环喉型塞式喷管、钟形喷管
- [A3] 北京航空航天大学. 塞式喷管. 中国专利 CN1224779C. https://patents.google.com/patent/CN1224779C/zh —— 支撑：喉部、膨胀比
- [A4] Mazda. Rotary Engine Timeline. 2023-10-30. https://newsroom.mazda.com/en/publicity/release/2023/202310/231030b.html —— 支撑：RX-7（1978）、787B 勒芒夺冠（1991）、RX-8（2003–2012）
- [A5] 汽车之家论坛. Rebirth汽车_小周. 2016-09-22. https://club.autohome.com.cn/bbs/threadowner/758c4ffaff697a0d/56410948-1.html —— 支撑：“转子信仰”在社区中的用例

**B 星际工厂**
- [B1] Boeing. Qualification Testing on X-33 Flight Engines Begin. 2001-02-07. https://boeing.mediaroom.com/2001-02-07-Qualification-Testing-on-X-33-Flight-Engines-Begin —— 支撑：XRS-2200 线性塞式喷管发动机
- [B2] Starship flight test 4. Wikipedia. https://en.wikipedia.org/wiki/Starship_flight_test_4 —— 支撑：IFT-4 于 2024-06-06 进行；SpaceX 有意移除两块瓦、一块换成更薄的瓦（该条目引 SpaceX 的任务说明）
- [B3] Stoke Space. Building Rockets to Fly and Fly Again. 2024-11-25. https://www.stokespace.com/news/building-rockets-to-fly-and-fly-again —— 支撑：隔热罩与发动机一体化，再入时用液氢冷却（晚于视频，作事后佐证）
- [B4] Stoke Space Technologies. Annular aerospike nozzle with widely-spaced thrust chambers… US12152553B2（授权 2024-11-26）. https://patents.google.com/patent/US12152553B2/en —— 支撑：Stoke 方案与塞式喷管的直接关联
- [B5] Stoke Space. Introducing Andromeda. 2025-02-13. https://www.stokespace.com/news/introducing-andromeda —— 支撑：Andromeda 上面级发动机（晚于视频，作事后佐证）

**C 超流**
- [C1] Balibar S. Who discovered superfluidity? Il Nuovo Saggiatore, 2018, 34(3–4). https://www.ilnuovosaggiatore.sif.it/article/142 ；Balibar S. The Discovery of Superfluidity. J Low Temp Phys, 2007, 146: 441–470. DOI 10.1007/s10909-006-9276-7
- [C2] Burton E F. Viscosity of Helium I and Helium II. Nature, 1935, 135: 265. https://www.nature.com/articles/135265a0 —— 支撑：1935 年多伦多的黏度测量；另见 Wilhelm, Misener & Clark, Proc. R. Soc. A 151, 342 (1935), DOI 10.1098/rspa.1935.0153（经 [C1] 的参考文献交叉确认）
- [C3] Kapitza P. Viscosity of Liquid Helium below the λ-Point. Nature, 1938, 141: 74. DOI 10.1038/141074a0 ；Allen J F, Misener A D. Flow of Liquid Helium II. Nature, 1938, 141: 75. DOI 10.1038/141075a0
- [C4] Бессараб М. Так говорил Ландау（《朗道如是说》）. 2003. ISBN 5-9221-0363-6。书中收录卡皮察致斯大林信（1938-04-28）、致贝利亚担保信（1939-04-26），转载于俄罗斯科学院西伯利亚分院国立公共科技图书馆网页 https://www.prometeus.nsc.ru/archives/exhibits/landau/speak1.ssi （注：该页未标明致莫洛托夫信的具体日期）；获释日期见弗拉基米尔州科学图书馆 https://library.vladimir.ru/news/ot-arximeda-do-xokinga-lev-davidovich-landau.html
- [C5] Barenghi C F, McClintock P V E, Muirhead C M. Vinen's Energy Barrier. J Low Temp Phys, 2023, 212: 185–213. DOI 10.1007/s10909-023-02945-7（数值在检索可见的正文中）；Donnelly R J. The two-fluid theory and second sound in liquid helium. Physics Today, 2009, 62(10): 34. DOI 10.1063/1.3248499
- [C6] Reppy J D, Depatie D. Persistent Currents in Superfluid Helium. Phys. Rev. Lett., 1964, 12: 187. DOI 10.1103/PhysRevLett.12.187
- [C7] 托马斯·库恩. 科学革命的结构（张卜天 译）. 北京大学出版社, 2022. ISBN 9787301330661

**D 史密斯圆图**
- [D1] ADI. 阻抗匹配与史密斯(Smith)圆图：基本原理. https://www.analog.com/cn/resources/technical-articles/impedance-matching-and-smith-chart-impedance-maxim-integrated.html —— 支撑：“反射系数定义为反射波电压与入射波电压之比”、特性阻抗、归一化阻抗、导纳
- [D2] ETHW. Smith Chart. https://ethw.org/Smith_Chart —— 支撑：Smith（Electronics, 1939-01）与水桥东作（1937-12）各自独立提出；Inan A S. Remembering Phillip H. Smith on his 100th Birthday. IEEE AP-S 2005, DOI 10.1109/APS.2005.1552450（原链接已失效，存档：https://web.archive.org/web/20230722201416/https://faculty.up.edu/ainan/aps2005inanMarch05.pdf）
- [D3] Popular Electronics, 1991-07. https://www.worldradiohistory.com/Archive-Poptronics/90s/91/PE-1991-07.pdf ；与非网 https://www.eefocus.com/article/1988242.html —— 支撑：“black magic”“玄学电路”说法的用例（不代表起源）
- [D4] 视频描述章节列表（镜像）. https://deepwatch.fenilsonani.com/watch/GK2pZ_oVU1o —— 支撑：30:42 章节名为 “This Circuit Gets Better When You Break It”

**E 蓝光 LED**
- [E1] 日亚化学. 和解公告（2005-01-11）. https://www.nichia.co.jp/en/newsroom/2005/2005_011101.html —— 支撑：JPY 608,570,000 + 利息 JPY 235,340,000；东京地方法院 2004-01-30 判 200 亿日元（法院 PDF https://www.courts.go.jp/ip/vc-files/ip/file/061207_08_3.pdf，检索可见）
- [E2] 日亚化学. 沿革. https://www.nichia.co.jp/en/about_nichia/history.html ；Japan Inc 采访 https://www.japaninc.com/article.php?articleID=53 —— 支撑：创始人小川信雄、社长 Eiji Ogawa
- [E3] Physics World. LED firm rejects Nobel laureate's olive branch. 2014-11. https://physicsworld.com/a/led-firm-rejects-nobel-laureates-olive-branch/ —— 支撑：2001 年起诉、2004 年判决、2005 年和解；获奖后提出拜访被婉拒

**F Veritasium 的未来**
- [F1] Electrify. Electrify completes majority investment in Veritasium. 2023-04-21. https://www.electrify.video/news/electrify-completes-majority-investment-in-veritasium
- [F2] Munroe R. FedEx Bandwidth. What If? #31. https://what-if.xkcd.com/31/ —— 支撑：引 “Never underestimate the bandwidth of a station wagon full of tapes hurtling down the highway. –Andrew Tanenbaum, 1981”；原句见 Tanenbaum《计算机网络》（*Computer Networks*）物理层“磁介质”一节（本次经 xkcd 与检索到的书页摘录核对，未取得原书页码）
- [F3] University of Sydney. An element of truth. 2024-11-05. https://www.sydney.edu.au/news-opinion/news/2024/11/05/the-element-of-truth.html —— 支撑：Derek Muller 2008 年获悉尼大学博士（与出售无关）
- [F4] 香港中文大学新闻与传播学院 *uBeat*. 2020-04-28. https://ubeat.com.cuhk.edu.hk/148-yellowlabel/ （黄标 = 分成大减，红标 = 无收益）；中国新闻网转中国青年报. 2021-03-03. https://www.chinanews.com/yl/2021/03-03/9422988.shtml （塌房 = 偶像人设崩塌）

**G ASML**
- [G1] Shaw G B. Maxims for Revolutionists（*Man and Superman*, 1903）. https://www.panarchy.org/shaw/maxims.1903.html
- [G2] 山崎贞一奖（第 10 回，2010）木下博雄. https://www.mst.or.jp/yamazaki/english/winners/semiconductor/semiconductor2010_en.html —— 支撑：木下博雄（NTT）1986 年提出 EUV 光刻并完成缩小曝光实验

**H 反向突跳**
- [H1] Ducarme P, Weber B, van Hecke M, Overvelde J T B. Exotic mechanical properties enabled by countersnapping instabilities. PNAS, 2025, 122(16): e2423301122. DOI 10.1073/pnas.2423301122 ；全文 https://pmc.ncbi.nlm.nih.gov/articles/PMC12036990/
- [H2] Cohen J E, Horowitz P. Paradoxical behaviour of mechanical and electrical networks. Nature, 1991, 352: 699–701. DOI 10.1038/352699a0 ；Braess D. Über ein Paradoxon aus der Verkehrsplanung. Unternehmensforschung, 1968, 12: 258–268. DOI 10.1007/BF01918335
- [H3] Kolata G. What if They Closed 42d Street and Nobody Noticed? The New York Times, 1990-12-25（原网页 403；题名、日期经 https://supernet.isenberg.umass.edu/braess/braess-new.html 确认）

**I Starbase**
- [I1] CleanTechnica. Elon Musk Reveals His 5-Step Engineering Protocol. 2021-08-16. https://cleantechnica.com/2021/08/16/elon-musk-reveals-his-5-step-engineering-protocol/
