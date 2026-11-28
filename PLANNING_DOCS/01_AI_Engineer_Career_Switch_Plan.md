Switching to AI / Applied AI / ML Engineer Roles
 
A roadmap for a software engineer moving into AI-focused roles.
 
# Choose your target first
 
These three titles hire for different things, so choose your target before the plan.
 
| **Title** | **What they test** | **Your gap** |
| --- | --- | --- |
| **AI Engineer / Applied AI Engineer** | LLM apps, RAG, agents, evals, production systems | Smallest. Your backend skills transfer directly |
| **ML Engineer** | Python, PyTorch/sklearn, training pipelines, feature engineering, model serving, ML theory | Medium to large. Interviews include ML fundamentals |
| **Research / Data Scientist-style ML** | Math, papers, experimentation | Large. Not worth chasing for this switch |
 
**Recommendation:** Go for AI Engineer and Applied AI roles first. Add enough ML fundamentals to also pass screens for ML Engineer roles that are really "MLOps plus model serving," which suits your background. Many postings blur these titles, so read the JD, not the title.
 
# The non-negotiable: Python
 
Nearly every AI/ML role expects Python. Ship your projects in Python, even though you could build them in .NET. You can mention .NET and Azure as an edge for enterprise-heavy employers, but a Python-only portfolio is safer.
 
# 24-week plan (about 10 hrs/week)
 
## Weeks 1-3: Python and LLM API basics
 
- Python: async, typing, pydantic, FastAPI, pytest
 
- Call the Anthropic and OpenAI APIs directly: streaming, tool use, structured output
 
- Build a small CLI or API tool with it
 
## Weeks 4-9: Project 1, RAG system with evals
 
- Real corpus (docs, legal text, your own domain)
 
- Chunking experiments, hybrid search, reranking, pgvector or Qdrant
 
- Build an eval set of 50-100 questions and report the measured gain from each change
 
- Write it up with numbers
 
## Weeks 10-15: Project 2, a tool-using agent
 
- Multi-step task with real tools (via MCP if possible)
 
- Tracing (Langfuse), failure analysis, cost and latency tracking
 
- Compare against a simple non-agent workflow, and say when the agent isn't worth it
 
## Weeks 16-20: ML fundamentals
 
This is what makes ML Engineer screens passable.
 
- Andrew Ng's ML Specialization or fast.ai for intuition, then Hands-On Machine Learning (Géron) for practice
 
- Train and evaluate a few classical models with sklearn, then a small PyTorch model
 
- Understand overfitting, metrics (precision/recall/AUC), train/val/test splits, embeddings, and the transformer architecture conceptually
 
- Fine-tune a small model once with LoRA, mainly so you can discuss when fine-tuning is and isn’t worth it
 
## Weeks 21-24: Project 3 and job-readiness
 
- Production-grade service: caching, rate limiting, guardrails, queue-based async jobs, deployed and load-tested
 
- Polish the repos with READMEs showing architecture diagrams and metrics
 
# Start applying around week 10-12
 
Don’t wait until you feel ready. Once Project 1 is solid, start applying and interviewing while you build the rest. Interviews will show you what to study.
 
# Using your current experience
 
- **Reframe your resume.** Lead AI-adjacent bullets with scale and reliability: high-volume verification service, data migrations, messaging pipelines. Those are exactly what AI teams struggle to hire for.
 
- **Pitch yourself as a software engineer who ships AI systems,** not a beginner ML person. That positioning gets you through the door for Applied AI roles.
 
- **Use AI at your current company if you can.** Even an internal tool, like a RAG assistant over docs or an LLM-based triage step, gives you real production AI experience to talk about. This is often the fastest way to make the switch credible.
 
- **Interview prep:** keep your DSA going, since many AI Engineer loops still include a coding round. Add LLM system design (design a RAG pipeline, design an eval harness, design a support agent).
 
# Where to look
 
Focus on AI-native startups, product companies building copilots, and the AI teams inside large enterprises and GCCs in the Delhi/NCR and Bangalore hubs. Titles worth searching: "AI Engineer," "Applied AI Engineer," "LLM Engineer," "GenAI Engineer," and "ML Engineer (LLM/NLP)."
