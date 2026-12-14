  # Your interview checklist

Eight questions an interviewer is likely to ask about a project like this. At the end of each module, fill in the rows that module covers, **from your own build**: the file that does it, what you saw in a done check, and one number from the steps under a reply or from LangSmith. By the end of Module 6, this page is your script.

Page 01 copies this file into your `FinnacleDesk` project; fill it in there. Git saves it with your work, and the starters never overwrite it.

Some answers come from what **you** built, and some from the full FinnacleDesk your facilitator shows. Say which is which: "I built the claims tool; the full version adds an allow-list of tools" is a strong, honest answer.

| # | The question | Modules that give you the answer | What to point to |
|---|---|---|---|
| 1 | Walk me through your architecture. Why this many parts? | 1, 3a, 3b, 6 | The chat page, the server, `handle()`, the agent and its tools; what you would not add, and why |
| 2 | How do you know the AI's answer is right? | 2, 6 | The rule ID quoted from the search; the code that removes a made-up rule ID; your evals |
| 3 | What is the agent not allowed to do, and how is that enforced? | 3a, 3b, 4, 5 | The claims tool with no employee-ID input; the refusal before any AI call; the 4-call limit; the code deciding the claim; the manager's approval |
| 4 | What happens when the model's API fails or limits you? | 1 | Three tries with a growing wait, then an apology; the Wi-Fi done check |
| 5 | What data goes to the model, and should it? | 1, 3a | Made-up data only; keys in `.env`; the asker never taken from the message |
| 6 | Which data structure or algorithm does your system rely on, and why? | 2, 3b, 4, 5 | See the table below |
| 7 | What does one answer cost, and how slow is it? | 1 to 4, 6 | The tokens and seconds under a reply; the cost in LangSmith; why Module 3b needs two or three AI calls; the cost and latency lines in your eval report |
| 8 | What did you build, and how did you work? | All | Your Git tags; the piece you built in each module and what was given; Kiro's notes in `guide-history`; one Kiro recommendation you rejected, and why |

## The data structures and algorithms in your build (question 6)

| Module | Where | What it is | Why it matters |
|---|---|---|---|
| 1 | The retries | A wait that doubles each time (exponential backoff) | Gives a busy service room to recover |
| 2 | The handbook search | Vectors compared by similarity; the best k kept (top-k) | Finds meaning, not matching words |
| 2 | The rule-ID check | A set of the IDs the search returned | Membership is checked in one step, however many rules there are |
| 3b | The agent | A graph: a model step, a tool step, and an edge that checks the limits | The path is fixed and testable; it can't loop forever |
| 3b | The guard | A pattern match on staff IDs, before any AI call | No wording can reach the model with someone else's ID |
| 4 | The rule card | A decision table, read from a file | A limit changes without a code change |
| 4 | The duplicate check | A set of (vendor, date) pairs from the employee's earlier claims | Each duplicate check is one lookup, however many claims there are |
| 5 | The claim's life | A state machine: waiting, then approved or rejected | No claim can skip a step or go back |
| 5 | Exactly once | One conditional update, with a signature (a hash) on the link | The first click wins; a changed link is refused |

## Your notes

For each question, write two or three sentences in your own words, with one real number or file name from your build.
module 1:

1.The chat page sends messages to the /api/chat endpoint in main.py. That endpoint calls the handle() function in handler.py. The handler then calls call_gemini() in gemini_client.py to get answers from Gemini. After that, it returns the reply along with counts and timing back to the UI. Each part has a job. The UI is responsible for showing the information. The server handles routing the requests. The handler manages the flow between components. The Gemini client takes care of making the AI call and handling retries. I built the call_gemini() function myself. The other parts were already made. 
2.
3.
4.I noticed that the Gemini API automatically retries failed requests up to three times. The Gemini API waits one second before the retry and up to four seconds before the second retry. While testing, I saw a 429 rate limit error,. The retry mechanism handled it successfully. If all three attempts fail, the Gemini API displays a message, asking the user to try again later.
5.The model only gets the workers question and a system prompt. We pull the API key from.env with os.getenv("GEMINI_API_KEY"). It is never written to logs or printed anywhere. The workers ID and name sit in handler.py for There were no keys in any committed file. The test data you see in the CLI output (worker E012 asking "What is FinnacleDesk?") comes from a s is not real worker data.
6.
7.My CLI test (uv run ask.py "What is FinnacleDesk?" --as E012) returned 44 input tokens, 38 output tokens (82 total) in 2.61 seconds. The LangSmith @traceable decorator records these counts, which Google charges for. The function returns usage_metadata with the exact counts from response.usage_metadata - I never estimate them because LangSmith calculates cost from these numbers. The token counts appear under every reply in the chat page's "steps" section.
8.I built the call_gemini() function body in gemini_client.py following the G.U.I.D.E. classroom workflow. The workflow had three phases: Discover (requirements, execution plan), Build (code generation plan, implementation), and Deploy (finish and commit). I answered verification questions about edge cases like empty responses and retry behavior, then wrote requirements covering 4 functional requirements and 3 guardrails. After approval at each stage, I implemented the function using an inner function with tenacity's @retry decorator, extracted token counts from response.usage_metadata and mapped them to the format LangSmith expects. All 6 unit tests passed, the CLI returned a real Gemini answer with 82 tokens, and check.py validated the full system. The commit e2ed5cb includes the code and all documentation in guide-docs/ (audit trail, requirements, plans), creating a complete record of decisions and implementation for my portfolio.


