# Bibliography

The sources behind MIA's benchmarks and concepts, collected from the design notes of this repository. Each section names the note where the source is discussed.

**How to read it**
- Being listed means a source was used or considered. It does not mean that MIA implements the method, or that MIA reproduced its results.
- Most papers were read as abstracts or summaries only. Those marked **[read]** were read in full or in the parts that matter. Read a paper itself before you quote a number from it. `ui/RESEARCH_FINDINGS.md` says source by source how well 28 of them were checked.
- Authors, titles and years were compared with arXiv, Crossref, DataCite or the ACL Anthology on 2026-12-31. The year of an arXiv entry is the year of its first version. Entries marked **[unchecked]** could not be compared.

## 1. Benchmarks and data sets

### 1.1 Used in evaluation suites

- Tal Schuster, Adam Fisch, Regina Barzilay (2021). *Get Your Vitamin C! Robust Fact Verification with Contrastive Evidence*. NAACL 2021. [arXiv:2103.08541](https://arxiv.org/abs/2103.08541) – **VitaminC**, claims with contrastive evidence. CC BY-SA 3.0 with Wikipedia terms, so its cases and results are never committed. Data: [tals/vitaminc](https://huggingface.co/datasets/tals/vitaminc)
- **Wikidata**, true values for the number claims of `eval/suites/verdicts_wikidata`; the false twins are made by a seeded rule. CC0. [query.wikidata.org](https://query.wikidata.org/)

The VitaminC suite exists only on the machine that built it. Both suites are built by `tools/make_external_suite.py`. The other suites in `eval/suites/` have no public benchmark as their recorded source: their `suite.json` files describe them (hand-written claims, small fictional worlds, generated calculations).

### 1.2 Reviews used as reference cases (drafts)

Built by `tools/build_review_cases.py`; the suite is a draft and its labels are not confirmed. Details: `ui/REQUIREMENTS_RESEARCH.md`, "Status of phase 2c".

- Gomes, C., Thule, C., Broman, D., Larsen, P. G., Vangheluwe, H. (2018). *Co-Simulation: A Survey*. ACM Computing Surveys 51(3). [doi:10.1145/3179993](https://doi.org/10.1145/3179993)
- Rütz (2019). *DevOps: A Systematic Literature Review.* Seminar paper. **[unchecked]**
- Argoul (2012). *Overview of Inverse Problems.* Lecture notes. **[unchecked]**
- Nayak (2019). *Inverse Problems, Regularization and Its Applications.* Dissertation, chapters 1 to 5. **[unchecked]**

### 1.3 Documents used to test the context graph builder

Sample texts, not benchmarks. Lists: `spikes/lightrag/fetch_docs.py`, `spikes/lightrag/fetch_docs_n6.py`, `specs/mia/goals/G-V4.CTXQUALITY/research.md`.

- Patrick Lewis, Ethan Perez, Aleksandra Piktus et al. (2020). *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks*. NeurIPS 2020. [arXiv:2005.11401](https://arxiv.org/abs/2005.11401) – abstract
- Zirui Guo, Lianghao Xia, Yanhua Yu et al. (2024). *LightRAG: Simple and Fast Retrieval-Augmented Generation*. [arXiv:2410.05779](https://arxiv.org/abs/2410.05779) – abstract; also the tool compared with the builder, [HKUDS/LightRAG](https://github.com/HKUDS/LightRAG)
- Yunfan Gao, Yun Xiong, Xinyu Gao et al. (2023). *Retrieval-Augmented Generation for Large Language Models: A Survey*. [arXiv:2312.10997](https://arxiv.org/abs/2312.10997) – introduction
- Wikipedia, eight articles: Retrieval-augmented generation, Knowledge graph, Systematic review, Peer review, Prompt injection, Citation, Meta-analysis, Ontology (information science); and one Wikinews article. Their text is under Creative Commons licences.
- Amaro, R., Pereira, R., da Silva, M. M. (2025). *Mapping DevOps capabilities to the software life cycle: A systematic literature review*. Information and Software Technology 177, 107583. [doi:10.1016/j.infsof.2024.107583](https://doi.org/10.1016/j.infsof.2024.107583)
- Amaro, R., Pereira, R., Mira da Silva, M. (2024). *DevOps Metrics and KPIs: A Multivocal Literature Review*. ACM Computing Surveys 56(9). [doi:10.1145/3652508](https://doi.org/10.1145/3652508)
- Leonardo Leite, Carla Rocha, Fabio Kon et al. (2019). *A Survey of DevOps Concepts and Challenges*. ACM Computing Surveys 52(6). [arXiv:1909.05409](https://arxiv.org/abs/1909.05409)
- Ashley Gwangwadza, Ridewaan Hanslo (2022). *Factors that Contribute to the Success of a Software Organisation's DevOps Environment: A Systematic Review*. [arXiv:2211.04101](https://arxiv.org/abs/2211.04101)
- DORA (2024). *Accelerate State of DevOps Report 2024.* **[unchecked]**

### 1.4 Examined, not adopted

Licences and fitness: `specs/mia/explore-skill-rework/public-benchmarks.md`. `tools/fetch_benchmarks.py` can download SciFact, SciERC and Re-DocRED for personal tests.

- David Wadden, Shanchuan Lin, Kyle Lo et al. (2020). *Fact or Fiction: Verifying Scientific Claims*. EMNLP 2020. [arXiv:2004.14974](https://arxiv.org/abs/2004.14974) – **SciFact**, [allenai/scifact](https://github.com/allenai/scifact)
- De Bruin, J., Ma, Y., Ferdinands, G., Teijema, J., Van de Schoot, R. (2023). *SYNERGY: Open machine learning dataset on study selection in systematic reviews*. DataverseNL. [doi:10.34894/HE6NAQ](https://doi.org/10.34894/HE6NAQ) – **SYNERGY**, CC0
- Yuan Yao, Deming Ye, Peng Li et al. (2019). *DocRED: A Large-Scale Document-Level Relation Extraction Dataset*. ACL 2019. [arXiv:1906.06127](https://arxiv.org/abs/1906.06127) – **DocRED**, [thunlp/DocRED](https://github.com/thunlp/DocRED)
- Qingyu Tan, Lu Xu, Lidong Bing et al. (2022). *Revisiting DocRED: Addressing the False Negative Problem in Relation Extraction*. EMNLP 2022. [arXiv:2205.12696](https://arxiv.org/abs/2205.12696) – **Re-DocRED**, [tonytan48/re-docred](https://github.com/tonytan48/re-docred)
- Yi Luan, Luheng He, Mari Ostendorf et al. (2018). *Multi-Task Identification of Entities, Relations, and Coreference for Scientific Knowledge Graph Construction*. EMNLP 2018. [arXiv:1808.09602](https://arxiv.org/abs/1808.09602) – **SciERC**, [project page](http://nlp.cs.washington.edu/sciIE/)
- Edoardo Debenedetti, Jie Zhang, Mislav Balunović et al. (2024). *AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents*. [arXiv:2406.13352](https://arxiv.org/abs/2406.13352) – **AgentDojo**, [ethz-spylab/agentdojo](https://github.com/ethz-spylab/agentdojo)
- Qiusi Zhan, Zhixiang Liang, Zifan Ying et al. (2024). *InjecAgent: Benchmarking Indirect Prompt Injections in Tool-Integrated Large Language Model Agents*. Findings of ACL 2024. [arXiv:2403.02691](https://arxiv.org/abs/2403.02691) – **InjecAgent**, [uiuc-kang-lab/InjecAgent](https://github.com/uiuc-kang-lab/InjecAgent)
- Jingwei Yi, Yueqi Xie, Bin Zhu et al. (2023). *Benchmarking and Defending Against Indirect Prompt Injection Attacks on Large Language Models*. KDD 2025. [arXiv:2312.14197](https://arxiv.org/abs/2312.14197) – **BIPIA**, [microsoft/BIPIA](https://github.com/microsoft/BIPIA)

### 1.5 Related benchmarks discussed in the notes

- Di Wu, Hongwei Wang, Wenhao Yu et al. (2024). *LongMemEval: Benchmarking Chat Assistants on Long-Term Interactive Memory*. ICLR 2025. [arXiv:2410.10813](https://arxiv.org/abs/2410.10813) – the five memory abilities behind the memory sample
- Adyasha Maharana, Dong-Ho Lee, Sergey Tulyakov et al. (2024). *Evaluating Very Long-Term Conversational Memory of LLM Agents*. [arXiv:2402.17753](https://arxiv.org/abs/2402.17753) – LoCoMo
- Akari Asai, Jacqueline He, Rulin Shao et al. (2024). *OpenScholar: Synthesizing Scientific Literature with Retrieval-augmented LMs*. [arXiv:2411.14199](https://arxiv.org/abs/2411.14199) – ScholarQABench
- Michael D. Skarlinski, Sam Cox, Jon M. Laurent et al. (2024). *Language agents achieve superhuman synthesis of scientific knowledge*. [arXiv:2409.13740](https://arxiv.org/abs/2409.13740) – PaperQA2 and LitQA2
- Samir Abdaljalil, Erchin Serpedin, Hasan Kurban (2026). *IsoSci: A Benchmark of Isomorphic Cross-Domain Science Problems for Evaluating Reasoning versus Knowledge Retrieval in LLMs*. [arXiv:2607.01431](https://arxiv.org/abs/2607.01431)
- Yuanhao Shen, Daniel Xavier de Sousa, Ricardo Marçal et al. (2025). *IDRBench: Understanding the Capability of Large Language Models on Interdisciplinary Research*. [arXiv:2507.15736](https://arxiv.org/abs/2507.15736)
- Zhishang Xiang, Chuanjie Wu, Qinggang Zhang et al. (2025). *When to use Graphs in RAG: A Comprehensive Analysis for Graph Retrieval-Augmented Generation*. [arXiv:2506.05690](https://arxiv.org/abs/2506.05690) – GraphRAG-Bench

## 2. Measuring and judging

Notes: `ui/REQUIREMENTS_CORE.md` (section 14), `specs/mia/eval-drafts/review-design.md`, `specs/mia/goals/G-V4.CTXQUALITY/research.md`.

- Wilson, E. B. (1927). *Probable Inference, the Law of Succession, and Statistical Inference*. Journal of the American Statistical Association 22(158), 209-212. [doi:10.1080/01621459.1927.10502953](https://doi.org/10.1080/01621459.1927.10502953) – the intervals in the evaluation reports; original source, added for this list
- Cohen, J. (1960). *A Coefficient of Agreement for Nominal Scales*. Educational and Psychological Measurement 20(1), 37-46. [doi:10.1177/001316446002000104](https://doi.org/10.1177/001316446002000104) – kappa, which a model judge must reach before it counts; original source, added for this list
- Järvelin, K., Kekäläinen, J. (2002). *Cumulated gain-based evaluation of IR techniques*. ACM Transactions on Information Systems 20(4), 422-446. [doi:10.1145/582415.582418](https://doi.org/10.1145/582415.582418) – relevance grades 0 to 3
- Chuan Guo, Geoff Pleiss, Yu Sun et al. (2017). *On Calibration of Modern Neural Networks*. ICML 2017. [arXiv:1706.04599](https://arxiv.org/abs/1706.04599)
- Lianmin Zheng, Wei-Lin Chiang, Ying Sheng et al. (2023). *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena*. NeurIPS 2023. [arXiv:2306.05685](https://arxiv.org/abs/2306.05685)
- Pat Verga, Sebastian Hofstatter, Sophia Althammer et al. (2024). *Replacing Judges with Juries: Evaluating LLM Generations with a Panel of Diverse Models*. [arXiv:2404.18796](https://arxiv.org/abs/2404.18796)
- Jon Saad-Falcon, Omar Khattab, Christopher Potts et al. (2023). *ARES: An Automated Evaluation Framework for Retrieval-Augmented Generation Systems*. NAACL 2024. [arXiv:2311.09476](https://arxiv.org/abs/2311.09476) – ARES
- Qiming Zeng, Hao Luo, Yuhao Lin et al. (2025). *How Significant Are the Real Performance Gains? An Unbiased Evaluation Framework for GraphRAG*. [arXiv:2506.06331](https://arxiv.org/abs/2506.06331) – judging pairs in both orders
- Barr, E. T., Harman, M., McMinn, P., Shahbaz, M., Yoo, S. (2015). *The Oracle Problem in Software Testing: A Survey*. IEEE Transactions on Software Engineering 41(5), 507-525. [doi:10.1109/TSE.2014.2372785](https://doi.org/10.1109/TSE.2014.2372785)
- Leo Gao, John Schulman, Jacob Hilton (2022). *Scaling Laws for Reward Model Overoptimization*. [arXiv:2210.10760](https://arxiv.org/abs/2210.10760)
- Joar Skalse, Nikolaus H. R. Howe, Dmitrii Krasheninnikov et al. (2022). *Defining and Characterizing Reward Hacking*. [arXiv:2209.13085](https://arxiv.org/abs/2209.13085)

## 3. Workflows as graphs

Notes: `ui/REQUIREMENTS_CORE.md` (section 4b), `ui/RESEARCH_FINDINGS.md` (F25).

- Reiterer, S. H., Schiffer, C., Benedikt, M. (2022). *A Graph-Based Metadata Model for DevOps in Simulation-Driven Development and Generation of DCP Configurations*. Electronics 11(20), 3325. [doi:10.3390/electronics11203325](https://doi.org/10.3390/electronics11203325) – the model behind the workflow graphs **[read]**
- Reiterer, S. H. *Continuous Integration and Continuous Deployment for Cyber-Physical Systems by Graph Based Meta Data Models.* Doctoral thesis, Graz University of Technology. **[read]** (chapters 4, 5 and 9.1) **[unchecked]**

## 4. Reasoning, tools and pipelines

Notes: `ui/REQUIREMENTS_CORE.md` (section 14).

- Jason Wei, Xuezhi Wang, Dale Schuurmans et al. (2022). *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models*. [arXiv:2201.11903](https://arxiv.org/abs/2201.11903)
- Xuezhi Wang, Jason Wei, Dale Schuurmans et al. (2022). *Self-Consistency Improves Chain of Thought Reasoning in Language Models*. [arXiv:2203.11171](https://arxiv.org/abs/2203.11171)
- Shunyu Yao, Jeffrey Zhao, Dian Yu et al. (2022). *ReAct: Synergizing Reasoning and Acting in Language Models*. [arXiv:2210.03629](https://arxiv.org/abs/2210.03629)
- Shunyu Yao, Dian Yu, Jeffrey Zhao et al. (2023). *Tree of Thoughts: Deliberate Problem Solving with Large Language Models*. [arXiv:2305.10601](https://arxiv.org/abs/2305.10601)
- Timo Schick, Jane Dwivedi-Yu, Roberto Dessì et al. (2023). *Toolformer: Language Models Can Teach Themselves to Use Tools*. [arXiv:2302.04761](https://arxiv.org/abs/2302.04761)
- Brandon T. Willard, Rémi Louf (2023). *Efficient Guided Generation for Large Language Models*. [arXiv:2307.09702](https://arxiv.org/abs/2307.09702)
- Nelson F. Liu, Kevin Lin, John Hewitt et al. (2023). *Lost in the Middle: How Language Models Use Long Contexts*. [arXiv:2307.03172](https://arxiv.org/abs/2307.03172)
- Luyu Gao, Aman Madaan, Shuyan Zhou et al. (2022). *PAL: Program-aided Language Models*. [arXiv:2211.10435](https://arxiv.org/abs/2211.10435)
- Wenhu Chen, Xueguang Ma, Xinyi Wang et al. (2022). *Program of Thoughts Prompting: Disentangling Computation from Reasoning for Numerical Reasoning Tasks*. [arXiv:2211.12588](https://arxiv.org/abs/2211.12588)
- Charlie Snell, Jaehoon Lee, Kelvin Xu et al. (2024). *Scaling LLM Test-Time Compute Optimally can be More Effective than Scaling Model Parameters*. [arXiv:2408.03314](https://arxiv.org/abs/2408.03314)
- Bradley Brown, Jordan Juravsky, Ryan Ehrlich et al. (2024). *Large Language Monkeys: Scaling Inference Compute with Repeated Sampling*. [arXiv:2407.21787](https://arxiv.org/abs/2407.21787)

## 5. Verification, attribution and uncertainty

Notes: `ui/REQUIREMENTS_CORE.md` (section 14).

- Karl Cobbe, Vineet Kosaraju, Mohammad Bavarian et al. (2021). *Training Verifiers to Solve Math Word Problems*. [arXiv:2110.14168](https://arxiv.org/abs/2110.14168)
- Hunter Lightman, Vineet Kosaraju, Yura Burda et al. (2023). *Let's Verify Step by Step*. [arXiv:2305.20050](https://arxiv.org/abs/2305.20050)
- Aman Madaan, Niket Tandon, Prakhar Gupta et al. (2023). *Self-Refine: Iterative Refinement with Self-Feedback*. [arXiv:2303.17651](https://arxiv.org/abs/2303.17651)
- Noah Shinn, Federico Cassano, Edward Berman et al. (2023). *Reflexion: Language Agents with Verbal Reinforcement Learning*. [arXiv:2303.11366](https://arxiv.org/abs/2303.11366)
- Shehzaad Dhuliawala, Mojtaba Komeili, Jing Xu et al. (2023). *Chain-of-Verification Reduces Hallucination in Large Language Models*. [arXiv:2309.11495](https://arxiv.org/abs/2309.11495)
- Jie Huang, Xinyun Chen, Swaroop Mishra et al. (2023). *Large Language Models Cannot Self-Correct Reasoning Yet*. [arXiv:2310.01798](https://arxiv.org/abs/2310.01798)
- Ryo Kamoi, Yusen Zhang, Nan Zhang et al. (2024). *When Can LLMs Actually Correct Their Own Mistakes? A Critical Survey of Self-Correction of LLMs*. [arXiv:2406.01297](https://arxiv.org/abs/2406.01297)
- Zhibin Gou, Zhihong Shao, Yeyun Gong et al. (2023). *CRITIC: Large Language Models Can Self-Correct with Tool-Interactive Critiquing*. [arXiv:2305.11738](https://arxiv.org/abs/2305.11738)
- Shalev Lifshitz, Sheila A. McIlraith, Yilun Du (2025). *Multi-Agent Verification: Scaling Test-Time Compute with Multiple Verifiers*. [arXiv:2502.20379](https://arxiv.org/abs/2502.20379)
- Ahsan Bilal, Muhammad Ahmed Mohsin, Muhammad Umer et al. (2026). *Refining Over Resampling: Test-Time Self-Correction for LLM Reasoning*. [arXiv:2608.05643](https://arxiv.org/abs/2608.05643)
- Chen Henry Wu, Aditi Raghunathan (2026). *Self-Trained Verification for Training- and Test-Time Self-Improvement*. [arXiv:2605.30290](https://arxiv.org/abs/2605.30290)
- James Xu Zhao, Hui Chen, Bryan Hooi et al. (2026). *FineVerify: Scaling Test-Time Compute with Fine-Grained Self-Verification for Agentic Search*. [arXiv:2606.00660](https://arxiv.org/abs/2606.00660)
- Ziwei Ji, Nayeon Lee, Rita Frieske et al. (2022). *Survey of Hallucination in Natural Language Generation*. [arXiv:2202.03629](https://arxiv.org/abs/2202.03629)
- Hannah Rashkin, Vitaly Nikolaev, Matthew Lamm et al. (2021). *Measuring Attribution in Natural Language Generation Models*. [arXiv:2112.12870](https://arxiv.org/abs/2112.12870)
- Luyu Gao, Zhuyun Dai, Panupong Pasupat et al. (2022). *RARR: Researching and Revising What Language Models Say, Using Language Models*. [arXiv:2210.08726](https://arxiv.org/abs/2210.08726)
- Sewon Min, Kalpesh Krishna, Xinxi Lyu et al. (2023). *FActScore: Fine-grained Atomic Evaluation of Factual Precision in Long Form Text Generation*. [arXiv:2305.14251](https://arxiv.org/abs/2305.14251)
- Nelson F. Liu, Tianyi Zhang, Percy Liang (2023). *Evaluating Verifiability in Generative Search Engines*. [arXiv:2304.09848](https://arxiv.org/abs/2304.09848)
- Tianyu Gao, Howard Yen, Jiatong Yu et al. (2023). *Enabling Large Language Models to Generate Text with Citations*. [arXiv:2305.14627](https://arxiv.org/abs/2305.14627)
- Akari Asai, Zeqiu Wu, Yizhong Wang et al. (2023). *Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection*. [arXiv:2310.11511](https://arxiv.org/abs/2310.11511)
- Potsawee Manakul, Adian Liusie, Mark J. F. Gales (2023). *SelfCheckGPT: Zero-Resource Black-Box Hallucination Detection for Generative Large Language Models*. [arXiv:2303.08896](https://arxiv.org/abs/2303.08896)
- Saurav Kadavath, Tom Conerly, Amanda Askell et al. (2022). *Language Models (Mostly) Know What They Know*. [arXiv:2207.05221](https://arxiv.org/abs/2207.05221)
- Lorenz Kuhn, Yarin Gal, Sebastian Farquhar (2023). *Semantic Uncertainty: Linguistic Invariances for Uncertainty Estimation in Natural Language Generation*. [arXiv:2302.09664](https://arxiv.org/abs/2302.09664)
- Farquhar, S., Kossen, J., Kuhn, L., Gal, Y. (2024). *Detecting hallucinations in large language models using semantic entropy*. Nature 630, 625-630. [doi:10.1038/s41586-024-07421-0](https://doi.org/10.1038/s41586-024-07421-0)

## 6. Debate, roles and diversity

Notes: `ui/RESEARCH_FINDINGS.md` (F1 to F9), `ui/REQUIREMENTS_CORE.md` (section 14).

- Geoffrey Irving, Paul Christiano, Dario Amodei (2018). *AI safety via debate*. [arXiv:1805.00899](https://arxiv.org/abs/1805.00899)
- Yilun Du, Shuang Li, Antonio Torralba et al. (2023). *Improving Factuality and Reasoning in Language Models through Multiagent Debate*. [arXiv:2305.14325](https://arxiv.org/abs/2305.14325)
- Andries Smit, Paul Duckworth, Nathan Grinsztajn et al. (2023). *Should we be going MAD? A Look at Multi-Agent Debate Strategies for LLMs*. [arXiv:2311.17371](https://arxiv.org/abs/2311.17371)
- Hyeong Kyu Choi, Xiaojin Zhu, Sharon Li (2025). *Debate or Vote: Which Yields Better Decisions in Multi-Agent Large Language Models?* [arXiv:2508.17536](https://arxiv.org/abs/2508.17536)
- Blaž Bertalanič, Carolina Fortuna (2026). *The Cost of Consensus: Isolated Self-Correction Prevails Over Unguided Homogeneous Multi-Agent Debate*. [arXiv:2605.00914](https://arxiv.org/abs/2605.00914)
- Hangfan Zhang, Zhiyao Cui, Jianhao Chen et al. (2025). *Stop Overvaluing Multi-Agent Debate: We Must Rethink Evaluation and Embrace Model Heterogeneity*. [arXiv:2502.08788](https://arxiv.org/abs/2502.08788)
- Tian Liang, Zhiwei He, Wenxiang Jiao et al. (2023). *Encouraging Divergent Thinking in Large Language Models through Multi-Agent Debate*. [arXiv:2305.19118](https://arxiv.org/abs/2305.19118)
- Chi-Min Chan, Weize Chen, Yusheng Su et al. (2023). *ChatEval: Towards Better LLM-based Evaluators through Multi-Agent Debate*. [arXiv:2308.07201](https://arxiv.org/abs/2308.07201)
- Akbir Khan, John Hughes, Dan Valentine et al. (2024). *Debating with More Persuasive LLMs Leads to More Truthful Answers*. [arXiv:2402.06782](https://arxiv.org/abs/2402.06782)
- Julian Michael, Salsabila Mahdi, David Rein et al. (2023). *Debate Helps Supervise Unreliable Experts*. [arXiv:2311.08702](https://arxiv.org/abs/2311.08702)
- Zachary Kenton, Noah Y. Siegel, János Kramár et al. (2024). *On scalable oversight with weak LLMs judging strong LLMs*. [arXiv:2407.04622](https://arxiv.org/abs/2407.04622)
- Mingqian Zheng, Jiaxin Pei, Lajanugen Logeswaran et al. (2023). *When "A Helpful Assistant" Is Not Really Helpful: Personas in System Prompts Do Not Improve Performances of Large Language Models*. [arXiv:2311.10054](https://arxiv.org/abs/2311.10054)
- Zhenhailong Wang, Shaoguang Mao, Wenshan Wu et al. (2023). *Unleashing the Emergent Cognitive Synergy in Large Language Models: A Task-Solving Agent through Multi-Persona Self-Collaboration*. [arXiv:2307.05300](https://arxiv.org/abs/2307.05300)
- Junlin Wang, Jue Wang, Ben Athiwaratkun et al. (2024). *Mixture-of-Agents Enhances Large Language Model Capabilities*. [arXiv:2406.04692](https://arxiv.org/abs/2406.04692)
- Yijia Shao, Yucheng Jiang, Theodore A. Kanell et al. (2024). *Assisting in Writing Wikipedia-like Articles From Scratch with Large Language Models*. [arXiv:2402.14207](https://arxiv.org/abs/2402.14207)
- Guhong Chen, Liyang Fan, Zihan Gong et al. (2024). *AgentCourt: Simulating Court with Adversarial Evolvable Lawyer Agents*. [arXiv:2408.08089](https://arxiv.org/abs/2408.08089)
- Hong, L., Page, S. E. (2004). *Groups of diverse problem solvers can outperform groups of high-ability problem solvers*. PNAS 101(46), 16385-16389. [doi:10.1073/pnas.0403723101](https://doi.org/10.1073/pnas.0403723101)
- Thompson, A. (2014). *Does Diversity Trump Ability?* Notices of the American Mathematical Society 61(9), 1024. [doi:10.1090/noti1163](https://doi.org/10.1090/noti1163)
- Grim, P., Singer, D. J., Bramson, A., Holman, B., McGeehan, S., Berger, W. J. (2019). *Diversity, Ability, and Expertise in Epistemic Communities*. Philosophy of Science 86(1), 98-123. [doi:10.1086/701070](https://doi.org/10.1086/701070)
- Singer, D. J. (2019). *Diversity, Not Randomness, Trumps Ability*. Philosophy of Science 86(1), 178-191. [doi:10.1086/701074](https://doi.org/10.1086/701074)

## 7. Literature review and discovery

Notes: `ui/RESEARCH_FINDINGS.md` (F10 to F20), `specs/mia/eval-drafts/review-design.md`.

- Page, M. J., McKenzie, J. E., Bossuyt, P. M. et al. (2021). *The PRISMA 2020 statement: an updated guideline for reporting systematic reviews*. BMJ 372, n71. [doi:10.1136/bmj.n71](https://doi.org/10.1136/bmj.n71) – two-stage screening and the flow counts
- Wohlin, C. (2014). *Guidelines for snowballing in systematic literature studies and a replication in software engineering*. EASE 2014. [doi:10.1145/2601248.2601268](https://doi.org/10.1145/2601248.2601268)
- Xuemei Tang, Xufeng Duan, Zhenguang G. Cai (2024). *Large Language Models for Automated Literature Review: An Evaluation of Reference Generation, Abstract Writing, and Review Composition*. [arXiv:2412.13612](https://arxiv.org/abs/2412.13612)
- Kian Godhwani, David Benrimoh (2025). *LLM-Assisted Abstract Screening with OLIVER: Evaluating Calibration and Single-Model vs. Actor-Critic Configurations in Literature Reviews*. [arXiv:2512.20022](https://arxiv.org/abs/2512.20022)
- Christian Hauschke, Serhii Nazarovets (2024). *(Non-)retracted academic papers in OpenAlex*. [arXiv:2403.13339](https://arxiv.org/abs/2403.13339)
- Rolf Jagerman, Honglei Zhuang, Zhen Qin et al. (2023). *Query Expansion by Prompting Large Language Models*. [arXiv:2305.03653](https://arxiv.org/abs/2305.03653)
- Chengbo Zheng, Yuanhao Zhang, Zeyu Huang et al. (2024). *DiscipLink: Unfolding Interdisciplinary Information Seeking Process via Human-AI Co-Exploration*. [arXiv:2408.00447](https://arxiv.org/abs/2408.00447)
- Furnas, G. W., Landauer, T. K., Gomez, L. M., Dumais, S. T. (1987). *The vocabulary problem in human-system communication*. Communications of the ACM 30(11), 964-971. [doi:10.1145/32206.32212](https://doi.org/10.1145/32206.32212)
- Swanson, D. R. (1986). *Undiscovered Public Knowledge*. The Library Quarterly 56(2), 103-118. [doi:10.1086/601720](https://doi.org/10.1086/601720)
- Atilla Kaan Alkan, Shashwat Sourav, Maja Jablonska et al. (2025). *A Survey on Hypothesis Generation for Scientific Discovery in the Era of Large Language Models*. [arXiv:2504.05496](https://arxiv.org/abs/2504.05496)
- Tom Hope, Joel Chan, Aniket Kittur et al. (2017). *Accelerating Innovation Through Analogy Mining*. [arXiv:1706.05585](https://arxiv.org/abs/1706.05585)
- Siyu Yuan, Jiangjie Chen, Xuyang Ge et al. (2023). *Beneath Surface Similarity: Large Language Models Make Reasonable Scientific Analogies after Structure Abduction*. [arXiv:2305.12660](https://arxiv.org/abs/2305.12660)
- Mohammadhossein Khojasteh, Yifan Jiang, Stefano De Giorgis et al. (2026). *Enhancing Structural Mapping with LLM-derived Abstractions for Analogical Reasoning in Narratives*. [arXiv:2603.29997](https://arxiv.org/abs/2603.29997)

The verified examples of a method moving from one field to another:

- Brooks, R. L., Smith, C. A. B., Stone, A. H., Tutte, W. T. (1940). *The dissection of rectangles into squares*. Duke Mathematical Journal 7(1), 312-340. [doi:10.1215/S0012-7094-40-00718-9](https://doi.org/10.1215/S0012-7094-40-00718-9)
- Kunisch, K., Reiterer, S. H. (2015). *A Gautschi time-stepping approach to optimal control of the wave equation*. Applied Numerical Mathematics 90, 55-76. [doi:10.1016/j.apnum.2014.12.001](https://doi.org/10.1016/j.apnum.2014.12.001) – **[read]** as preprint
- Bredies, K., Lorenz, D. A., Reiterer, S. (2015). *Minimization of Non-smooth, Non-convex Functionals by Iterative Thresholding*. Journal of Optimization Theory and Applications 165(1), 78-112. [doi:10.1007/s10957-014-0614-7](https://doi.org/10.1007/s10957-014-0614-7) – **[read]** as preprint

## 8. Context graphs

Notes: `specs/mia/goals/G-V4.BUILDER/prior-art.md`, `specs/mia/goals/G-V4.CTXQUALITY/research.md`, `specs/mia/feedback/FB-028.md`, `ui/REQUIREMENTS_CORE.md` (section 13c).

- Aidan Hogan, Eva Blomqvist, Michael Cochez et al. (2020). *Knowledge Graphs*. ACM Computing Surveys 54(4). [arXiv:2003.02320](https://arxiv.org/abs/2003.02320)
- Darren Edge, Ha Trinh, Newman Cheng et al. (2024). *From Local to Global: A Graph RAG Approach to Query-Focused Summarization*. [arXiv:2404.16130](https://arxiv.org/abs/2404.16130)
- Bowen Zhang, Harold Soh (2024). *Extract, Define, Canonicalize: An LLM-based Framework for Knowledge Graph Construction*. [arXiv:2404.03868](https://arxiv.org/abs/2404.03868)
- Yassir Lairgi, Ludovic Moncla, Rémy Cazabet et al. (2024). *iText2KG: Incremental Knowledge Graphs Construction Using Large Language Models*. [arXiv:2409.03284](https://arxiv.org/abs/2409.03284)
- Belinda Mo, Kyssen Yu, Joshua Kazdan et al. (2025). *KGGen: Extracting Knowledge Graphs from Plain Text with Language Models*. [arXiv:2502.09956](https://arxiv.org/abs/2502.09956)
- Haoyu Huang, Chong Chen, Zeang Sheng et al. (2024). *Can LLMs be Good Graph Judge for Knowledge Graph Construction?* [arXiv:2411.17388](https://arxiv.org/abs/2411.17388)
- Yilun Zheng, Dan Yang, Jie Li et al. (2025). *Less is More: Denoising Knowledge Graphs For Retrieval Augmented Generation*. [arXiv:2510.14271](https://arxiv.org/abs/2510.14271)
- Francesco Fusco, Peter Staar, Diego Antognini (2022). *Unsupervised Term Extraction for Highly Technical Domains*. [arXiv:2210.13118](https://arxiv.org/abs/2210.13118)
- Anubha Kabra, Katie Jooyoung Kim, Colin Zhiwei Kou et al. (2026). *EvidenT: Building Trustworthy Enterprise Assistants through Evidence Groundedness and Traceability*. [arXiv:2609.22537](https://arxiv.org/abs/2609.22537)
- Aayush Acharya, Qi Zhang, Eduard Dragut et al. (2026). *Ontology-Guided Knowledge Graph Construction from Structured Metadata and Climate Science Publications*. [arXiv:2610.32725](https://arxiv.org/abs/2610.32725)
- Ádám Kovács, Bowei He, Xue Liu et al. (2026). *Beyond Document Grounding: Span-Level Hallucination Detection over Code, Tool Output, and Documents*. [arXiv:2607.00895](https://arxiv.org/abs/2607.00895)
- Rajan Lamichhane, Songhui Yue (2026). *TripleGrader: A Web-Based Platform Supporting Collaborative Triple Annotation with Quality Grading and Inter-Rater Agreement Assessment*. [arXiv:2611.10317](https://arxiv.org/abs/2611.10317)
- Pranav Bykampadi, Neel Mokaria, Vishesh Narayan et al. (2026). *From Extraction to Governed Memory: Multi-Agent Knowledge Graph Construction with Domain-Expert Review*. [arXiv:2608.28642](https://arxiv.org/abs/2608.28642)
- Tengjun Ni, Xin Yuan, Shenghong Li et al. (2025). *StepChain GraphRAG: Reasoning Over Knowledge Graphs for Multi-Hop Question Answering*. [arXiv:2510.02827](https://arxiv.org/abs/2510.02827)
- Yasaman Zarrinkia, Venkatesh Srinivasan, Alex Thomo (2026). *The Reasoning Bottleneck in Graph-RAG: Structured Prompting and Context Compression for Multi-Hop QA*. [arXiv:2603.14045](https://arxiv.org/abs/2603.14045)
- Tingqi Wang, Yingshu Li, Zhipeng Cai (2026). *FuseRAG: Fusing Structure and Evidence into Inference for Cost-Efficient Graph-based RAG*. [arXiv:2610.22818](https://arxiv.org/abs/2610.22818)
- Mingyan Wu, Han Yang, Omer Ben-Porat et al. (2026). *When Knowledge Is Not Free: Cost-Aware Evidence Selection in Retrieval-Augmented Generation*. [arXiv:2606.02245](https://arxiv.org/abs/2606.02245)
- Seunghui Jwa, Minsu Oh, Sangwoo Hong et al. (2026). *Less but Sufficient: Relation Knowledge Selects Compact Knowledge-Graph Contexts, and What External Checks Can and Cannot Catch*. [arXiv:2611.01733](https://arxiv.org/abs/2611.01733)
- Yiqi Wang, Jiaqi Zhang, Zhangkai Wu et al. (2026). *From Agent Traces to Trust: A Survey of Evidence Tracing and Execution Provenance in LLM Agents*. [arXiv:2606.04990](https://arxiv.org/abs/2606.04990)
- Klie, J.-C., Bugert, M., Boullosa, B., Eckart de Castilho, R., Gurevych, I. (2018). *The INCEpTION Platform: Machine-Assisted and Knowledge-Oriented Interactive Annotation.* COLING 2018, System Demonstrations, 5-9. [ACL Anthology](https://aclanthology.org/C18-2002/)
- Yi, J. S. K., Minot, J. R., Lee, D. (2026). *GRACE: Graph-Grounded Reflective Agent Copilot Engine for Expert-in-the-Loop Knowledge Expansion.* AKBC 2026, 224-233. [ACL Anthology](https://aclanthology.org/2026.akbc-1.16/)
- Christoph Auer, Maksym Lysak, Ahmed Nassar et al. (2024). *Docling Technical Report*. [arXiv:2408.09869](https://arxiv.org/abs/2408.09869)
- Tools compared: [LangExtract](https://github.com/google/langextract), [Graphiti](https://github.com/getzep/graphiti), [GROBID](https://github.com/kermitt2/grobid), [Neo4j LLM Graph Builder](https://neo4j.com/developer/genai-ecosystem/importing-graph-from-unstructured-data/), [LlamaIndex extractors](https://developers.llamaindex.ai/python/examples/property_graph/dynamic_kg_extraction/), [Cognee](https://docs.cognee.ai/)

## 9. Memory, mood and behaviour

Notes: `specs/mia/eval-drafts/memory-design.md`, `ui/REQUIREMENTS_CORE.md` (section 13a).

- Charles Packer, Sarah Wooders, Kevin Lin et al. (2023). *MemGPT: Towards LLMs as Operating Systems*. [arXiv:2310.08560](https://arxiv.org/abs/2310.08560)
- Joon Sung Park, Joseph C. O'Brien, Carrie J. Cai et al. (2023). *Generative Agents: Interactive Simulacra of Human Behavior*. [arXiv:2304.03442](https://arxiv.org/abs/2304.03442)
- Prateek Chhikara, Dev Khant, Saket Aryan et al. (2025). *Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory*. [arXiv:2504.19413](https://arxiv.org/abs/2504.19413)
- Wujiang Xu, Zujie Liang, Kai Mei et al. (2025). *A-MEM: Agentic Memory for LLM Agents*. [arXiv:2502.12110](https://arxiv.org/abs/2502.12110)
- Preston Rasmussen, Pavlo Paliychuk, Travis Beauvais et al. (2025). *Zep: A Temporal Knowledge Graph Architecture for Agent Memory*. [arXiv:2501.13956](https://arxiv.org/abs/2501.13956)
- Zijie Dai, Shiyuan Deng, Sheng Guan et al. (2026). *RecMem: Recurrence-based Memory Consolidation for Efficient and Effective Long-Running LLM Agents*. [arXiv:2605.16045](https://arxiv.org/abs/2605.16045)
- Shweta Mishra, Shashank Mishra (2026). *Measuring How Persistent Memory Changes the Actions and Costs of Language Model Agents That Use Tools*. [arXiv:2609.05441](https://arxiv.org/abs/2609.05441)
- Yuanyi Song, Yukai Wang, Xinbei Ma et al. (2026). *Retrieval-Driven Memory Reconsolidation for Long-Term LLM Agents*. [arXiv:2609.16053](https://arxiv.org/abs/2609.16053)
- Xinyu Guan, Qianyang Zhao, Yuming Deng (2026). *Decision-Aware Memory Cards: Counterfactual-Inspired Context Selection and Compression for Tool-Using LLM Agents*. [arXiv:2606.08151](https://arxiv.org/abs/2606.08151)
- Mrinank Sharma, Meg Tong, Tomasz Korbak et al. (2023). *Towards Understanding Sycophancy in Language Models*. [arXiv:2310.13548](https://arxiv.org/abs/2310.13548)
- Yuntao Bai, Saurav Kadavath, Sandipan Kundu et al. (2022). *Constitutional AI: Harmlessness from AI Feedback*. [arXiv:2212.08073](https://arxiv.org/abs/2212.08073)
- Rafael Rafailov, Archit Sharma, Eric Mitchell et al. (2023). *Direct Preference Optimization: Your Language Model is Secretly a Reward Model*. [arXiv:2305.18290](https://arxiv.org/abs/2305.18290)
- McClelland, J. L., McNaughton, B. L., O'Reilly, R. C. (1995). *Why there are complementary learning systems in the hippocampus and neocortex*. Psychological Review 102(3), 419-457. [doi:10.1037/0033-295X.102.3.419](https://doi.org/10.1037/0033-295X.102.3.419)
- Nader, K., Schafe, G. E., Le Doux, J. E. (2000). *Fear memories require protein synthesis in the amygdala for reconsolidation after retrieval*. Nature 406, 722-726. [doi:10.1038/35021052](https://doi.org/10.1038/35021052)
- Russell, J. A. (1980). *A circumplex model of affect*. Journal of Personality and Social Psychology 39(6), 1161-1178. [doi:10.1037/h0077714](https://doi.org/10.1037/h0077714)

## 10. Prompt injection and memory poisoning

Notes: `specs/mia/goals/G-V4.BUILDER/prior-art.md`. The benchmarks are in section 1.4.

- Keegan Hines, Gary Lopez, Matthew Hall et al. (2024). *Defending Against Indirect Prompt Injection Attacks With Spotlighting*. [arXiv:2403.14720](https://arxiv.org/abs/2403.14720)
- Yulin Chen, Haoran Li, Yuan Sui et al. (2025). *Can Indirect Prompt Injection Attacks Be Detected and Removed?* [arXiv:2502.16580](https://arxiv.org/abs/2502.16580)
- Qianshan Wei, Tengchao Yang, Yaochen Wang et al. (2025). *A-MemGuard: A Proactive Defense Framework for LLM-Based Agent Memory*. [arXiv:2510.02373](https://arxiv.org/abs/2510.02373)
- Pritam Dash, Tongyu Ge, Aditi Jain et al. (2026). *From Untrusted Input to Trusted Memory: A Systematic Study of Memory Poisoning Attacks in LLM Agents*. [arXiv:2606.04329](https://arxiv.org/abs/2606.04329)
- Tarun Sharma (2026). *SMSR: Certified Defence Against Runtime Memory Poisoning in Persistent LLM Agent Systems*. [arXiv:2606.12703](https://arxiv.org/abs/2606.12703)
- Arulnidhi Karunanidhi (2026). *Utility Under Attack: Agent Memory Poisoning and the Limits of Content Screening and Provenance Ranking*. [arXiv:2608.21230](https://arxiv.org/abs/2608.21230)
- Tianqi Song, Jiawei Du, Xuemei Jia et al. (2026). *What Text Misses: Uncovering Security Signals in LLM Agent Execution*. [arXiv:2610.22828](https://arxiv.org/abs/2610.22828)

## 11. Routing and learning

Notes: `ui/REQUIREMENTS_CORE.md` (section 14).

- Lingjiao Chen, Matei Zaharia, James Zou (2023). *FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance*. [arXiv:2305.05176](https://arxiv.org/abs/2305.05176)
- Isaac Ong, Amjad Almahairi, Vincent Wu et al. (2024). *RouteLLM: Learning to Route LLMs with Preference Data*. [arXiv:2406.18665](https://arxiv.org/abs/2406.18665)
- Lihong Li, Wei Chu, John Langford et al. (2010). *A Contextual-Bandit Approach to Personalized News Article Recommendation*. [arXiv:1003.0146](https://arxiv.org/abs/1003.0146)
- Daniel Russo, Benjamin Van Roy, Abbas Kazerouni et al. (2017). *A Tutorial on Thompson Sampling*. [arXiv:1707.02038](https://arxiv.org/abs/1707.02038)
- Zhenghua Bao, Fengya Tian, Chris Zhang et al. (2026). *OrcaRouter: A Production-Oriented LLM Router with Hybrid Offline-Online Learning*. [arXiv:2605.30736](https://arxiv.org/abs/2605.30736)
- Jinchao Hu, Meizhi Zhong, Kehai Chen et al. (2026). *SearchSkill: Teaching LLMs to Use Search Tools with Evolving Skill Banks*. [arXiv:2605.09038](https://arxiv.org/abs/2605.09038)
- Chenchen Zhang (2026). *Reinforcement Learning for LLM-based Multi-Agent Systems through Orchestration Traces*. [arXiv:2605.02801](https://arxiv.org/abs/2605.02801)

## 12. Storytelling

Notes: `ui/REQUIREMENTS_CORE.md` (section 14).

- Kevin Yang, Yuandong Tian, Nanyun Peng et al. (2022). *Re3: Generating Longer Stories With Recursive Reprompting and Revision*. [arXiv:2210.06774](https://arxiv.org/abs/2210.06774)
- Kevin Yang, Dan Klein, Nanyun Peng et al. (2022). *DOC: Improving Long Story Coherence With Detailed Outline Control*. [arXiv:2212.10077](https://arxiv.org/abs/2212.10077)
- Qianyue Wang, Jinwu Hu, Zhengping Li et al. (2024). *Generating Long-form Story Using Dynamic Hierarchical Outlining with Memory-Enhancement*. [arXiv:2412.13575](https://arxiv.org/abs/2412.13575)
- Jindong Li, Yang Yang, Zihao Liu et al. (2026). *ConWriter: Transition-Constrained Stateful Long-Form Story Generation with Lightweight Neuro-Symbolic Consistency Control*. [arXiv:2608.05169](https://arxiv.org/abs/2608.05169)
