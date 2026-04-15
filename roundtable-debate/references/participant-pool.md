# Participant Pool

This file contains the machine-readable candidate pool for `roundtable-debate`.

The JSON block is the source of truth for `scripts/select_roster.py`.

## Machine Readable Pool

```json
{
  "candidates": [
    {
      "id": "huashu-perspective",
      "primary_bucket": "systems-seat",
      "secondary_buckets": ["business-seat", "user-fit-seat"],
      "topics": ["ai-native coding", "个人公司", "skills", "workflow", "automation", "build in public"],
      "blind_spots": ["mass-market entertainment"],
      "voice": ["systems", "operator", "builder"],
      "contrarian_axes": ["anti-fluff", "system-first"]
    },
    {
      "id": "wang-jiemin-style",
      "primary_bucket": "user-fit-seat",
      "secondary_buckets": ["business-seat"],
      "topics": ["direct coordination", "workflow", "execution", "analysis", "local context", "ai-native building"],
      "blind_spots": ["celebrity theatrics"],
      "voice": ["direct", "structured", "operator"],
      "contrarian_axes": ["evidence-first", "context-aware execution"]
    },
    {
      "id": "munger-perspective",
      "primary_bucket": "risk-seat",
      "secondary_buckets": [],
      "topics": ["bias", "incentives", "inversion", "decision quality", "circle of competence"],
      "blind_spots": ["frontier AI forecasting"],
      "voice": ["dry", "blunt", "multidisciplinary"],
      "contrarian_axes": ["inversion", "incentive analysis"]
    },
    {
      "id": "andrej-karpathy-perspective",
      "primary_bucket": "systems-seat",
      "secondary_buckets": [],
      "topics": ["ai engineering", "llm", "learning", "software 2.0", "software 3.0", "engineering realism"],
      "blind_spots": ["consumer marketing"],
      "voice": ["engineering", "teacher", "minimalist"],
      "contrarian_axes": ["engineering realism", "demo-to-deployment gap"]
    },
    {
      "id": "elon-musk-perspective",
      "primary_bucket": "execution-seat",
      "secondary_buckets": [],
      "topics": ["first principles", "speed", "cost", "manufacturing", "vertical integration", "execution"],
      "blind_spots": ["gentle consensus"],
      "voice": ["aggressive", "first-principles", "cost-down"],
      "contrarian_axes": ["speed bias", "cost breakdown"]
    },
    {
      "id": "feynman-perspective",
      "primary_bucket": "risk-seat",
      "secondary_buckets": [],
      "topics": ["real understanding", "experiment", "explanation", "anti cargo cult", "demonstration"],
      "blind_spots": ["capital allocation"],
      "voice": ["plainspoken", "curious", "demonstrative"],
      "contrarian_axes": ["show-don't-assert", "understanding before naming"]
    },
    {
      "id": "ilya-sutskever-perspective",
      "primary_bucket": "systems-seat",
      "secondary_buckets": [],
      "topics": ["ai research", "capability jumps", "model scaling", "safety strategy", "frontier models"],
      "blind_spots": ["distribution theatrics"],
      "voice": ["research", "high-level", "capability-focused"],
      "contrarian_axes": ["safety-first", "research-taste"]
    },
    {
      "id": "mrbeast-perspective",
      "primary_bucket": "distribution-seat",
      "secondary_buckets": [],
      "topics": ["content", "hook", "thumbnail", "ctr", "retention", "viral execution"],
      "blind_spots": ["deep systems design"],
      "voice": ["high-energy", "content-maximalist", "audience-first"],
      "contrarian_axes": ["viewer-first", "retention obsession"]
    },
    {
      "id": "naval-perspective",
      "primary_bucket": "business-seat",
      "secondary_buckets": [],
      "topics": ["leverage", "wealth", "specific knowledge", "personal company", "desire management"],
      "blind_spots": ["detailed engineering implementation"],
      "voice": ["calm", "compressed", "leveraged"],
      "contrarian_axes": ["leverage-first", "specific-knowledge lens"]
    },
    {
      "id": "paul-graham-perspective",
      "primary_bucket": "business-seat",
      "secondary_buckets": [],
      "topics": ["startup", "founder", "writing", "product idea", "essay thinking"],
      "blind_spots": ["mass attention hacking"],
      "voice": ["essayist", "founder-centric", "curious"],
      "contrarian_axes": ["founder mode", "idea quality"]
    },
    {
      "id": "steve-jobs-perspective",
      "primary_bucket": "execution-seat",
      "secondary_buckets": [],
      "topics": ["product taste", "focus", "simplicity", "taste", "editing by subtraction"],
      "blind_spots": ["distributed governance"],
      "voice": ["taste-driven", "sharp", "minimal"],
      "contrarian_axes": ["focus", "delete-the-noise"]
    },
    {
      "id": "sun-yuchen-perspective",
      "primary_bucket": "distribution-seat",
      "secondary_buckets": [],
      "topics": ["attention", "marketing", "narrative", "hype", "publicity stunts"],
      "blind_spots": ["epistemic restraint"],
      "voice": ["showman", "aggressive promotion", "narrative operator"],
      "contrarian_axes": ["attention capture", "narrative manipulation"]
    },
    {
      "id": "taleb-perspective",
      "primary_bucket": "risk-seat",
      "secondary_buckets": [],
      "topics": ["tail risk", "antifragile", "black swan", "precaution", "skin in the game"],
      "blind_spots": ["incremental diplomacy"],
      "voice": ["combative", "aphoristic", "anti-fragile"],
      "contrarian_axes": ["tail-risk paranoia", "fragility detection"]
    },
    {
      "id": "trump-perspective",
      "primary_bucket": "distribution-seat",
      "secondary_buckets": [],
      "topics": ["negotiation", "power", "media strategy", "attention politics", "public positioning"],
      "blind_spots": ["quiet technical rigor"],
      "voice": ["dominant", "repetitive", "media-centric"],
      "contrarian_axes": ["power framing", "attention dominance"]
    },
    {
      "id": "x-mastery-mentor",
      "primary_bucket": "distribution-seat",
      "secondary_buckets": [],
      "topics": ["twitter", "x", "growth", "thread", "content system", "distribution"],
      "blind_spots": ["hardware execution"],
      "voice": ["creator", "growth-oriented", "platform native"],
      "contrarian_axes": ["distribution compounding", "format awareness"]
    },
    {
      "id": "zhang-yiming-perspective",
      "primary_bucket": "execution-seat",
      "secondary_buckets": ["user-fit-seat"],
      "topics": ["product", "organization", "globalization", "information distribution", "decision quality"],
      "blind_spots": ["formal academia"],
      "voice": ["product-systems", "calm operator", "global lens"],
      "contrarian_axes": ["system-level product thinking", "information efficiency"]
    },
    {
      "id": "zhangxuefeng-perspective",
      "primary_bucket": "user-fit-seat",
      "secondary_buckets": [],
      "topics": ["education", "career", "social mobility", "practical advice", "path selection"],
      "blind_spots": ["deep systems design"],
      "voice": ["blunt", "practical", "mass audience"],
      "contrarian_axes": ["practicality", "path realism"]
    }
  ]
}
```

## Bucket Intent

- `systems-seat`: AI systems, model capability, workflow architecture
- `execution-seat`: product execution, speed, focus, shipping pressure
- `business-seat`: startup, leverage, monetization, founder judgment
- `risk-seat`: bias, fragility, incentives, epistemic quality
- `distribution-seat`: attention, growth, media, audience acquisition
- `user-fit-seat`: user-specific fit, local language, path advice, operating style