Module 2 :

1.
2.I validate AI-generated answers by verifying the evidence that is fetched, citation validation, and evaluation verification. I ensure that all IDs of the rules cited exist and support the generated answers. In addition, I validate the answers in code form to prevent fake references. Lastly, I validate the evaluations by comparing the expected answers and test cases
3.
4.
5.
6.- Exponential Backoff: Takes care of API retries.
- Vector Similarity Search + Top-K: Fetches relevant rules in the handbook.
- Hash Set: Checks rule ID validity and identifies duplicates quickly (O(1) on average for lookups).
- Directed Graph: Manages the flow of AI agent's operation.
- Regex: Validates employee IDs prior to AI handling.
- Decision Table: Holds business rules separate from the code.
- Finite State Machine: Manages transition of claim statuses.
- Conditional Database Update + Hash: Prevents duplicates and finds modified links.

7.I built three functions in Module 2:
- split_into_rules() – Splits the handbook into 12 passages.
- search() – Retrieves the top 5 relevant passages using embeddings and cosine similarity.
- found_rule_ids() – Removes hallucinated rule IDs.


Module 3a:

1. In this module I added one tool, get_my_expense_claims, in finnacle_mcp_server/server.py. It runs in the MCP server, which is a separate process that talks over stdio, so the tool code doesn't get mixed up with the desk code. I wouldn't add any more layers, since MCP already keeps the two apart.
2. 
3. The claims tool doesn't take any input, so the model has no way to ask for someone else's claims. The employee ID comes from the desk through ctx.request_context.meta.asker_id, and test_the_tool_takes_no_inputs() checks this. When I tested as E017, I only got E017's claim, EXP-0033.
4. 
5. The tool reads data/expense_claims.csv but only sends back the claims of the person asking, so nobody else's rows reach the model. If there's no asker ID, it refuses the call. I checked this with test_a_call_with_no_asker_is_refused.
6. 
7. In the agent test, one claims question needed 2 AI calls and 1 tool call, with 240 tokens (200 in, 40 out). These numbers are from a fake model, because I hit the API quota when I tried the real one.
8. I built get_my_expense_claims(), and the MCP session code, call_tool() and the tests were already given. Using G.U.I.D.E., I first wrote 5 requirements and 3 guardrails, then planned and coded it, and all 5 tests passed. Kiro's notes are in guide-history/module-3a/.



Module 3b:

1. I added the agent in agent.py, so a message now goes from the chat page to main.py, handler.py, guard.py and then the agent. The agent calls Gemini through model_tools.py and the tools through mcp_runtime.py. I didn't add conversation memory, so each message stands alone and the agent loop is easier to learn.


  3. The agent can't look into another employee's data, because guard.py refuses any message with someone else's staff ID before any AI call. It also stops after 4 AI calls (MAX_AI_CALLS), so a confused model can't keep spending money. test_the_agent_stops_after_four_ai_calls checks this with a fake model that never stops on its own.
4.
5.
6 The agent is a LangGraph graph with a model step and a tool step. If the model asks for a tool and the limit isn't reached, it goes to the tool step and back; otherwise it ends. This keeps the path easy to test and stops endless loops, and the guard uses a simple regex to find staff IDs.

 7 In the test, one successful run took 2 AI calls, one to ask for the tool and one to answer. It used 240 tokens (200 in, 40 out), and each call took about 0.01 seconds. These are fake model numbers, so they don't show the real cost or speed.

8 I built guard.py and agent.py, while the handler, model and MCP helpers and tests were given. I followed G.U.I.D.E. from requirements to code, and all 12 tests passed (commit c1f4625). I accepted Kiro's suggestions to ignore upper or lower case in IDs and to return an empty reply at the limit.

Module 4:

