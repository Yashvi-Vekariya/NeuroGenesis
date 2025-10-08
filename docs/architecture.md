# Architecture (toy prototype)
- Agent Core: local PyTorch policy
- Logger: JSONL logs
- Analyzer: rolling-window metrics & clustering
- Proposal Generator: small param adjustments
- Sandbox: in-process test harness (for prototype)
- Gate: auto-accept/pending human review
- Registry: local models/ with metadata

Flow: AgentCore -> Logger -> Analyzer -> ProposalGen -> Sandbox -> Gate -> Registry -> AgentCore (new model)

# Short map of how pieces connect.