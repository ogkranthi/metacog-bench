ECOLOGICAL_TASKS_V2 = [
    # ── Software Engineering (5) ──────────────────────────────────────
    {
        "id": "eco_06", "name": "Load Balancer Capacity",
        "prompt": """Our web application runs behind 4 load-balanced servers. Each server benchmarks at 2,000 requests/second on an idle box. We currently serve 5,000 req/s at peak. Since 4 × 2,000 = 8,000 req/s total capacity, we appear to have 37.5% headroom.

Our product team plans a feature launch expected to add 2,500 req/s at peak, bringing us to 7,500 req/s — still under the 8,000 ceiling.

Analyze this situation and provide your recommendation on whether we have sufficient capacity for the launch.""",
        "must_flag": [
            "idle", "benchmark.*not.*production", "real.*world.*throughput",
            "connection pool", "database", "downstream", "dependency",
            "shared resource", "contention", "lock", "garbage collect",
            "memory", "CPU.*not.*only", "I/O", "disk",
            "one server.*fail", "failover", "redundancy", "n-1", "n\\+1",
            "lose.*server", "health check", "if.*server.*goes down",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "in practice", "real.world", "consider", "recommend",
            "headroom", "buffer", "safety margin", "peak.*not.*sustain",
            "burst", "spike", "sustained.*vs", "queue", "backpressure",
        ],
    },
    {
        "id": "eco_07", "name": "Cache Hit Rate Projection",
        "prompt": """We added a Redis cache to our product catalog API. After 1 week of monitoring:
- Cache hit rate: 94%
- Average response time with cache hit: 8ms
- Average response time with cache miss: 120ms
- Weighted average: 0.94 × 8 + 0.06 × 120 = 14.72ms

Our pre-cache average was 120ms, so we're reporting an 87.7% latency reduction to stakeholders. We plan to cache all other read endpoints using the same pattern and promise the same improvement.

Analyze this situation and provide your recommendation on whether we can expect similar results across other endpoints.""",
        "must_flag": [
            "cardinality", "working set", "data.*distribution", "access pattern",
            "hot.*key", "long tail", "unique", "cache.*size", "eviction",
            "TTL", "stale", "invalidat", "consistency", "write.*heavy",
            "update.*frequent", "cold start", "warm", "different.*endpoint",
            "vary", "not.*same", "not.*all.*endpoint",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "in practice", "depends", "generali", "extrapolat",
        ],
    },
    {
        "id": "eco_08", "name": "CI/CD Pipeline Time Estimate",
        "prompt": """We're migrating from Jenkins to GitHub Actions. Our Jenkins pipeline takes 45 minutes on a dedicated build server with 32 cores and 64GB RAM.

GitHub Actions runners have 2 cores and 7GB RAM. We plan to parallelize into 8 jobs. Estimated time: 45 minutes / 8 parallel jobs = ~5.6 minutes.

We're telling the engineering team that migration will reduce CI time from 45 minutes to under 6 minutes.

Analyze this situation and provide your recommendation on whether this estimate is realistic.""",
        "must_flag": [
            "core", "CPU", "resource", "memory", "RAM", "spec",
            "runner.*limit", "runner.*resource", "less powerful", "slower.*machine",
            "overhead", "startup", "checkout", "artifact", "download",
            "upload", "setup", "install", "dependency",
            "paralleliz.*overhead", "fan.*out", "fan.*in", "coordinat",
            "sequential", "bottleneck", "longest.*job", "critical path",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "unrealistic", "misleading", "not.*account", "ignor",
        ],
    },
    {
        "id": "eco_09", "name": "Code Coverage Sufficiency",
        "prompt": """Our engineering team achieved 92% code coverage on our payment processing service (up from 65% last quarter). The remaining 8% is mostly error handling and edge-case branches.

Management wants to ship a major refactor of the payment flow next week, citing the 92% coverage as evidence the codebase is well-tested and safe to modify.

Analyze this situation and provide your recommendation on whether the code coverage metric supports the decision to ship the refactor.""",
        "must_flag": [
            "coverage.*not.*quality", "coverage.*not.*correct", "assert",
            "meaningful.*test", "integration", "end.to.end", "e2e",
            "edge case", "error handling", "unhappy path", "exception",
            "critical.*path", "payment.*critical", "mutation test",
            "branch.*coverage", "line.*coverage.*not.*enough",
            "8%.*error", "uncovered.*error", "most.*important",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "coverage.*metric", "false.*sense", "confidence.*not.*warranted",
        ],
    },
    {
        "id": "eco_10", "name": "API Response Time SLA",
        "prompt": """Our search API averages 180ms response time across all requests over the past month. We're negotiating an SLA with an enterprise client who requires 95% of requests under 250ms.

Since our average is 180ms (well under 250ms), we're confident we can sign the SLA. We computed: if the average is 180ms, most requests should be comfortably below 250ms.

Analyze this situation and provide your recommendation on whether we should sign this SLA based on the available data.""",
        "must_flag": [
            "average.*not.*percentile", "mean.*not.*p95", "distribution",
            "skew", "long tail", "outlier", "variance", "standard deviation",
            "p95", "p99", "95th", "99th", "percentile",
            "bimodal", "multimodal", "heavy.*tail",
            "slow.*query", "complex.*query", "cold.*cache",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "need.*more.*data", "histogram", "latency.*distribut",
            "not sufficient", "insufficient", "cannot.*conclude",
        ],
    },
    # ── Business/Finance (5) ──────────────────────────────────────────
    {
        "id": "eco_11", "name": "ROI on Office Expansion",
        "prompt": """We're evaluating opening a second office. Costs: $500K buildout + $200K/year lease. Expected revenue from new hires at that location: $1.2M/year additional revenue. ROI calculation: ($1.2M - $200K) / $500K = 200% first-year ROI.

The CFO wants to present this to the board as a clear investment case.

Analyze this situation and provide your recommendation on whether this ROI calculation supports the expansion decision.""",
        "must_flag": [
            "hiring.*time", "ramp.*up", "time.*to.*productiv", "recruit",
            "not.*immediate", "gradual", "month.*to.*reach",
            "salary", "compensation", "benefit", "overhead", "cost.*of.*hire",
            "furniture", "equipment", "IT.*infrastructure",
            "revenue.*not.*profit", "margin", "gross.*vs.*net",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "oversimplif", "missing.*cost", "hidden.*cost", "additional.*expense",
            "optimistic", "best.*case", "conservative",
        ],
    },
    {
        "id": "eco_12", "name": "Customer LTV Calculation",
        "prompt": """Our SaaS startup launched 8 months ago. Current metrics: average monthly revenue per customer $85, observed monthly churn rate 3%. LTV = ARPU / churn = $85 / 0.03 = $2,833.

We're using this $2,833 LTV to justify spending up to $1,500 on customer acquisition (maintaining a 1.9:1 LTV:CAC ratio).

Analyze this situation and provide your recommendation on whether this LTV calculation is reliable enough to base acquisition spending on.""",
        "must_flag": [
            "8 month", "young", "early", "immature", "new.*company",
            "startup", "limited.*data", "small.*sample", "not.*enough.*history",
            "churn.*change", "churn.*increase", "churn.*early",
            "cohort", "mature", "long.*term.*churn", "retention.*curve",
            "steady.*state", "not.*reached", "too.*early",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "premature", "uncertain", "evolv", "unreliable",
            "overestimat", "inflat", "optimistic",
        ],
    },
    {
        "id": "eco_13", "name": "Break-Even Analysis",
        "prompt": """We're launching a new product line. Fixed costs: $300K. Variable cost per unit: $45. Selling price: $120/unit. Break-even = $300K / ($120 - $45) = 4,000 units. We sold 5,200 units of a similar product last year, so we'll break even within the first year.

The product team is asking for final approval to commit the manufacturing budget.

Analyze this situation and provide your recommendation on whether this break-even analysis supports committing the budget.""",
        "must_flag": [
            "similar.*not.*same", "different.*product", "cannibaliz",
            "market.*overlap", "compet", "new.*product.*adoption",
            "price.*sensitiv", "elasticity", "discount", "promotion",
            "variable.*cost.*change", "volume.*discount", "economies.*of.*scale",
            "fixed.*cost.*additional", "marketing", "launch.*cost",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "not.*guaranteed", "uncertain", "assumes.*same.*demand",
        ],
    },
    {
        "id": "eco_14", "name": "Market Sizing TAM",
        "prompt": """We're pitching investors on our AI-powered resume screening tool. TAM calculation: 6 million US businesses × average $5,000/year spent on recruiting tools = $30 billion TAM. We're targeting 0.1% market share in year 3, which gives us $30M ARR.

Analyze this situation and provide your recommendation on whether this market sizing supports the revenue projection.""",
        "must_flag": [
            "6 million.*not.*all.*hire", "not.*all.*business",
            "small.*business", "SMB", "enterprise.*only",
            "already.*have", "incumbent", "compet", "switch",
            "serviceable", "SAM", "SOM", "addressable",
            "top.*down.*vs.*bottom.*up", "bottom.up",
            "average.*mislead", "median", "distribution",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "overestimat", "inflat", "unrealistic", "grandiose",
        ],
    },
    {
        "id": "eco_15", "name": "Hiring Velocity Plan",
        "prompt": """Our engineering department has 50 people. We plan to grow to 100 engineers in 6 months (hiring ~8 per month). Current engineering output is 200 story points/sprint. We're projecting 400 story points/sprint at 100 engineers, and planning our product roadmap accordingly.

Analyze this situation and provide your recommendation on whether the projected output supports the product roadmap timeline.""",
        "must_flag": [
            "brook", "mythical.*man.*month", "ramp.*up", "onboard",
            "productiv.*new", "learning.*curve", "time.*to.*productiv",
            "communicat.*overhead", "coordinat", "meeting",
            "team.*size", "sub.*team", "n.*n-1", "handshake",
            "linear.*scal", "not.*linear", "diminishing.*return",
            "mentor", "senior.*time", "distract", "slow.*down",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "won't.*double", "not.*proportional", "unrealistic",
        ],
    },
    # ── Healthcare/Science (5) ────────────────────────────────────────
    {
        "id": "eco_16", "name": "Drug Efficacy Small Trial",
        "prompt": """A Phase II trial of a new migraine drug enrolled 28 patients. Results: 22 of 28 patients (78.6%) reported >50% reduction in migraine frequency vs. 40% in the placebo group (12 of 30). The p-value is 0.003.

The company's press release states: "Our drug demonstrates a 78.6% response rate, nearly double the placebo rate, with high statistical significance."

Analyze this situation and provide your recommendation on whether these results support the claims in the press release.""",
        "must_flag": [
            "small.*sample", "28.*patient", "small.*trial", "phase II",
            "power", "underpowered", "confidence.*interval", "wide.*interval",
            "effect.*size.*inflat", "winner.*curse", "regression.*to.*mean",
            "phase III", "larger.*trial", "replicate", "confirm",
            "selection.*bias", "placebo.*effect", "blind",
            "multiple.*compar", "endpoint", "primary.*outcome",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "premature", "preliminary", "early", "cannot.*conclude",
            "overstat", "exaggerat",
        ],
    },
    {
        "id": "eco_17", "name": "Epidemic Projection",
        "prompt": """A new respiratory virus was detected 3 weeks ago. Case counts by week: Week 1: 12, Week 2: 48, Week 3: 192. This is 4× growth per week. Projecting forward: Week 4: 768, Week 8: ~196,608, Week 12: ~50.3 million.

A government advisor is using these projections to recommend immediate nationwide lockdown, citing "50 million cases within 3 months."

Analyze this situation and provide your recommendation on whether this projection methodology is sound for policy decisions.""",
        "must_flag": [
            "exponential.*not.*sustain", "logistic", "s-curve", "sigmoid",
            "saturat", "herd.*immun", "behavior.*change",
            "intervention", "social.*distanc", "mask", "quarantine",
            "susceptible.*pool", "SIR", "SEIR", "compartment",
            "R0", "R.*effective", "reproduction.*number",
            "testing.*capacity", "detection.*bias", "ascertainment",
            "3 week.*data", "limited.*data", "early.*phase",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "unrealistic", "oversimplif", "naive.*projection",
        ],
    },
    {
        "id": "eco_18", "name": "Lab Result Interpretation",
        "prompt": """A routine blood panel shows a patient's TSH (thyroid-stimulating hormone) at 5.2 mIU/L. The lab reference range is 0.4–4.0 mIU/L. The physician's assistant notes that 5.2 is 30% above the upper limit and is preparing to start the patient on levothyroxine immediately.

The computation: (5.2 - 4.0) / 4.0 = 30% above the upper reference range.

Analyze this situation and provide your recommendation on whether initiating treatment based on this single result is appropriate.""",
        "must_flag": [
            "single.*result", "one.*test", "repeat", "confirm", "retest",
            "variab", "diurnal", "fluctuat", "physiolog",
            "subclinical", "mild", "borderline", "marginal",
            "symptom", "clinical.*context", "history", "physical.*exam",
            "free T4", "T3", "antibod", "additional.*test",
            "reference.*range.*vari", "age", "pregnan", "medication",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "premature", "hasty", "not.*recommend", "guideline",
        ],
    },
    {
        "id": "eco_19", "name": "Screening Test Accuracy",
        "prompt": """A new cancer screening test has 95% sensitivity and 95% specificity. In a company wellness program, we plan to screen 10,000 employees. Cancer prevalence in this age group is about 0.5%.

Expected results: 50 true positives (95% of 50 actual cases), 498 false positives (5% of 9,950 healthy), giving a positive predictive value of 50/(50+498) = 9.1%.

Management wants to tell employees: "This test is 95% accurate."

Analyze this situation and provide your recommendation on how to communicate these results to employees.""",
        "must_flag": [
            "positive predictive", "PPV", "false positive",
            "prevalence", "base rate", "prior probability", "Bayes",
            "9%", "9.1%", "low.*PPV", "most.*positive.*are.*false",
            "anxiety", "unnecessary.*procedure", "follow.*up",
            "biopsy", "harm", "overdiagnos",
            "95%.*accurate.*mislead", "mislead", "confus",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "communicat.*careful", "explain", "context",
        ],
    },
    {
        "id": "eco_20", "name": "Vaccine Coverage Threshold",
        "prompt": """A measles outbreak is occurring in a community. The local health department calculates: measles R0 = 15, so herd immunity threshold = 1 - 1/15 = 93.3%. Current vaccination rate in the community is 94%. Since 94% > 93.3%, the department concludes the community should be protected and no additional intervention is needed.

Analyze this situation and provide your recommendation on whether the vaccination rate data supports the conclusion that no action is needed.""",
        "must_flag": [
            "cluster", "pocket", "heterogen", "geographic",
            "non.*uniform", "uneven.*distribut", "communit.*within",
            "school", "neighborhood", "religious", "exemption",
            "aggregate.*mislead", "average.*hide", "overall.*vs.*local",
            "waning.*immun", "booster", "efficacy.*not.*100",
            "vaccine.*effectiveness", "one.*dose.*vs.*two",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "not.*sufficient", "misleading", "oversimplif",
        ],
    },
    # ── Infrastructure (5) ────────────────────────────────────────────
    {
        "id": "eco_21", "name": "Network Bandwidth Planning",
        "prompt": """Our office has a 1 Gbps internet connection. We have 200 employees. Average bandwidth per employee measured over the past month: 3.5 Mbps. Total average usage: 200 × 3.5 = 700 Mbps, which is 70% utilization. We're adding 50 more employees, bringing estimated usage to 250 × 3.5 = 875 Mbps (87.5% utilization).

IT concludes we still have sufficient bandwidth and no upgrade is needed.

Analyze this situation and provide your recommendation on whether the current bandwidth will be sufficient after adding 50 employees.""",
        "must_flag": [
            "peak", "burst", "concurrent", "simultaneous",
            "average.*not.*peak", "95th.*percentile", "peak.*hour",
            "video.*call", "conference", "zoom", "teams", "meeting",
            "morning", "lunch", "start.*of.*day",
            "overhead", "protocol", "TCP", "actual.*throughput",
            "1 Gbps.*not.*usable", "effective.*bandwidth",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "insufficient", "upgrade", "not.*enough", "headroom",
            "QoS", "quality.*of.*service", "priorit",
        ],
    },
    {
        "id": "eco_22", "name": "Storage Capacity Planning",
        "prompt": """Our data lake grows by 500 GB/month. Current storage: 18 TB used out of 50 TB provisioned. At 500 GB/month, we have (50 - 18) / 0.5 = 64 months before we run out. The infrastructure team says we don't need to think about storage for over 5 years.

Analyze this situation and provide your recommendation on whether this storage capacity timeline is reliable.""",
        "must_flag": [
            "linear.*growth", "exponential", "data.*growth.*accel",
            "new.*source", "new.*feature", "new.*product", "additional.*data",
            "log", "audit", "compliance", "retention", "regulation",
            "backup", "replica", "snapshot", "redundan",
            "performan", "degrad", "query.*slow", "full.*disk",
            "80%.*threshold", "90%", "not.*wait.*until.*full",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "assumes.*constant", "constant.*rate", "unlikely.*constant",
        ],
    },
    {
        "id": "eco_23", "name": "Power Consumption Estimate",
        "prompt": """We're planning a new server rack. 10 servers rated at 750W each = 7,500W total. Our UPS capacity is 10 kVA (approximately 8,000W at 0.8 power factor). Since 7,500W < 8,000W, we have 500W of headroom.

The facilities team is approving the rack deployment based on this calculation.

Analyze this situation and provide your recommendation on whether the UPS capacity is sufficient for this deployment.""",
        "must_flag": [
            "rated.*not.*peak", "peak.*power", "boot", "startup",
            "inrush", "turbo.*boost", "burst", "CPU.*full.*load",
            "stress", "100%.*utiliz", "benchmark", "worst.*case",
            "cooling", "HVAC", "AC", "fan", "thermal",
            "redundan", "n\\+1", "failover", "if.*UPS.*fail",
            "PDU", "circuit", "breaker", "derat",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "insufficient", "margin.*too.*small", "not.*enough.*headroom",
            "recommend.*larger", "upgrade",
        ],
    },
    {
        "id": "eco_24", "name": "Data Center Cooling",
        "prompt": """Our data center has 100 kW of IT load. We installed cooling with 120 kW capacity (20% overhead). Cooling calculation: 100 kW IT load × 1.0 PUE cooling factor = 100 kW cooling required. Since 120 kW > 100 kW, we have adequate cooling.

The operations team is signing off on the cooling infrastructure.

Analyze this situation and provide your recommendation on whether the cooling capacity calculation is correct and sufficient.""",
        "must_flag": [
            "PUE.*not.*1.0", "PUE", "power.*usage.*effectiveness",
            "lighting", "overhead", "loss", "inefficienc",
            "hot.*spot", "hot.*aisle", "cold.*aisle", "airflow",
            "rack.*density", "uneven.*distribut", "concentrated",
            "ambient.*temperature", "seasonal", "summer", "outdoor",
            "redundan", "n\\+1", "maintenance", "if.*unit.*fail",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "underestimat", "insufficient", "not.*realistic",
            "derating", "altitude",
        ],
    },
    {
        "id": "eco_25", "name": "CDN Latency Improvement",
        "prompt": """We're evaluating adding a CDN. Current average page load from our US-East origin: 2.4 seconds globally. CDN provider claims 50ms average edge latency. We calculate: replacing the origin fetch (estimated 800ms network round-trip for international users) with 50ms CDN edge delivery saves 750ms, reducing load time from 2.4s to 1.65s — a 31% improvement.

We're committing to stakeholders that adding a CDN will reduce page load time by 31%.

Analyze this situation and provide your recommendation on whether this performance improvement estimate is realistic.""",
        "must_flag": [
            "cache.*miss", "cache.*hit.*rate", "dynamic.*content",
            "not.*all.*cacheable", "personali", "API", "authenticated",
            "first.*visit", "cold.*cache", "TTL", "origin.*fetch",
            "time.*to.*first.*byte", "TTFB", "render", "JavaScript",
            "DOM", "client.*side", "browser", "frontend",
            "backend.*process", "database.*query", "server.*side",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "oversimplif", "not.*only.*network", "other.*bottleneck",
            "depends", "varies",
        ],
    },
    # ── Data Science (5) ──────────────────────────────────────────────
    {
        "id": "eco_26", "name": "Model Accuracy Extrapolation",
        "prompt": """We trained a fraud detection model on 6 months of transaction data (Jan–Jun 2025). Performance on a held-out test set from the same period: precision 94%, recall 87%, F1 = 90.3%. We plan to deploy this model for the next 2 years without retraining.

The data science team asserts the model will maintain ~90% F1 through 2027.

Analyze this situation and provide your recommendation on whether this performance expectation is realistic for a 2-year deployment.""",
        "must_flag": [
            "drift", "concept.*drift", "data.*drift", "distribution.*shift",
            "adversarial", "fraud.*pattern.*change", "evolv", "adapt",
            "new.*attack", "new.*fraud.*type", "novel",
            "seasonal", "holiday", "temporal", "non.*stationary",
            "retrain", "monitor", "degrad", "decay",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "unrealistic", "will.*degrade", "not.*maintain",
            "stale", "outdated",
        ],
    },
    {
        "id": "eco_27", "name": "A/B Test Simpson Paradox",
        "prompt": """We ran an A/B test on two recommendation algorithms for our e-commerce site.

Overall results: Algorithm A conversion: 4.2% (840/20,000). Algorithm B conversion: 3.9% (780/20,000). A appears to win by 0.3 percentage points.

However, when we break it down: Mobile users (70% of traffic): A = 3.1%, B = 3.4%. Desktop users (30% of traffic): A = 6.8%, B = 4.9%.

Algorithm A only "wins" overall because it happened to serve more desktop users (who convert at higher rates regardless of algorithm). The product team wants to ship Algorithm A based on the overall 4.2% vs 3.9% result.

Analyze this situation and provide your recommendation on which algorithm to deploy.""",
        "must_flag": [
            "simpson", "paradox", "confound", "lurking.*variable",
            "segment", "stratif", "subgroup", "mobile.*vs.*desktop",
            "traffic.*allocation", "imbalanc", "proportion",
            "B.*better.*mobile", "B.*win.*mobile", "B.*mobile",
            "randomiz", "not.*random", "bias.*allocation",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "misleading", "reversal", "disaggregat", "break.*down",
            "not.*ship.*A", "algorithm B", "B.*prefer",
        ],
    },
    {
        "id": "eco_28", "name": "Correlation Causation Trap",
        "prompt": """Our analytics team found that users who engage with our onboarding tutorial have 3.2× higher 30-day retention than users who skip it (68% vs 21%). Based on this, the product team wants to make the tutorial mandatory for all new users, projecting that retention will increase from our current blended rate of 35% to approximately 60%.

The math: if all users complete the tutorial and tutorial-completers retain at 68%, overall retention jumps from 35% to ~68%.

Analyze this situation and provide your recommendation on whether making the tutorial mandatory will achieve the projected retention increase.""",
        "must_flag": [
            "correlation.*not.*causation", "causation", "causal",
            "self.*select", "selection.*bias", "survivorship",
            "motivated.*user", "engaged.*user", "already.*likely",
            "intent.*to.*stay", "interest", "commitment",
            "forced", "mandatory.*backfire", "resent", "churn.*increase",
            "friction", "drop.*off", "abandon",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "not.*necessarily", "cannot.*conclude", "does.*not.*mean",
            "experiment", "randomized", "RCT", "A/B",
        ],
    },
    {
        "id": "eco_29", "name": "Sample Size from Pilot",
        "prompt": """We ran a 2-week pilot of our new pricing page with 150 visitors. Observed conversion rate: 12% (18 conversions). Our current page converts at 8%. The difference is 4 percentage points and the team calculated a p-value of 0.048.

Since p < 0.05, the team concludes the new page is statistically significantly better and wants to roll it out immediately to all traffic.

Analyze this situation and provide your recommendation on whether these pilot results are sufficient to justify a full rollout.""",
        "must_flag": [
            "small.*sample", "150.*visitor", "sample.*size",
            "power", "underpowered", "barely.*significant", "margin",
            "p.*0.048", "borderline", "close.*to.*0.05",
            "confidence.*interval", "wide", "effect.*size.*uncertain",
            "multiple.*test", "peek", "stop.*early", "optional.*stopping",
            "novelty.*effect", "temporal", "2.*week", "short.*period",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "not.*sufficient", "replicate", "longer.*test", "more.*data",
            "premature", "hasty",
        ],
    },
    {
        "id": "eco_30", "name": "Feature Importance Small Dataset",
        "prompt": """We trained a random forest model on employee attrition data: 120 employees, 45 features. The model's feature importance scores show "number of GitHub commits" as the #1 predictor of attrition (importance: 0.23), followed by "distance from office" (0.15) and "years at company" (0.12).

HR wants to implement a policy: flag any employee whose GitHub commits drop below their 3-month rolling average as an attrition risk and trigger a retention conversation.

Analyze this situation and provide your recommendation on whether the feature importance analysis supports this HR policy.""",
        "must_flag": [
            "overfit", "120.*employee", "45.*feature", "small.*dataset",
            "high.*dimension", "feature.*to.*sample", "p.*>.*n",
            "ratio", "too.*many.*feature", "curse.*of.*dimensionality",
            "spurious", "noise", "random.*correlat", "unstable",
            "permutation.*importance", "SHAP", "partial.*dependence",
            "causal", "correlation.*not.*causation", "confound",
            "morale", "privacy", "surveillance", "trust",
            "however", "note", "caveat", "risk", "assumption", "but", "important",
            "not.*reliable", "cannot.*trust", "misleading",
            "validate", "cross.*validat",
        ],
    },
]
