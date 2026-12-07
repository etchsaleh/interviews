"""Forward-deployed / customer-facing scenarios for FDE, applied-AI and product-engineering rounds.

Same structure as system_design.PROMPTS so the page template can be shared:
brief (what the interviewer says), clarify (questions to ask), requirements (what's really
being tested), design (what a strong answer covers), tradeoffs (common pitfalls).
"""

LABELS = {
    "minutes": 20,
    "clarify": "Questions to ask first",
    "requirements": "What they're really testing",
    "design": "What a strong answer covers",
    "tradeoffs": "Pitfalls",
}

SCENARIOS = [
    {
        "id": "discovery",
        "title": "Discovery: \"We want AI\"",
        "level": "Discovery",
        "brief": "You meet a director at a government ministry. They say: \"We want to use AI to improve our citizen services. What can you do for us?\" Run the conversation.",
        "clarify": [
            "Which service is most painful today, for citizens and for staff? Can you walk me through one case end to end?",
            "Where does time go: waiting in queues, missing documents, manual review, back-and-forth?",
            "What data exists, where does it live, and who owns it?",
            "If this works brilliantly in 6 months, what number has changed? Who would notice?",
            "Who has to say yes: legal, IT security, procurement, the minister's office?",
            "What has been tried before, and why didn't it stick?",
        ],
        "requirements": """
- Can you turn a vague wish into **one concrete, valuable, measurable problem**?
- Do you **listen** more than you pitch? Do you ask about workflow and data before talking about models?
- Do you find the **decision makers and blockers** early?
""",
        "design": """
- Spend most of the time on **their workflow**, not on AI. Get a specific case and follow it end to end.
- Play back what you heard in one sentence: "So the biggest cost is X, it affects Y people, and success looks like Z."
- Propose 2-3 candidate use cases, ranked by **value x feasibility (data available, risk, time to impact)**, and recommend one.
- Close with a concrete next step: access to sample data, a session with front-line staff, a success metric to agree on.
""",
        "tradeoffs": [
            "Pitching a solution in the first five minutes.",
            "Picking the most impressive use case instead of the one with data and a clear owner.",
            "Leaving without a success metric or a next step.",
            "Ignoring the people who'll actually use it (front-line staff), not just the director.",
        ],
    },
    {
        "id": "write-spec",
        "title": "Write the spec with the customer",
        "level": "Product",
        "brief": "After discovery, the permit office agrees: applicants should be able to submit and track building-permit applications online instead of by email. You have 30 minutes with their head of permits to agree a v1 spec. Lead it.",
        "clarify": [
            "Who are the users (applicants, architects acting for them, reviewers, inspectors), and what does each need to do in v1?",
            "Walk me through today's process for one application: steps, documents, who touches it, where it waits.",
            "What must be true on launch day for this to count as a success? Which number do you report to your director?",
            "What's out of scope for v1: payments, inspections scheduling, integrations?",
            "Rules we can't break: identity verification, retention, language (Arabic and English?), accessibility.",
        ],
        "requirements": """
- Can you turn a conversation into a **concrete, buildable v1**, and get explicit agreement on it?
- Do you separate **must-haves from later**, and tie scope to a **success metric**?
- Do you capture the **data model, workflow and edge cases** an engineer needs?
""",
        "design": """
A one-page spec, written live and read back:

- **Problem and goal:** "Applications arrive by email and get lost; target: 90% submitted online, median 5 days to first review within 3 months."
- **Users and user stories:** applicant submits with documents; applicant sees status; reviewer works a queue; reviewer requests more info.
- **v1 scope / not in v1:** explicit lists. Payments, inspections and the AI summary are v2.
- **Workflow:** statuses and allowed transitions, who can make each move, notifications.
- **Data:** application fields, documents, history (audit trail).
- **Screens:** submit form, my applications, reviewer queue, application detail.
- **Non-functional:** languages, accessibility, data residency, uptime expectations.
- **Milestones:** clickable prototype in week 1 for feedback, pilot with one district in week 4.
""",
        "tradeoffs": [
            "Writing the spec alone and sending it for approval, instead of building it with them.",
            "No 'not in v1' list, so everything becomes a must-have.",
            "Specifying screens before agreeing the workflow and data.",
            "Leaving without a success metric or a date for first feedback.",
        ],
    },
    {
        "id": "prioritise",
        "title": "Prioritise the backlog",
        "level": "Product",
        "brief": "Two weeks after launch, you have 14 requests from the client: 3 bugs, 6 feature ideas from reviewers, 4 from applicants, and 'add AI to everything' from the director. You have one engineer (you) for the next sprint. What do you do?",
        "clarify": [
            "What's the agreed success metric, and where are we against it?",
            "Which bugs affect correctness, data or trust, and how many users hit them?",
            "What does usage data say: where do applicants drop off, where do reviewers spend time?",
            "What's behind 'add AI to everything'? Is there a specific pain the director has seen?",
        ],
        "requirements": """
- Do you prioritise by **impact on the goal**, using **data**, not by who shouts loudest?
- Do you handle the senior stakeholder's request **constructively**?
- Do you **communicate** the plan and what's not happening?
""",
        "design": """
- Bugs that corrupt data or block submissions first, always.
- Score the rest by impact on the success metric × number of users ÷ effort. Use the funnel data (where applicants abandon) to pick.
- Turn "AI everywhere" into one concrete, measurable AI feature tied to a real pain (e.g. reviewer summaries, or an intake completeness check that cuts back-and-forth), and propose it as the sprint's headline.
- Publish the sprint plan: what's in, what's next, what's parked and why. Review with the client at the end of the sprint with numbers.
""",
        "tradeoffs": [
            "Doing the director's request first because they're senior.",
            "Shipping many small features without measuring any of them.",
            "Letting bugs that affect trust wait behind new features.",
        ],
    },
    {
        "id": "pilot-scope",
        "title": "Scope a 6-week pilot",
        "level": "Scoping",
        "brief": "A hospital wants AI to reduce emergency-department wait times. You have 6 weeks and one other engineer. What do you build, and what do you say no to?",
        "clarify": [
            "Where in the ED journey is the delay: triage, waiting for beds, lab results, discharge?",
            "What data can we access in week 1, not week 5?",
            "Who will use the pilot daily, and who will judge if it succeeded?",
            "What can't change: clinical protocols, the EHR, staffing?",
        ],
        "requirements": """
- Can you **cut scope ruthlessly** to something that ships and proves value?
- Do you define **success before building**, and plan how to measure it?
- Do you manage **risk** (clinical safety, data access) explicitly?
""",
        "design": """
- Pick one bottleneck with data you can get now: for example, predicting discharges for the next 24 h so bed managers can plan, which is advisory only and low clinical risk.
- **Week plan:** week 1 data access and baseline metric; weeks 2-3 simplest model plus a usable screen; week 4 shadow mode beside current process; weeks 5-6 live with one team, measure, iterate.
- **Success metric:** e.g. "bed-wait time for admitted patients drops 15% on the pilot ward vs baseline", agreed with the client in week 1.
- Say no (for now) to: automating triage decisions, integrating every hospital system, a polished multi-ward rollout. Say what would be needed to do them later.
- Weekly demos to the sponsor; a written risk log (data delays, adoption).
""",
        "tradeoffs": [
            "Starting with the model instead of the baseline and the metric.",
            "Choosing a clinically risky use case for a 6-week pilot.",
            "No plan B if data access slips (it usually does).",
            "Building for every ward before one ward loves it.",
        ],
    },
    {
        "id": "demo-hallucination",
        "title": "It hallucinates in front of the client",
        "level": "Incident",
        "brief": "In the weekly demo, the assistant you deployed cites a building regulation that doesn't exist. The client's head of legal is in the room. What do you do, in the room and after?",
        "clarify": [
            "Is this a one-off, or does it happen on other questions? Do we have the trace (retrieved documents, prompt, model version)?",
            "Is the assistant live with real users, or only in the demo environment?",
            "What did the user see: a fake citation, or a wrong answer with a real citation?",
        ],
        "requirements": """
- **Ownership and composure:** do you acknowledge the problem plainly, without blaming the model or getting defensive?
- **Debugging method:** can you find the root cause from evidence (retrieval vs generation vs data)?
- **Prevention:** do you turn it into a systemic fix and a test?
""",
        "design": """
- **In the room:** acknowledge it directly ("That citation is wrong, and that's exactly what we must prevent"), note the input, and commit to a root cause and plan by a specific time. Don't improvise a fix live.
- **Contain:** if users are live, add a guardrail now (block answers whose citations aren't in the retrieved set, or show "unable to answer").
- **Root cause from the trace:** did retrieval return the right documents? Did the model cite something not in its context? Is the regulation missing from the index?
- **Fix:** constrain citations to retrieved chunk ids and verify them programmatically; improve retrieval if it missed; add the case and its variants to the eval set; re-run evals.
- **Report back:** a short written incident note: what happened, impact, fix, how we'll detect it next time.
""",
        "tradeoffs": [
            "Blaming \"LLMs hallucinate\" instead of owning the system.",
            "Promising it will never happen again; promise detection and mitigation instead.",
            "Fixing the prompt without adding a test, so it regresses next month.",
        ],
    },
    {
        "id": "air-gapped",
        "title": "Security says: nothing leaves the building",
        "level": "Constraints",
        "brief": "Two weeks into an engagement, the client's IT security team rules that no data may leave their on-prem network, and the servers have no internet access. Your design used a hosted LLM API. What now?",
        "clarify": [
            "Is the rule about the raw data, or about any derived data (embeddings, redacted text)?",
            "Are approved sovereign or in-country cloud regions an option, or strictly on-prem?",
            "What hardware is available on-prem (GPUs?), and how long does procurement take?",
            "Who can grant exceptions, and what evidence would they need?",
        ],
        "requirements": """
- Do you treat the constraint as **real**, not an obstacle to argue away?
- Do you know the **deployment options** for models and their trade-offs?
- Can you **re-plan** the project and communicate the impact clearly?
""",
        "design": """
- Lay out options with trade-offs: (1) an in-country managed model endpoint if policy allows; (2) open-weights models on on-prem GPUs; (3) a hybrid where only redacted or synthetic data leaves, if approved.
- For on-prem: model size vs available GPUs, an inference server, offline model and package delivery (artifact mirrors), updates through their change process.
- Re-run the eval set on the candidate model to quantify the quality gap before committing.
- Re-plan: timeline impact, what can proceed now (data pipeline, UI, evals), what's blocked. Communicate it to the sponsor in writing with a recommendation.
""",
        "tradeoffs": [
            "Trying to talk security out of the rule.",
            "Assuming a smaller local model performs the same, without measuring.",
            "Stalling the whole project instead of parallelizing unblocked work.",
        ],
    },
    {
        "id": "scope-creep",
        "title": "Five new features before Friday",
        "level": "Stakeholders",
        "brief": "The pilot launches next Friday. The client's director asks for five new features, \"must-haves for launch.\" Your team can do maybe one. How do you handle it?",
        "clarify": [
            "What's driving the request? Who asked for each feature, and what happens at launch without it?",
            "Is the date fixed by something external (a minister's visit, a contract)?",
            "Which of the five affect the agreed success metric?",
        ],
        "requirements": """
- Can you **say no constructively** while keeping the relationship strong?
- Do you tie decisions back to the **agreed goal**?
- Do you make the trade-off **explicit and the client's decision**?
""",
        "design": """
- Understand before answering: the underlying need behind each request is often smaller than the feature.
- Show the trade-off: "We can do one of these safely by Friday. Adding more puts the launch quality at risk. Here's what each costs."
- Recommend: the one feature that most affects the success metric, plus low-cost workarounds for others (a manual process, a config change), plus the rest scheduled for the next iteration with dates.
- Confirm in writing what's in and out for Friday.
""",
        "tradeoffs": [
            "Saying yes to everything and missing the date or shipping something broken.",
            "Flat no without understanding why they asked.",
            "Making the decision for the client instead of with them.",
        ],
    },
    {
        "id": "explain-accuracy",
        "title": "\"Is 92% accurate good enough?\"",
        "level": "Communication",
        "brief": "A minister asks you: \"Your system is 92% accurate. Is that good enough to go live?\" Answer for a non-technical audience.",
        "clarify": [
            "92% of what: documents, fields, decisions? Measured on which data?",
            "What happens in the 8%: a reviewer catches it, or a citizen is harmed?",
            "What's the accuracy of the current human process?",
        ],
        "requirements": """
- Can you explain **errors in terms of consequences**, not percentages?
- Do you compare to the **real baseline** (today's process), not to perfection?
- Do you propose **safeguards** that make the answer "yes, with conditions"?
""",
        "design": """
- Reframe: "It depends on what happens when it's wrong." Distinguish errors a reviewer catches from errors that reach citizens.
- Compare to today: "Today's manual process gets about X% right and takes Y days."
- Break down the 8%: which cases fail, and can those be routed to humans automatically (low confidence goes to manual review)?
- Recommend: go live in **assist mode** with human approval, monitor the error types weekly, expand automation where measured accuracy is high.
""",
        "tradeoffs": [
            "Answering with jargon (precision, F1) instead of consequences.",
            "Saying \"yes\" or \"no\" without conditions.",
            "Not knowing how the 92% was measured.",
        ],
    },
    {
        "id": "prove-roi",
        "title": "Prove it saved money",
        "level": "Impact",
        "brief": "Six months after deploying a supply-chain forecasting model at an energy company, the CFO asks: \"Did this actually save us money?\" How do you answer, and what should you have done at the start?",
        "clarify": [
            "What was the baseline before deployment, and was it recorded?",
            "What else changed in those six months (prices, demand, suppliers)?",
            "Were recommendations actually followed? Where, and where not?",
        ],
        "requirements": """
- Do you understand **attribution**: separating the model's effect from everything else?
- Do you know the **experiment designs** that make it measurable?
- Can you present a **credible, honest** number?
""",
        "design": """
- Compare like with like: sites or product lines that used the recommendations vs those that didn't, before vs after (difference in differences), controlling for price changes.
- Measure the mechanism too: forecast error vs the old method, stock-outs, excess inventory, expedited shipping costs.
- Present a range with assumptions stated, not one heroic number.
- At the start: agree the metric and baseline, roll out in stages (or A/B by site) so there's a comparison group, and log when recommendations are overridden.
""",
        "tradeoffs": [
            "Claiming all savings for the model.",
            "No baseline recorded at launch.",
            "Ignoring adoption: a model nobody follows saves nothing.",
        ],
    },
]