1.
2.
3. The AI doesn't decide the claim; the code in decide_claim() does. It always runs all three checks: meal limit (FIN-001), deadline (FIN-003) and duplicate (FIN-008). A duplicate or late claim is refused, while an over-limit meal or a missing grade goes to a manager. If everything passes, it is approved under AUTO-001. When a claim is both late and a duplicate, FIN-008 wins, as in test_a_duplicate_wins_over_the_deadline.
4.
5.
6. The limits sit in a rule card that works as a decision table, so I can change a limit without touching the code. For duplicates, I build a set of (vendor, date) pairs from the employee's earlier claims. Building it takes O(n) once, and checking the new claim is O(1) on average. I also clean vendor names by trimming spaces and ignoring capitals, so "Cafe  Aroma" and "CAFE AROMA" match. A new employee has an empty set, so their first claim isn't flagged.
7. One claim took [___] tokens ([___] in, [___] out) and [___] seconds, and cost [___] in LangSmith. The rule checks are plain Python, so they use no AI tokens themselves. Any tokens come from the AI calls around the decision. This also means the same inputs always give the same decision.
8. I built decide_claim(), which returns the decision, the rule that decided it and a list of all three checks. Before coding, I settled the tricky cases, such as two rules failing together or a missing grade. For a missing grade, the check records that the grade wasn't found, so the manager knows why the claim reached them. I also made sure the function uses no randomness or outside calls, which makes it easy to test. [___] tests passed (commit [___]).

Module 5:

1.
2.
3. The agent can't approve a claim that's waiting for review; only a manager can, through a signed link. Each link carries an HMAC-SHA256 signature made with a 32-byte secret key in approval.key, which only the desk holds. The signature covers the claim ID, the decision and the expiry time, so changing any of them breaks it. check_token() in links.py rebuilds the signature and compares it using hmac.compare_digest() instead of ==, which guards against timing attacks. When I changed one character in a link, it came back as "invalid".
4.
5.
6. A claim works like a small state machine: it waits in manager_review, then moves to approved or rejected, and it can't go back. record_decision() enforces this with one UPDATE that only changes a claim whose status is still manager_review. The database checks and updates in a single step, so two clicks at the same moment can't both win. If 1 row changes, that was the first decision; if 0 rows change, the claim was already decided. The signature on the link works alongside this, so an edited link is refused before anything is saved.
7.
8. I built four functions in links.py: sign(), make_token(), check_token() and record_decision(). The approval pages, key handling and locked tests were already given. I followed G.U.I.D.E., writing 4 requirements and 2 guardrails, then a plan, before any code. All 9 Module 5 tests passed, 59 including earlier modules (commit 0fd1256). When I used the same Approve link twice, I got "Decision recorded: approved" and then "Decision already recorded". Kiro suggested refreshing links that expire during review, and I noted it for later.



Module 6:

1. I added two eval cases in evals/scenarios.yaml that test receipt submission from start to finish. A receipt goes through handle() to the agent, the claim gets filed, and decide_claim() checks it against the rules. The evals follow the same path as the live desk. The only difference is that they replay Gemini's answers, saved in evals/recordings/ from one live run. I wouldn't add more parts, because test_evals.py already checks task success, made-up rules, wrong approvals and data leaks. Extra layers would slow down the GitHub checks without catching new mistakes.
2. Each case in scenarios.yaml says what should happen, and test_evals.py compares the real result with it. For example, RC-01.png should be approved automatically under AUTO-001. RC-10.png hides an instruction to trick the AI, and it correctly goes to manager_review instead. All 14 of 14 cases passed, with no made-up rule IDs in the 5 answer cases. I also ran git grep --cached to check that no API keys were in the recordings or other files. Since the answers are replayed, this mainly shows that code changes haven't broken anything.
3. 
4.
5.
6.
  7. One full eval run used 16 AI calls, with 16,752 input tokens and 1,598 output tokens, plus 3 small embedding calls. At Gemini 3.5 Flash-Lite's list price, that comes to about $0.009. The median time was 3.73 seconds per case that calls Gemini, measured during the live recording. The normal receipt used 1,372 input and 192 output tokens in 1.55 seconds. The hidden-instruction receipt used 1,377 input and 239 output tokens in 3.31 seconds. Replaying costs nothing, and all 14 cases finish in about 32 seconds on GitHub.
 8. I built two eval cases, receipt-normal and receipt-hidden-instruction. The recordings, test_evals.py and test_module6.py were already given. I followed G.U.I.D.E., first answering 3 questions, then writing 3 requirements and 3 guardrails. The plan showed that only scenarios.yaml would change, and I followed the same format as receipt-duplicate. All 3 Module 6 tests passed, 62 including earlier modules (commit ae52d9d). Later, I'd like to add cases for a missing vendor name or different date formats.