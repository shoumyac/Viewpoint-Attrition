# FAQ

**Is this peer reviewed?**
No. It is a draft analysis. See [Limitations and deviations](Limitations-and-Deviations.md).

**Does this show that Bangla answers are worse than English answers?**
No. With the same evidence, English answers expressed more of the planted viewpoints, and the gap is made at writing. But a large part of that gap is answer length, and it shrinks to about zero when the Bangla prompt asks for 375 words instead of 250 (-0.1 [-0.7, +0.6]). It is concentrated in the Claude models and small for GPT, Gemini and Gemma. See [Answer length confound](Answer-Length-Confound.md).

**Does retrieval treat Bangla worse?**
Not in this controlled arm. Dense retrieval covered Bangla viewpoints about as well as English ones (-1.6 [-4.5, +1.3] points, English minus Bangla). But retrieval is near ceiling here and the pools are generated, so this does not say how a real search engine behaves on real Bangla text.

**Why plant viewpoints instead of scoring answers directly?**
Because planting lets the study say which viewpoints were in the context and which reached the answer, so the gap can be attributed to a stage. It also separates a viewpoint that was retrieved and dropped from one that the model voiced without ever seeing it.

**Why Bangla and English?**
Bangla is a widely spoken language that is under-represented in studies of how RAG systems treat contested questions. The design is not specific to it, and a second language pair is on the [Roadmap](Roadmap.md).

**Why six models, and why unequal samples?**
To cover three Claude models and three other families. Sample counts (3, 2 or 1 per condition) reflect budget. The pooled estimate gives every model equal weight.

**Can I trust the judge?**
It is stable (Haiku test-retest kappa 0.920) and broadly agrees with a stronger model (Haiku against Sonnet kappa 0.746). It has not been checked against humans. See [Judging and validation](Judging-and-Validation.md).

**Why is the study not called pre-registered?**
The plan was written before data collection but never lodged with a public registry, and the file was later lost. The version in the repository is reconstructed. We say pre-specified in an internal analysis plan, reconstructed here.

**Can I get the data?**
Not yet. The questions are adapted from DebateQA, whose licence is unconfirmed. See [Data and licensing](Data-and-Licensing.md).

**Can I re-run it?**
The analysis, yes, if you have the data. See [Reproducing the analysis](Reproducing-the-Analysis.md). Regenerating answers costs money and will not give identical outputs.

**How do I cite it?**
Use the BibTeX entry in the [README](https://github.com/shoumyac/Viewpoint-Attrition/blob/main/README.md) or [CITATION.cff](https://github.com/shoumyac/Viewpoint-Attrition/blob/main/CITATION.cff).

**How can I help?**
Native Bangla readers, independent labellers and sharp reviewers are most useful. See [CONTRIBUTING.md](https://github.com/shoumyac/Viewpoint-Attrition/blob/main/CONTRIBUTING.md).