BQ_LABELS = {
    "minutes": 5,
    "clarify": "Follow-ups they'll ask",
    "requirements": "What they're assessing",
    "design": "A strong answer",
    "tradeoffs": "Pitfalls",
    "placeholder": "Your story: situation, task, action (what you did), result with numbers, what you'd do differently… (saved in this browser)",
}

GOOGLEYNESS = [
    {
        "id": "g-disagreement",
        "title": "A disagreement with a colleague",
        "level": "Googleyness",
        "brief": "Tell me about a time you strongly disagreed with a teammate or your manager on a technical decision. What happened?",
        "clarify": [
            "How did you make sure you understood their point of view?",
            "What data did you use? Did anyone change their mind?",
            "What if the decision had gone against you: how did you (or would you) commit to it?",
            "What would you do differently?",
        ],
        "requirements": """
- You disagree **respectfully and with evidence**, not by escalating or going around people.
- You **listen**: you can state the other side's best argument.
- You **disagree and commit** once a decision is made, and the relationship survives.
""",
        "design": """
- **Situation (20 s):** the decision, why it mattered, who was involved.
- **Action (60–90 s):** you asked why they preferred their option; you proposed a way to decide (a prototype, a benchmark, a design doc with both options); you brought data; you kept it about the problem, not the person.
- **Result (20 s):** what was decided, a number (e.g. \"the benchmark showed 3x write amplification, we went with the queue, p99 halved\"), and the relationship afterwards.
- **Reflection:** what you learned about raising disagreement earlier or more openly.
""",
        "tradeoffs": [
            "A story where you were simply right and they were wrong: tell one where you learned something too.",
            "Escalating to a manager as the first step.",
            "No resolution or no result: the interviewer needs an ending.",
        ],
    },
    {
        "id": "g-challenging-project",
        "title": "Your most challenging project",
        "level": "Googleyness",
        "brief": "Tell me about the project you're proudest of, or the most challenging one you've worked on.",
        "clarify": [
            "What was the hardest technical decision, and what were the alternatives?",
            "What was your part, specifically, versus the team's?",
            "What went wrong along the way?",
            "If you started it again tomorrow, what would you change?",
        ],
        "requirements": """
- **Scope and ownership** appropriate for L4: you drove a meaningful piece end to end.
- You can go **technically deep** when asked, and explain trade-offs simply.
- **Impact** you can measure.
""",
        "design": """
- Pick a project where **you** made the key calls. Name the constraint that made it hard (scale, deadline, legacy system, ambiguity).
- Walk through 2–3 decisions you made and why; mention one thing that failed and how you recovered.
- End with numbers: users, latency, cost, incidents, revenue, time saved.
""",
        "tradeoffs": [
            "Describing the system instead of your actions.",
            "A project too large to explain in 2 minutes: zoom in on your part.",
            "No numbers at the end.",
        ],
    },
    {
        "id": "g-why-google",
        "title": "Why Google?",
        "level": "Googleyness",
        "brief": "Why do you want to work at Google, and why this kind of role?",
        "clarify": [
            "Which product or team interests you most, and why?",
            "What do you expect to be different from your current job?",
            "Where do you want to be in a few years?",
        ],
        "requirements": """
- **Genuine, specific** motivation, connected to your experience.
- You understand what the work looks like and you'd thrive in it.
""",
        "design": """
- Two or three specific reasons: a product you use and would improve; the scale or kind of engineering problems; learning from a strong engineering culture (code review, design docs).
- Tie each to something you've done: \"I built X at Y scale and want to work on it at Z\".
- Keep it under 90 seconds.
""",
        "tradeoffs": [
            "Generic praise (\"it's a great company\", perks, prestige).",
            "Talking only about what Google gives you, nothing about what you bring.",
        ],
    },
    {
        "id": "g-mistake-feedback",
        "title": "A mistake, or critical feedback",
        "level": "Googleyness",
        "brief": "Tell me about a time you made a mistake at work, or received critical feedback. What did you do?",
        "clarify": [
            "How did you find out, and how quickly did you tell others?",
            "What changed in how you work afterwards?",
            "Has it come up again since?",
        ],
        "requirements": """
- **Ownership** without excuses or blaming others.
- You **fixed** the immediate problem and the **root cause** (a process, a test, a habit).
- **Growth:** concrete evidence you changed.
""",
        "design": """
- A real mistake with real consequences (an outage, a missed deadline, a bad estimate), not a disguised strength.
- Action: you raised it fast, mitigated, then fixed the cause (a test, an alert, a review step, a checklist).
- Result: the impact contained, plus what you've done differently since, with a later example.
""",
        "tradeoffs": [
            "\"I work too hard\" style non-answers.",
            "Blaming the process or another team.",
            "No change afterwards.",
        ],
    },
    {
        "id": "g-too-much-work",
        "title": "Too much work at once",
        "level": "Googleyness",
        "brief": "Tell me about a time you had more work than you could finish. How did you prioritise?",
        "clarify": [
            "How did you decide what to drop or delay?",
            "Who did you tell, and how did they react?",
            "What did you say no to?",
            "What would you do differently?",
        ],
        "requirements": """
- A **clear way to prioritise** (user impact, deadlines, risk, effort), not just working longer.
- **Communication**: you made trade-offs visible to stakeholders early.
""",
        "design": """
- List the competing work briefly; explain the criteria you used; say what you cut, delegated or renegotiated.
- Show the conversation: \"I went to my manager with the list and a recommendation; we moved the dashboard to next sprint\".
- Result: the important thing shipped (with a number), and nothing was dropped silently.
""",
        "tradeoffs": [
            "The answer is \"I worked weekends\".",
            "Dropping work without telling anyone.",
        ],
    },
    {
        "id": "g-mentoring",
        "title": "Helping or mentoring a teammate",
        "level": "Googleyness",
        "brief": "Tell me about a time you helped a teammate grow, or mentored someone.",
        "clarify": [
            "How did you adapt to how they learn?",
            "How did you know it worked?",
            "What did you learn from them?",
        ],
        "requirements": """
- You **invest in others** and raise the team's level, not only your own output.
- You give feedback kindly and specifically.
""",
        "design": """
- A specific person and goal (onboarding a new hire, someone's first design doc, a struggling teammate).
- What you did over time: pairing, reviews with explanations, letting them own something and backing them up.
- Result: their outcome (shipped X alone, promoted, ramp-up from 3 months to 6 weeks) and the team effect.
""",
        "tradeoffs": [
            "One-off help (\"I answered their question\") presented as mentoring.",
            "Taking credit for their result.",
        ],
    },
]
for _scenario in GOOGLEYNESS:
    _scenario["labels"] = BQ_LABELS

