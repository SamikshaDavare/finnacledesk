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

1. when the user interacts with the user interface (frontend), the request is processed and sent to the backend via the API calls. the llm integration allows us to ask questions to gemini (via gemini api), receive answers and also keep account of the tokens used. the agent that is built using langgraph decides which tools to call and manages the working. it is based on the ReAct framework. we added automated evaluations using recorded gemini responses in replay mode and github actions ci to verify every code change and keep the system consistent.
2. the AI's correctness is determined by the knowledge base provided to it. it runs on its training data which may or may not be correct. the rule base is checked to validate the answers or reach a conclusion based on them.the found_rule_ids() function verifies whether a given rule exists and evaluates the question accordingly. we also run module 6 evals to ensure the agent replies are consistent and accurate.
3. The agent is not allowed to accept malicious data from the user or modify database without authorization. it does not accept prompt injections, sensitive data like API keys and personal information which may tamper the existing data. for eg: if a person claims to be a manager and requests for some private credentials of the company, this is not complied with and the agent replies so. a guard checks for references to other employee ids and refuses unwanted requests before any ai call or tool execution. the agent is not allowed to approve or reject claims on its own. only the manager can decide through hmac signed and verified links, with the first decision enforced by a guarded sql update.
4. when the model's API fails or limits the user, we initially display an error. A few tries are provided with exponential backoff to ensure enough tries before withdrawal. 
5. while training, primitive and important data is fed to the model. it develops its knowledge and rule base based on it. while using the model, malicious data (injecting) may be fed to it which should be avoided. user prompts, system instructions, tool results, tool descriptions are given. however api keys, passwords, unnecessary database, untrusted tool outputs given as inputs should not be given. this is important to maintain data security, reduce the token usage and api cost.
6. in the tool call module, we used hashing and indexing for better retrieval of preferred tools to be used by the mcp. arrays and lists are used to store the conversation history. tool requests can be stored by using queues. the system relies on a hash set for duplicate claim recognition. the system relies on hmac-sha256 and atomic sql updatess to prevent forged or altered links and ensure that only the first approval or rejection is recorded.
7. the cost and speed of one answer depends on the tokens process and model pricing, latency. the agent needs to make 2-3 ai calls at times to select tools, execute them and then generate the response. the eval report measures the cost and response time of the agent's request processing where it performs tool calls and execution.
8.finnacleDesk was built across six modules, starting with the basic chat interface and backend logic. ai agents, tools, safety checks and evaluations were added module by module. kiro's guide workflow was tested each stage and used git tags to track progress.
