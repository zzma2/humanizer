# Chinese & Bilingual AI-Tell Reference

Load this guide alongside `SKILL.md` when humanizing Chinese prose, bilingual academic writing, or English drafts translated from Chinese.

## 1. High-Frequency Chinese AI Patterns

| Pattern | Typical AI Phrasing | Natural Human Revision |
|---|---|---|
| **Not-X-but-Y staging** | 不仅在于……更在于……；不是……而是……（否定没人提出的前提） | 直接陈述真正原因或核心判断；仅在纠正真实误解时保留对比 |
| **Inflated verbs & nouns** | 凸显了、彰显了、赋能、抓手、闭环、生态、范式、维度、底层逻辑、全链路、深度剖析 | 用具体动作与客观词替换（如“说明”“暴露”“支持”“流程”“指标”） |
| **Mechanical transition clusters** | 此外、值得一提的是、值得注意的是、显而易见、综上所述、总而言之、归根结底、本质上 | 依靠句间逻辑自然推进；删去无信息量的发语词，只在真正转折或递进处用“但”“同时” |
| **Forced triads (四字格/三连排比)** | 高效、精准、可靠；系统性、全面性、前瞻性；从……到……再到…… | 只保留有独立信息量的项，拆开讲清具体含义，别为了凑三个凑字数 |
| **Empty closer / moralizing tail** | 这正是……的核心价值所在；为未来研究奠定了坚实基础；具有深远的理论与实践意义 | 停在最后一个具体事实、局限或可验证的下一步建议上 |
| **Nominalization & translated passive** | 进行了系统性的评估；实现了对……的有效提升；在……方面展现出显著优势 | 恢复主语与直接动词（如“系统评估了……”“将准确率提高了……”） |
| **Chat / outline residue** | 下面我们将从以下几个方面展开探讨；具体来说，包含以下几点 | 直接进入实质内容，去掉报幕句 |

## 2. Chinese-to-English Academic Friction ("Chinglish + LLM Compression")

When Chinese researchers draft or translate into English with an LLM, two habits compound `arXiv:2610.29162` friction:

1. **Translating long pre-nominal Chinese modifiers (`的`-chains) into English stacked noun compounds (§27):**
   - *CN source:* 基于知识图谱引导的临床推理过程奖励验证机制
   - *AI literal stack:* `knowledge-graph-guided clinical reasoning process reward verification mechanism`
   - *Natural English:* `a process reward model that verifies clinical reasoning steps against a knowledge graph`
2. **Literal topic-prominent openings becoming inanimate active subjects (§29):**
   - *AI literal:* `This table reflects the core assumptions and decides deployment feasibility.`
   - *Natural English:* `Table II lists the core assumptions and deployment constraints for each family.`
3. **Overusing formal transitions to mimic Chinese `此外 / 然而 / 综上所述` (§33):**
   - Replace repetitive sentence-initial `Moreover,`, `Furthermore,`, `Additionally,`, `Nevertheless,`, and `Overall,` with direct causal or contrastive links (`because`, `although`, `yet`, `by contrast`, or simply starting with the subject).

## 3. Protection Rules for Chinese Text

- Keep technical terms, proper names, standard Chinese journal terminology, and direct quotes verbatim.
- Preserve deliberate parallel rhythm in essays or speeches, and keep casual chat phrasing intact unless mechanical AI wrappers appear.
- Run `python scripts/audit_prose.py --mode zh <file>` to catch mechanical Chinese AI phrases and punctuation tells before finalizing.