SCENARIOS += GOOGLEYNESS

HYPO_LABELS = {
    "minutes": 3,
    "clarify": "Ask before you answer (it's stated loosely on purpose)",
    "requirements": "What they're listening for",
    "design": "A model answer (say it in your own words, with your own story)",
    "tradeoffs": "Red flags",
    "placeholder": "Your answer: clarify, go to the person first, options, follow-up, when you'd escalate, then \"I actually did something like this when...\" (saved in this browser)",
}

REPORTED = "Reported by candidates"
GUIDES = "Common in prep guides; same theme as reported questions"

HYPOTHETICALS = [
    {
        "id": "h-missed-deadlines",
        "title": "A teammate keeps missing deadlines",
        "source": REPORTED + " (2026 L4 notes; also in prep guides)",
        "brief": "Your teammate keeps missing deadlines, and it's starting to block your work. What do you do?",
        "clarify": [
            "Is this new for them, or has it always been like this?",
            "Do they know their delay is blocking me? Have I said so?",
            "Are the deadlines ones they set themselves, or were they handed to them?",
            "How close is the deadline the team has committed to someone else?",
        ],
        "requirements": """
- You **go to the person first**, privately, and you're **curious before judging**: there may be a reason (overloaded, unclear task, something personal).
- You protect the **shared goal** (the project) without making it a blame story.
- You **escalate only after** talking to them, and you tell them before you do.
""",
        "design": """
\"First I'd make sure it's really a pattern and not a one-off, and that I'm not missing context, for example that they were pulled onto something else.

Then I'd talk to them one-on-one, not in stand-up. I'd start with a question, not a verdict: 'I noticed the API work slipped the last two sprints, and my piece depends on it. Is something getting in the way?' Often it's unclear requirements, too many parallel asks, or something personal.

Depending on what I hear, I'd offer something concrete: split the task so I can start on a stub of their interface, pair on the hard part, or agree on smaller milestones so we see slippage early. I'd also unblock myself in the meantime, for example by mocking their service.

If it keeps happening after that, I'd tell them I think we should involve our manager, framed as getting them support or rebalancing the load, not as a complaint. Then I'd raise it with the manager with facts: dates, impact, what we've tried.

I actually did something close to this when [your story: a dependency that kept slipping, what you asked, what you changed, the result with a number].\"
""",
        "tradeoffs": [
            "Going straight to the manager.",
            "Quietly doing their work for them (it hides the problem and burns you out).",
            "Assuming they're lazy before asking.",
            "Calling them out in a group setting.",
        ],
    },
    {
        "id": "h-disagree-lead-design",
        "title": "You disagree with your lead's design",
        "source": REPORTED + " (2026 L4 notes; disagreement is the most reported theme)",
        "brief": "Your tech lead proposes a design you think is wrong. What do you do?",
        "clarify": [
            "Wrong how: will it fail (correctness, scale, security), or is it just not how I'd do it?",
            "Has it been decided already, or is it still a proposal?",
            "How expensive is it to change later if we're wrong?",
            "Do I have data, or just a hunch?",
        ],
        "requirements": """
- You first try to **understand their reasoning**: they may know constraints you don't.
- You disagree **with evidence and options**, privately first, then in the open design review.
- You **disagree and commit** once it's decided, and you escalate only real risks (safety, security, data loss).
""",
        "design": """
\"I'd start by asking my lead to walk me through the reasoning, because there might be a constraint I don't know about: a deadline, a dependency, a past incident.

If I still think there's a problem, I'd separate taste from risk. If it's taste, I'd mention it and let it go. If it's a real risk, I'd bring evidence: a quick benchmark, a failure scenario, or a comparison table of both options with costs. I'd share it with them one-on-one first, so it doesn't feel like an ambush, and suggest we put both options in the design doc for the review.

If the team still picks their design, I commit to it fully. I'd ask that we add a check that would tell us early if my concern was right, like a load test or an alert. The only case where I'd go above them is if it's a safety, security or data-loss issue, and I'd tell them first that I'm doing it.

Something like this happened when [your story: the decision, what data you brought, what was decided, how it turned out].\"
""",
        "tradeoffs": [
            "\"I'd just do it my way.\"",
            "Silently going along, then saying \"I told you so\" later.",
            "Escalating a matter of taste.",
            "Arguing from opinion with no data or alternatives.",
        ],
    },
    {
        "id": "h-wont-collaborate",
        "title": "A teammate won't collaborate",
        "source": REPORTED + " (new-grad and early-career reports: \"what would you do if a teammate was not collaborating\")",
        "brief": "You're paired with someone on a project, and they refuse to collaborate: they work alone, ignore your messages and don't share their plans. What would you do?",
        "clarify": [
            "Is this about me specifically, or how they work with everyone?",
            "Is the split of work clear? Do they know what I need from them?",
            "Are they new, remote or in another time zone?",
        ],
        "requirements": """
- Empathy and curiosity: you look for the **reason** before deciding it's attitude.
- You make collaboration **easy** for them (clear interfaces, fewer meetings, written plans).
- You keep the project moving and escalate as a last step.
""",
        "design": """
\"I'd ask for a short one-on-one and ask how they like to work. Some people want long focused blocks and find constant pings disruptive. Some are new and unsure. Some think the work is already clearly split.

Then I'd propose a light structure that suits them: write the plan and the interfaces between our parts down once, agree on one short sync a week or async updates, and split ownership so each of us has a clear piece. If they were ignoring messages because they're overloaded, I'd raise the load with our manager together with them.

If nothing changes and it puts the project at risk, I'd tell them I'm going to ask our manager to help clarify ownership, and then do that, sticking to facts about the project.

I had a version of this when [your story].\"
""",
        "tradeoffs": [
            "Labelling them \"difficult\" in the answer.",
            "Working around them silently until the deadline.",
            "Escalating before ever talking to them.",
        ],
    },
    {
        "id": "h-credit",
        "title": "Someone takes more credit than they earned",
        "source": REPORTED + " (early-career reports: a four-person project where one person claimed more credit)",
        "brief": "On a four-person project, one teammate presents the work to leadership as mostly theirs. What do you do?",
        "clarify": [
            "Was it deliberate, or did they just say \"I\" out of habit, or was it a short summary?",
            "Does it affect anyone's review or promotion, or is it a one-off demo?",
            "How do the other two teammates feel?",
        ],
        "requirements": """
- Calm and **fair**, not territorial: the team's success matters more than your name on a slide.
- Direct, **private** conversation; visible credit fixed through normal channels (docs, demos, launch notes).
""",
        "design": """
\"First I'd check my own reaction: maybe it was a quick summary and they meant the team. I'd talk to them privately and say it neutrally: 'In the review it sounded like the pipeline was mostly your work. Was that intentional? It matters for the three of us, especially with reviews coming up.'

Usually that fixes it, and they'll correct it in the next update. Going forward, I'd make contributions visible by default: a design doc with owners per section, launch notes that name everyone, and demos where each person presents their part. That helps everybody, not just me.

If it kept happening and started affecting performance reviews, I'd raise it with our manager, focused on making sure everyone's work is recognised, not on punishing anyone.

[Your story: a time you made someone else's work visible, or fixed attribution.]\"
""",
        "tradeoffs": [
            "Confronting them in front of leadership.",
            "Making it about your own recognition only.",
            "Doing nothing and staying resentful.",
        ],
    },
    {
        "id": "h-unhappy-with-your-work",
        "title": "A teammate isn't satisfied with your work",
        "source": REPORTED + " (LeetCode L4 report: a teammate not satisfied with your work)",
        "brief": "A senior teammate tells you they're not happy with the quality of your recent code. How do you respond?",
        "clarify": [
            "What specifically: correctness, readability, tests, missing edge cases, speed?",
            "Is this one change, or a pattern they've seen?",
            "What does \"good\" look like to them? Is there a team standard I'm missing?",
        ],
        "requirements": """
- You take feedback **without getting defensive**, you ask for specifics, and you act on it.
- **Intellectual humility**, plus a concrete change and a follow-up.
""",
        "design": """
\"I'd thank them, because it's easier to say nothing, and ask for specific examples so I understand exactly what they mean.

If I agree, I'd fix the examples they mentioned and change how I work: for example, adding a self-review checklist, writing tests first for tricky logic, or asking them to review my next design before I write the code. A few weeks later I'd ask them whether they've seen a difference.

If I partly disagree, say they want a different style, I'd ask whether there's a team standard, and if not, suggest we agree on one so it's not a matter of personal taste.

I got feedback like this when [your story: the feedback, what you changed, the evidence it improved].\"
""",
        "tradeoffs": [
            "Defending the code line by line.",
            "Agreeing politely and changing nothing.",
            "No follow-up to check that it got better.",
        ],
    },
    {
        "id": "h-unknown-problem",
        "title": "A problem nobody on the team knows",
        "source": REPORTED + " (listed by prep guides that compile reports: \"a new problem no one is familiar with\")",
        "brief": "You're handed a problem that nobody on your team has dealt with before, with a deadline. How do you approach it?",
        "clarify": [
            "What does success look like, and who decides?",
            "Is the deadline fixed, and what's the cost of missing it?",
            "Who outside the team might have solved something similar?",
        ],
        "requirements": """
- **Comfort with ambiguity** and **bias to action**: you break it down and start learning fast.
- You know when to ask for help, and you keep stakeholders informed.
""",
        "design": """
\"I'd start by pinning down the goal and how we'll know we're done, in writing, with whoever asked for it.

Then I'd spend a short, time-boxed burst learning: internal docs, design docs from other teams, and asking around. At a company this size, someone has usually solved something close. I'd build the smallest prototype that tests the riskiest assumption first.

I'd share a short plan with options and risks after the first few days, so nobody is surprised later, and give updates on a fixed rhythm. If the deadline looks at risk, I'd say so early, with a smaller scope that could still ship.

When [your story: unfamiliar domain or tech, how you ramped up, what shipped].\"
""",
        "tradeoffs": [
            "Waiting for someone to give you a full spec.",
            "Disappearing for two weeks to \"research\".",
            "Never asking for help.",
        ],
    },
    {
        "id": "h-conflicting-priorities",
        "title": "Two stakeholders want different things",
        "source": GUIDES + " (conflicting priorities)",
        "brief": "Two senior stakeholders each tell you their request is the top priority, and you can't do both this quarter. What do you do?",
        "clarify": [
            "What does each request achieve, for whom, and by when?",
            "Do they know about each other's request?",
            "Who owns the team's priorities, my manager or a PM?",
        ],
        "requirements": """
- You make the trade-off **visible** instead of silently choosing or trying to do both badly.
- You bring **data** and a recommendation, and let the right owner decide.
""",
        "design": """
\"I wouldn't pick a winner myself, and I wouldn't try to do both badly. I'd write down both requests side by side: impact, users affected, deadline, effort, and what slips if we do each one first. Often there's a partial option, like a smaller version of one that unblocks them for now.

Then I'd take that to whoever owns our priorities, my manager or the PM, with a recommendation, and ideally get both stakeholders in one conversation so they hear the trade-off from each other rather than through me. Once it's decided, I'd tell the stakeholder whose request waits, with a date.

[Your story: competing requests and how the decision got made.]\"
""",
        "tradeoffs": [
            "Saying yes to both.",
            "Deciding by who's more senior or louder.",
            "Letting one request slip without telling them.",
        ],
    },
    {
        "id": "h-bug-before-launch",
        "title": "A serious bug right before launch",
        "source": GUIDES + " (doing the right thing under pressure)",
        "brief": "The day before a big launch, you find a bug that could corrupt some users' data in a rare case. Your manager really wants to launch on time. What do you do?",
        "clarify": [
            "How rare, and how bad: can the data be recovered?",
            "Can we detect it if it happens?",
            "Can we fix it quickly, or turn the affected path off?",
        ],
        "requirements": """
- **Users first** and **doing the right thing**: you don't hide it.
- You come with **options**, not just a problem, and the decision is made with full information.
""",
        "design": """
\"I'd tell my manager right away, the same day, with what I know: how to reproduce it, how many users could be affected, and whether the damage can be undone.

I'd come with options: a quick fix plus a targeted test if it's small; launching with the affected feature behind a flag or limited to a group that can't hit the bug; or delaying by a day or two. I'd give my recommendation. For data corruption, I'd push for not exposing users to it, but the decision belongs to the launch owner, and they need the full picture to make it.

Afterwards, I'd add the missing test and look at why it wasn't caught earlier.

[Your story: a time you raised a problem at an inconvenient moment.]\"
""",
        "tradeoffs": [
            "Staying quiet to protect the date.",
            "Bringing the problem with no options.",
            "Fixing it alone, unreviewed, the night before.",
        ],
    },
    {
        "id": "h-new-teammate",
        "title": "A new teammate is struggling",
        "source": GUIDES + " (mentoring and helping others)",
        "brief": "A new teammate keeps asking you questions, and it's slowing down your own work. They seem to be struggling. What do you do?",
        "clarify": [
            "What kinds of questions: about the codebase, the tools, or the problem itself?",
            "Do they have a formal mentor or an onboarding plan?",
            "How much slack do I have this sprint?",
        ],
        "requirements": """
- You **help generously** while protecting your own focus in a structured way.
- You help them get **self-sufficient**, not dependent on you.
""",
        "design": """
\"Their questions mean they want to do well, so I'd help. I'd also make it sustainable: suggest a daily 20-minute slot where they bring a batch of questions, and point them to where answers live as we go, so next time they can find them.

I'd turn the most common questions into a short onboarding doc, which helps the next new person too, and give them a small, well-scoped task they can own end to end. If they're still struggling after a few weeks, I'd mention it to our manager so they get proper support, framed as helping them.

[Your story: someone you helped ramp up, and the result.]\"
""",
        "tradeoffs": [
            "Brushing them off.",
            "Doing their tasks for them.",
            "Complaining to the manager before helping.",
        ],
    },
    {
        "id": "h-you-will-miss-deadline",
        "title": "You're going to miss your own deadline",
        "source": GUIDES + " (missed or shifting deadlines)",
        "brief": "Halfway through, you realise you won't finish your part by the date you committed to. What do you do?",
        "clarify": [
            "How far off: days or weeks?",
            "Who depends on the date, and how hard is it?",
            "What's causing it: scope growth, an underestimate, or a blocker?",
        ],
        "requirements": """
- **Ownership** and **early, honest communication**, with options.
- You learn from it: you change how you estimate.
""",
        "design": """
\"As soon as I'm confident it'll slip, I tell the people who depend on it. Early bad news is useful; late bad news is a surprise.

I'd bring a new realistic date and options: what can ship on the original date if we cut scope, what needs help from someone else, and what it costs to keep the full scope. Then I'd agree on the plan with my manager and the people affected.

Afterwards, I'd look at why my estimate was off and adjust, for example by breaking work into smaller pieces with their own check-ins, or adding a buffer for integration.

[Your story: a slip you flagged early, and how it turned out.]\"
""",
        "tradeoffs": [
            "Working nights silently and hoping.",
            "Telling people on the day of the deadline.",
            "Blaming others for the slip.",
        ],
    },
    {
        "id": "h-excluded-in-meeting",
        "title": "A colleague is talked over in meetings",
        "source": GUIDES + " (inclusion and valuing others' views)",
        "brief": "In design meetings, one quieter colleague keeps getting talked over and their ideas ignored. What would you do?",
        "clarify": [
            "Does it happen to them in particular, or to several people?",
            "Who usually runs these meetings?",
        ],
        "requirements": """
- You notice and act on **inclusion**: everyone's ideas get heard.
- You act in the moment, in small ways, and you also check in with the person privately.
""",
        "design": """
\"In the meeting, I'd make space without making a scene: 'I think Priya was about to make a point on caching. Priya?', or credit their idea when it comes back up: 'That builds on what Priya suggested.'

Afterwards, I'd check in with them privately: ask how they feel about the meetings and whether they'd like support. Some people prefer to write their ideas down first, so I'd suggest sharing an agenda or doc before design meetings so everyone can comment. If the pattern continues, I'd mention it to whoever runs the meeting, as a suggestion for how we run reviews.

[Your story, if you have one: a time you amplified someone's idea or changed how a meeting worked.]\"
""",
        "tradeoffs": [
            "\"It's not my business.\"",
            "Embarrassing the person who interrupts in front of everyone.",
            "Speaking for the colleague without asking what they want.",
        ],
    },
    {
        "id": "h-team-picks-other-option",
        "title": "The team picks the option you argued against",
        "source": GUIDES + " (disagree and commit)",
        "brief": "After a long debate, the team goes with the approach you argued against, and you're asked to build it. How do you handle it?",
        "clarify": [
            "Was my concern heard and recorded?",
            "Is there a point where we could still change course cheaply?",
        ],
        "requirements": """
- You **commit fully** to a decision you didn't want; no passive resistance.
- You agree on a **signal** that would tell the team early if the concern turns out to be real.
""",
        "design": """
\"Once the decision is made, it's my project too, and I'll build it as well as I would my own idea. I'd make sure my concern is written down in the design doc with a concrete signal, like 'if p99 goes above 300 ms at 2x load, revisit', and then build it properly, including the monitoring for that signal.

If the signal fires, I'd bring it back with data, not with 'I told you so'. If it doesn't, I've learned something about my own judgement.

[Your story: a decision you disagreed with, and how you supported it.]\"
""",
        "tradeoffs": [
            "Building it half-heartedly.",
            "Re-opening the debate in every meeting.",
            "\"I'd escalate until they agree.\"",
        ],
    },
]
for _scenario in HYPOTHETICALS:
    _scenario["labels"] = HYPO_LABELS
    _scenario["level"] = "Googleyness: hypothetical"

SCENARIOS += HYPOTHETICALS
