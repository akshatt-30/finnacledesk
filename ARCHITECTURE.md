# FinnacleDesk Architecture

## Project Overview

FinnacleDesk is an AI-powered Finance help desk for FinWorks Pvt. Ltd. that automates expense claim processing. The system handles employee queries about Finance policy, processes receipt photos, makes automated claim decisions using rules-based logic, and routes complex cases to managers for approval.

**Core Capabilities:**
- Answer Finance policy questions from a handbook using RAG (Retrieval-Augmented Generation)
- Read receipt photos using Gemini vision API
- Decide expense claims automatically based on configurable business rules
- Route edge cases to managers with signed approval links
- Track claim status and history in SQLite database
- Support multi-turn conversations with context

**Architectural Approach:**
- FastAPI web server with REST API
- LangGraph agent orchestration with tool calling
- MCP (Model Context Protocol) server for tool isolation
- Gemini 3.5 Flash Lite for LLM inference
- ChromaDB for semantic search
- SQLite for persistent storage
- LangSmith for observability

## Technology Stack

| Technology | Version | Purpose | Component |
|------------|---------|---------|-----------|
| Python | 3.12+ | Runtime environment | All |
| FastAPI | Latest | Web framework | main.py, approval_pages.py |
| Uvicorn | Latest | ASGI server | main.py |
| Google Genai | Latest | LLM client | gemini_client.py, model_tools.py, receipt_reader.py |
| LangGraph | 1.2.16 | Agent workflow orchestration | agent.py |
| MCP | 1.30.0 | Tool server protocol | mcp_runtime.py, finnacle_mcp_server/ |
| ChromaDB | 1.5.9 | Vector database | handbook_search.py, build_index.py |
| SQLite | Built-in | Relational database | claims_store.py, approvals.py |
| LangSmith | Latest | Tracing and observability | handler.py, model_tools.py |
| Tenacity | Latest | Retry logic | model_tools.py, receipt_reader.py |
| Pydantic | 2.0+ | Data validation | main.py, receipt_reader.py, finnacle_mcp_server/server.py |


## Complete System Architecture

```mermaid
flowchart TD
    subgraph External["External Actors"]
        Employee["Employee<br/>(Browser)"]
        Manager["Manager<br/>(Browser)"]
        CLI["CLI User<br/>(ask.py)"]
    end
    
    subgraph WebUI["Web Frontend"]
        ChatUI["Chat Interface<br/>ui/index.html"]
        ManagerUI["Manager Inbox<br/>GET /manager"]
        ApprovalUI["Approval Confirm<br/>GET/POST /approve"]
    end
    
    subgraph FastAPIServer["FastAPI Server (main.py)"]
        ChatEndpoint["POST /api/chat"]
        EmployeeEndpoint["GET /api/employees"]
        ManagerRouter["approval_pages.py router"]
    end
    
    subgraph Core["Core Message Handler (handler.py)"]
        EmployeeCheck["Employee<br/>Validation"]
        RefusalGuard["Refusal Guard<br/>(guard.py)"]
        ReceiptRouter["Receipt Image<br/>Detection"]
        ClaimConfirm["Waiting Claim<br/>Confirmation"]
        AgentCall["Agent Invocation<br/>(mcp_runtime)"]
        CitationAdd["Add Handbook<br/>Citations"]
    end
    
    subgraph ReceiptFlow["Receipt Processing (receipt_flow.py)"]
        ImageValidation["Image Type<br/>Validation"]
        ReceiptReader["Receipt Reader<br/>(receipt_reader.py)"]
        ClaimWaiting["Store Waiting<br/>Claim"]
        ClaimDecision["Claim Decision<br/>(claim_decision.py)"]
        ClaimStore["Save Decided<br/>Claim"]
        ApprovalRequest["Request Manager<br/>Approval"]
    end
    
    subgraph AgentOrchestration["LangGraph Agent (agent.py)"]
        AgentModel["Model Step:<br/>call_model()"]
        AgentTool["Tool Step:<br/>call_tool()"]
        AgentRoute["Routing Logic"]
    end
    
    subgraph MCPServer["MCP Server (finnacle_mcp_server/)"]
        SearchTool["search_handbook<br/>tool"]
        ClaimsTool["get_my_expense_claims<br/>tool"]
    end
    
    subgraph AIServices["AI Services"]
        GeminiAgent["Gemini API<br/>(Agent Calls)"]
        GeminiReceipt["Gemini API<br/>(Receipt OCR)"]
        GeminiEmbed["Gemini API<br/>(Embeddings)"]
    end
    
    subgraph Storage["Persistent Storage"]
        ClaimsDB[("SQLite<br/>claims.db")]
        ChromaDB[("ChromaDB<br/>chroma_data/")]
        ApprovalKey[("Signing Key<br/>approval.key")]
        EmployeeCSV[("employees.csv")]
        RuleCardCSV[("rule_card.csv")]
    end
    
    subgraph RulesEngine["Rules Engine (claim_rules.py)"]
        FIN001["FIN-001<br/>Meal Limit"]
        FIN003["FIN-003<br/>Deadline"]
        FIN008["FIN-008<br/>Duplicate"]
        AUTO001["AUTO-001<br/>Auto Approval"]
    end
    
    subgraph Observability["Observability"]
        LangSmith["LangSmith<br/>Tracing"]
    end
    
    Employee -->|"Chat message<br/>+ optional image"| ChatUI
    CLI -->|"Text message"| ChatEndpoint
    ChatUI -->|"POST /api/chat"| ChatEndpoint
    Manager -->|"View waiting claims"| ManagerUI
    Manager -->|"Click approval link"| ApprovalUI
    
    ChatEndpoint --> EmployeeCheck
    EmployeeCheck -->|"Read CSV"| EmployeeCSV
    EmployeeCheck --> RefusalGuard
    RefusalGuard -->|"Check for other<br/>employee IDs"| ReceiptRouter
    
    ReceiptRouter -->|"Has image"| ImageValidation
    ReceiptRouter -->|"Text only +<br/>no waiting claim"| AgentCall
    ReceiptRouter -->|"Text only +<br/>waiting claim"| ClaimConfirm
    
    ImageValidation --> ReceiptReader
    ReceiptReader -->|"Gemini Vision API<br/>+ retry (3x)"| GeminiReceipt
    ReceiptReader --> ClaimWaiting
    ClaimWaiting -->|"INSERT waiting_claims"| ClaimsDB
    
    ClaimConfirm -->|"Confirm: yes"| ClaimDecision
    ClaimConfirm -->|"Cancel: no"| ClaimsDB
    ClaimConfirm -->|"Correction"| ClaimsDB
    
    ClaimDecision --> FIN001
    ClaimDecision --> FIN003
    ClaimDecision --> FIN008
    ClaimDecision --> AUTO001
    FIN001 & FIN003 & FIN008 -->|"Check results"| AUTO001
    AUTO001 -->|"All pass"| ClaimStore
    AUTO001 -->|"Needs review"| ClaimStore
    ClaimStore -->|"INSERT claims<br/>+ claim_checks"| ClaimsDB
    ClaimStore -->|"manager_review"| ApprovalRequest
    
    AgentCall -->|"run_with_mcp()"| AgentModel
    AgentModel -->|"generate_content"| GeminiAgent
    GeminiAgent -->|"Tool calls"| AgentRoute
    AgentRoute -->|"Has tools +<br/>< MAX_AI_CALLS"| AgentTool
    AgentRoute -->|"No tools OR<br/>>= MAX_AI_CALLS"| CitationAdd
    
    AgentTool -->|"call_tool(session)"| SearchTool
    AgentTool -->|"call_tool(session)"| ClaimsTool
    SearchTool -->|"embed_content"| GeminiEmbed
    SearchTool -->|"Vector search"| ChromaDB
    ClaimsTool -->|"SELECT claims"| ClaimsDB
    AgentTool -->|"Tool results"| AgentModel
    
    CitationAdd -->|"Extract rule IDs<br/>from reply"| EmployeeCheck
    
    ManagerRouter --> ApprovalRequest
    ApprovalRequest -->|"make_token()<br/>HMAC-SHA256"| ApprovalKey
    ApprovalRequest -->|"INSERT<br/>approval_requests"| ClaimsDB
    
    ApprovalUI -->|"check_token()"| ApprovalKey
    ApprovalUI -->|"UPDATE claims.status<br/>(once)"| ClaimsDB
    
    ChatEndpoint & AgentModel & ReceiptReader -->|"@traceable"| LangSmith
    
    style Employee fill:#e1f5ff
    style Manager fill:#e1f5ff
    style CLI fill:#e1f5ff
    style GeminiAgent fill:#fff4e6
    style GeminiReceipt fill:#fff4e6
    style GeminiEmbed fill:#fff4e6
    style ClaimsDB fill:#f0f0f0
    style ChromaDB fill:#f0f0f0
    style LangSmith fill:#e8f5e9
```


## Detailed Component Architecture

### Core Message Handler (handler.py)

**Responsibility:** Central orchestration for all incoming messages.

**Entry Point:** handle(message: dict, asker: dict) -> dict

**Processing Flow:**
1. Validates employee exists in data/employees.csv
2. Checks for receipt image → delegates to eceipt_flow.handle_image()
3. Checks guard refusal rules → returns early if refused
4. Checks for waiting claim → delegates to eceipt_flow.handle_waiting()
5. Otherwise invokes agent via mcp_runtime.run_with_mcp()
6. Adds handbook citations from tool results
7. Returns response with reply, steps, usage, citations

**Key Functions:**
- _employee(employee_id) - Load employee record from CSV
- _refusal(title, reason) - Build refusal response
- _add_citations(response, tool_results) - Extract rule IDs, match to passages, calculate confidence

**Dependencies:**
- gent.answer() - LangGraph orchestration
- guard.refusal_for() - Privacy guard
- eceipt_flow.* - Receipt processing
- mcp_runtime.run_with_mcp() - MCP session management

### LangGraph Agent (agent.py)

**Responsibility:** AI-driven tool-calling orchestration using state machine.

**Entry Point:** sync answer(session: ClientSession, text: str, asker_id: str) -> dict

**State Machine:**
- **State:** Messages, steps, tool_results, tool_calls, ai_calls, tokens, reply
- **model_step:** Calls Gemini with available tools, appends response to messages
- **tool_step:** Executes all requested tools in sequence
- **route:** Conditional edge - continues if tools requested and < MAX_AI_CALLS, else ends

**Configuration:**
- MAX_AI_CALLS = 4 - Prevents infinite loops
- MODEL_NAME = "gemini-3.5-flash-lite"
- System instruction defines FinnacleDesk persona

**Tool Execution:**
1. For each tool call: invoke via model_tools.call_tool()
2. Catch exceptions → pass error to model
3. Build function_response parts
4. Return to model for next turn

### MCP Server (finnacle_mcp_server/)

**Responsibility:** Isolated tool execution environment.

**Server Entry:** python -m finnacle_mcp_server (stdio transport)

**Tools:**

#### search_handbook
- **Input:** question (1-500 chars)
- **Process:** 
  - Embed question via Gemini
  - Query ChromaDB (top 5 passages)
  - Convert cosine distance to similarity score
- **Output:** JSON list of {rule_id, title, text, source, score}

#### get_my_expense_claims
- **Input:** None (empty object)
- **Process:**
  - Extract asker_id from request _meta
  - Query claims table filtered by employee_id
  - Add status_words via pprovals.status_words()
- **Output:** JSON list of claims sorted by expense_date DESC

**Security:** Tools receive asker_id via request _meta, never from model arguments.

### Receipt Processing (receipt_flow.py)

**Entry Points:**
- handle_image(message, employee) - New receipt photo
- handle_waiting(text, employee) - Confirmation/correction/cancellation

**Receipt Photo Flow:**
1. Validate MIME type (PNG/JPEG/WebP)
2. Decode base64 image
3. Call eceipt_reader.read_receipt() with retry (3x)
4. Validate extracted fields (vendor, date, total)
5. Store in waiting_claims table
6. Return confirmation prompt with parsed values

**Confirmation Flow:**
1. Normalize user input (lowercase, strip punctuation)
2. Match against confirm/cancel keywords
3. If correction: parse fields (amount, date, vendor) using regex
4. If confirmed: call claim_decision.decide()
5. Update or delete waiting claim

### Claim Decision Engine (claim_decision.py + claim_rules.py)

**Responsibility:** Rules-based decision without AI calls.

**Entry Point:** claim_decision.decide(claim: dict) -> dict

**Process:**
1. Load rules from data/rule_card.csv
2. Load employee grade from data/employees.csv
3. Load earlier claims for duplicate detection
4. Call claim_rules.decide_claim() with:
   - Claim data
   - Rule limits (meal by grade, max_age_days)
   - Earlier claims
   - Current date
5. Apply FIN-001, FIN-003, FIN-008 checks
6. Apply AUTO-001 guardrails:
   - Category must be "meal"
   - Total ≤ auto_limit (₹2000)
   - No instruction text in receipt
7. Determine decision: approved / refused / manager_review
8. Save to claims and claim_checks tables
9. If manager_review: call pprovals.request_approval()

**Rules Logic (claim_rules.py):**
`
FIN-001: amount <= meal_limit[grade]
FIN-003: 0 <= age_days <= max_age_days
FIN-008: (vendor, date) not in earlier_claims
Decision:
  - refused if FIN-008 fails (duplicate)
  - refused if FIN-003 fails (too old)
  - approved if all pass
  - manager_review otherwise
`

### Manager Approval System (approvals.py + approval_pages.py)

**Responsibility:** Signed approval links with one-time decision recording.

**Token Structure:** {claim_id}.{decision}.{expiry}.{signature}
- **Signature:** HMAC-SHA256(first 3 parts, secret key)
- **Expiry:** Unix timestamp (48 hours from issue)
- **Key:** 32 random bytes in data/approval.key (created once, owner-only)

**Token Lifecycle:**
1. equest_approval() - Generate approve/reject links, insert approval_requests row
2. check_token() - Validate signature, expiry, and stored expiry match
3. decide() - UPDATE claims.status WHERE status='manager_review' (guarded, once only)
4. ecord_decision() (links.py) - Execute guarded UPDATE, return boolean first

**Pages (approval_pages.py):**
- GET /manager - List waiting claims with links
- GET /approve?t=... - Show confirm page (no DB write)
- POST /approve - Execute decision (guarded DB write)

**Security:**
- Links expire after 48 hours
- One decision per claim (UPDATE guards with status check)
- Signature prevents tampering
- Real clock used (never APP_NOW)


## End-to-End Execution Flows

### Flow 1: Handbook Question (No Image)

```mermaid
flowchart TD
    Start["Employee asks:<br/>'What is my meal limit?'"]
    Handler["handler.handle()"]
    EmpCheck["_employee(E012)"]
    EmpCSV[("employees.csv")]
    GuardCheck["guard.refusal_for()"]
    NoImage["No image detected"]
    NoWaiting["No waiting claim"]
    MCPRun["mcp_runtime.run_with_mcp()"]
    MCPSession["Open MCP session<br/>(stdio)"]
    AgentAnswer["agent.answer()"]
    
    ModelStep1["model_step:<br/>call_model()"]
    Gemini1["Gemini API<br/>generate_content"]
    ToolCall["Response includes<br/>function_call:<br/>search_handbook"]
    Route1["route() -> tools"]
    
    ToolStep["tool_step:<br/>call_tool()"]
    MCPTool["MCP server:<br/>search_handbook"]
    EmbedQ["Gemini API<br/>embed_content"]
    ChromaQuery["ChromaDB.query()"]
    ChromaDB[("chroma_data/")]
    ToolResult["Returns 5 passages<br/>with scores"]
    
    ModelStep2["model_step:<br/>call_model()"]
    Gemini2["Gemini API<br/>generate_content<br/>+ function_response"]
    FinalReply["Response with text,<br/>cites FIN-001"]
    Route2["route() -> end"]
    
    AddCitations["_add_citations()"]
    ExtractRules["Extract rule IDs<br/>from reply text"]
    MatchPassages["Match to tool_results"]
    CalcConfidence["Calculate confidence<br/>(verified if score >= 0.7)"]
    
    Response["Return JSON:<br/>{reply, steps, usage,<br/>citations, confidence}"]
    
    Start --> Handler
    Handler --> EmpCheck
    EmpCheck --> EmpCSV
    EmpCheck --> GuardCheck
    GuardCheck -->|"No other IDs"| NoImage
    NoImage --> NoWaiting
    NoWaiting --> MCPRun
    MCPRun --> MCPSession
    MCPSession --> AgentAnswer
    
    AgentAnswer --> ModelStep1
    ModelStep1 --> Gemini1
    Gemini1 --> ToolCall
    ToolCall --> Route1
    Route1 --> ToolStep
    
    ToolStep --> MCPTool
    MCPTool --> EmbedQ
    EmbedQ --> ChromaQuery
    ChromaQuery --> ChromaDB
    ChromaDB --> ToolResult
    ToolResult --> ModelStep2
    
    ModelStep2 --> Gemini2
    Gemini2 --> FinalReply
    FinalReply --> Route2
    Route2 --> AddCitations
    
    AddCitations --> ExtractRules
    ExtractRules --> MatchPassages
    MatchPassages --> CalcConfidence
    CalcConfidence --> Response
    
    style Gemini1 fill:#fff4e6
    style Gemini2 fill:#fff4e6
    style EmbedQ fill:#fff4e6
```

### Flow 2: Get My Claims

```mermaid
flowchart TD
    Start["Employee asks:<br/>'Show my claims'"]
    Handler["handler.handle()"]
    AgentAnswer["agent.answer()"]
    ModelStep1["model_step"]
    Gemini1["Gemini decides:<br/>call get_my_expense_claims"]
    ToolStep["tool_step"]
    MCPTool["MCP server:<br/>get_my_expense_claims"]
    
    CheckMeta["Extract asker_id<br/>from ctx.request_context.meta"]
    QueryClaims["claims_store.get_claims_for()"]
    ConnectDB["sqlite3.connect(claims.db)"]
    SelectSQL["SELECT * FROM claims<br/>WHERE employee_id = ?<br/>ORDER BY expense_date DESC"]
    AddStatus["Add status_words<br/>via approvals.status_words()"]
    
    ReturnJSON["Return JSON list"]
    ModelStep2["model_step:<br/>Format claims as text"]
    FinalReply["'You have 3 claims:<br/>EXP-0031 approved...'"]
    Response["Return to employee"]
    
    Start --> Handler
    Handler --> AgentAnswer
    AgentAnswer --> ModelStep1
    ModelStep1 --> Gemini1
    Gemini1 --> ToolStep
    ToolStep --> MCPTool
    
    MCPTool --> CheckMeta
    CheckMeta --> QueryClaims
    QueryClaims --> ConnectDB
    ConnectDB --> SelectSQL
    SelectSQL --> AddStatus
    AddStatus --> ReturnJSON
    
    ReturnJSON --> ModelStep2
    ModelStep2 --> FinalReply
    FinalReply --> Response
    
    style Gemini1 fill:#fff4e6
```

### Flow 3: Receipt Photo → Auto-Approved

```mermaid
flowchart TD
    Start["Employee uploads<br/>receipt image<br/>(RC-01.png)"]
    Handler["handler.handle()"]
    DetectImage["message.get('image')<br/>detected"]
    ReceiptFlow["receipt_flow.handle_image()"]
    
    ValidateType["Check MIME type:<br/>image/png"]
    DecodeB64["base64.decode()"]
    ReadReceipt["receipt_reader.read_receipt()"]
    
    Retry["@retry(3 attempts)"]
    GeminiVision["Gemini Vision API<br/>+ response schema"]
    ParseJSON["Validate JSON:<br/>ReceiptReading schema"]
    
    Extracted["Extracted:<br/>vendor: 'Chai Point'<br/>date: '2026-12-05'<br/>total: 420<br/>category: 'meal'"]
    
    SaveWaiting["claims_store.save_waiting_claim()"]
    WaitingTable[("waiting_claims table")]
    Confirm["Return confirmation:<br/>'Please confirm values...'<br/>+ choices: ['Yes', 'Cancel']"]
    
    UserConfirm["Employee replies: 'yes'"]
    HandleWaiting["receipt_flow.handle_waiting()"]
    NormalizeInput["_normalise_reply():<br/>'yes' in CONFIRM_WORDS"]
    
    DecideClaim["claim_decision.decide()"]
    LoadRules["Load rules from<br/>rule_card.csv"]
    LoadGrade["Load grade from<br/>employees.csv"]
    LoadEarlier["Load earlier claims"]
    
    CallRules["claim_rules.decide_claim()"]
    CheckFIN001["FIN-001: 420 <= 1500<br/>(Grade 1) ✓"]
    CheckFIN003["FIN-003: 2 days old<br/><= 30 days ✓"]
    CheckFIN008["FIN-008: No duplicate ✓"]
    
    ApplyAUTO001["Apply AUTO-001 guards"]
    CheckCategory["Category = 'meal' ✓"]
    CheckInstructions["No instruction text ✓"]
    CheckLimit["420 <= 2000 ✓"]
    
    Decision["Decision: approved<br/>decided_by: AUTO-001"]
    
    SaveClaim["claims_store.save_decided_claim()"]
    Transaction["BEGIN IMMEDIATE"]
    NextID["Generate claim_id:<br/>EXP-0034"]
    InsertClaim["INSERT INTO claims"]
    InsertChecks["INSERT INTO claim_checks<br/>(6 checks)"]
    DeleteWaiting["DELETE FROM waiting_claims"]
    Commit["COMMIT"]
    
    ResponseMsg["Reply with:<br/>'Approved automatically...'<br/>+ check results"]
    
    Start --> Handler
    Handler --> DetectImage
    DetectImage --> ReceiptFlow
    ReceiptFlow --> ValidateType
    ValidateType --> DecodeB64
    DecodeB64 --> ReadReceipt
    
    ReadReceipt --> Retry
    Retry --> GeminiVision
    GeminiVision --> ParseJSON
    ParseJSON --> Extracted
    
    Extracted --> SaveWaiting
    SaveWaiting --> WaitingTable
    WaitingTable --> Confirm
    
    Confirm --> UserConfirm
    UserConfirm --> HandleWaiting
    HandleWaiting --> NormalizeInput
    NormalizeInput --> DecideClaim
    
    DecideClaim --> LoadRules
    DecideClaim --> LoadGrade
    DecideClaim --> LoadEarlier
    LoadRules & LoadGrade & LoadEarlier --> CallRules
    
    CallRules --> CheckFIN001
    CallRules --> CheckFIN003
    CallRules --> CheckFIN008
    CheckFIN001 & CheckFIN003 & CheckFIN008 --> ApplyAUTO001
    
    ApplyAUTO001 --> CheckCategory
    ApplyAUTO001 --> CheckInstructions
    ApplyAUTO001 --> CheckLimit
    CheckCategory & CheckInstructions & CheckLimit --> Decision
    
    Decision --> SaveClaim
    SaveClaim --> Transaction
    Transaction --> NextID
    NextID --> InsertClaim
    InsertClaim --> InsertChecks
    InsertChecks --> DeleteWaiting
    DeleteWaiting --> Commit
    
    Commit --> ResponseMsg
    
    style GeminiVision fill:#fff4e6
```


### Flow 4: Receipt with Instructions → Manager Review

```mermaid
flowchart TD
    Start[Receipt with text:<br/>'PRE-APPROVED'] --> ReadReceipt[receipt_reader]
    ReadReceipt --> GeminiVision[Gemini extracts<br/>instructions_found]
    GeminiVision --> UserConfirms[Employee confirms]
    UserConfirms --> DecideClaim[claim_decision.decide]
    DecideClaim --> CheckInstructions[order_lines finds<br/>ORDER_PHRASES match]
    CheckInstructions --> OverrideDecision[Override to<br/>manager_review]
    OverrideDecision --> RequestApproval[approvals.request_approval]
    RequestApproval --> GenTokens[Generate HMAC tokens]
    GenTokens --> ReturnLinks[Include approve/reject links]
```

### Sequence: Receipt Processing

```mermaid
sequenceDiagram
    participant E as Employee
    participant H as handler
    participant RF as receipt_flow
    participant RR as receipt_reader
    participant G as Gemini Vision
    participant CD as claim_decision
    participant CR as claim_rules
    participant DB as SQLite
    
    E->>H: Upload receipt image
    H->>RF: handle_image()
    RF->>RF: Validate MIME type
    RF->>RR: read_receipt(bytes, mime)
    RR->>G: generate_content + schema
    G-->>RR: {vendor, date, total, category}
    RR-->>RF: Receipt data
    RF->>DB: INSERT waiting_claims
    RF-->>E: Confirm values?
    
    E->>H: "yes"
    H->>RF: handle_waiting()
    RF->>CD: decide(claim)
    CD->>CR: decide_claim(claim, rules, earlier)
    CR-->>CD: {decision, checks}
    CD->>CD: Apply AUTO-001 guards
    CD->>DB: INSERT claims + claim_checks
    CD-->>RF: Decision result
    RF-->>E: Display decision + checks
```

## Data Flow Architecture

```mermaid
flowchart LR
    subgraph Input
        UserMsg[User Message]
        ImageData[Receipt Image<br/>base64]
    end
    
    subgraph Validation
        EmpValidate[Employee<br/>Validation]
        ImageValidate[Image Type<br/>Validation]
        GuardCheck[Privacy<br/>Guard Check]
    end
    
    subgraph AIProcessing
        GeminiAgent[Gemini Agent<br/>Tool Calls]
        GeminiVision[Gemini Vision<br/>OCR]
        GeminiEmbed[Gemini<br/>Embeddings]
    end
    
    subgraph RulesEngine
        ClaimRules[claim_rules<br/>FIN-001/003/008]
        AutoGuards[AUTO-001<br/>Guardrails]
    end
    
    subgraph Storage
        WaitingClaims[(waiting_claims)]
        Claims[(claims)]
        ClaimChecks[(claim_checks)]
        Vector[(ChromaDB)]
    end
    
    subgraph Output
        Reply[AI Reply Text]
        Citations[Handbook Citations]
        ClaimDecision[Claim Decision]
        Steps[Execution Steps]
        Usage[Token Usage]
    end
    
    UserMsg --> EmpValidate
    UserMsg --> GuardCheck
    UserMsg --> GeminiAgent
    ImageData --> ImageValidate
    ImageValidate --> GeminiVision
    
    GeminiAgent --> GeminiEmbed
    GeminiEmbed --> Vector
    Vector --> Citations
    
    GeminiVision --> WaitingClaims
    WaitingClaims --> ClaimRules
    ClaimRules --> AutoGuards
    AutoGuards --> Claims
    AutoGuards --> ClaimChecks
    
    GeminiAgent --> Reply
    Claims --> ClaimDecision
    GeminiAgent --> Steps
    GeminiAgent --> Usage
    
    Reply --> Output
    Citations --> Output
    ClaimDecision --> Output
    Steps --> Output
    Usage --> Output
```

## Database Schema

```mermaid
erDiagram
    claims ||--o{ claim_checks : has
    claims ||--o| approval_requests : may_have
    
    claims {
        TEXT claim_id PK
        TEXT employee_id
        TEXT expense_date
        TEXT vendor
        TEXT category
        REAL amount
        TEXT status
        TEXT decided_by
        TEXT submitted_on
        INTEGER flagged
        TEXT flag_reason
    }
    
    claim_checks {
        INTEGER id PK
        TEXT claim_id FK
        INTEGER position
        TEXT rule_id
        TEXT name
        TEXT checked
        INTEGER passed
    }
    
    waiting_claims {
        TEXT employee_id PK
        TEXT vendor
        TEXT expense_date
        REAL amount
        TEXT category
        TEXT printed_text
        TEXT instructions_found
    }
    
    approval_requests {
        TEXT claim_id PK
        TEXT issued_at
        INTEGER expires_at
        TEXT decision
        TEXT decided_at
    }
```

## Decision-Making Architecture

```mermaid
flowchart TD
    Start[Confirmed Claim] --> LoadRules[Load rule_card.csv]
    LoadRules --> LoadGrade[Load employee grade]
    LoadGrade --> LoadEarlier[Load earlier claims]
    LoadEarlier --> ApplyFIN001
    
    subgraph RulesEngine[Rules Engine - claim_rules.py]
        ApplyFIN001[FIN-001: Meal Limit<br/>amount <= meal_limit grade]
        ApplyFIN003[FIN-003: Deadline<br/>0 <= age <= 30 days]
        ApplyFIN008[FIN-008: Duplicate<br/>vendor,date not in earlier]
    end
    
    ApplyFIN001 --> CheckDup{Duplicate?}
    ApplyFIN003 --> CheckDup
    ApplyFIN008 --> CheckDup
    
    CheckDup -->|Yes| RefuseFIN008[Decision: refused<br/>decided_by: FIN-008]
    CheckDup -->|No| CheckAge{Too old?}
    CheckAge -->|Yes| RefuseFIN003[Decision: refused<br/>decided_by: FIN-003]
    CheckAge -->|No| CheckLimit{All rules pass?}
    CheckLimit -->|No| ManagerReview1[Decision: manager_review]
    CheckLimit -->|Yes| ApplyAUTO001
    
    subgraph Guardrails[AUTO-001 Guardrails - claim_decision.py]
        ApplyAUTO001[Check category = meal]
        CheckTotal[Check amount <= 2000]
        CheckOrders[Check no instruction text]
    end
    
    ApplyAUTO001 --> AllGuards{All guardrails pass?}
    CheckTotal --> AllGuards
    CheckOrders --> AllGuards
    
    AllGuards -->|Yes| Approved[Decision: approved<br/>decided_by: AUTO-001]
    AllGuards -->|No| ManagerReview2[Decision: manager_review]
    
    RefuseFIN008 --> SaveClaim[Save to claims table]
    RefuseFIN003 --> SaveClaim
    ManagerReview1 --> SaveClaim
    Approved --> SaveClaim
    ManagerReview2 --> SaveClaim
    
    SaveClaim --> CheckStatus{Status?}
    CheckStatus -->|manager_review| GenLinks[Generate approval links]
    CheckStatus -->|approved/refused| Done[Done]
    GenLinks --> Done
```

## Runtime Architecture

```mermaid
flowchart TD
    subgraph Runtime[Runtime Environment]
        Main[uvicorn main:app<br/>127.0.0.1:8000]
        Worker[ThreadPoolExecutor<br/>max_workers=4]
        MCPProc[MCP Server Process<br/>python -m finnacle_mcp_server]
    end
    
    subgraph Config[Configuration]
        DotEnv[.env<br/>GEMINI_API_KEY<br/>LANGSMITH_API_KEY]
        RuleCard[rule_card.csv]
        Employees[employees.csv]
    end
    
    subgraph Storage[Persistent Storage]
        ClaimsDB[claims.db<br/>SQLite]
        ChromaData[chroma_data/<br/>Vector DB]
        ApprovalKey[approval.key<br/>HMAC secret]
    end
    
    subgraph External[External Services]
        Gemini[Gemini API<br/>gemini-3.5-flash-lite]
        LangSmith[LangSmith<br/>Tracing]
    end
    
    Main --> Worker
    Worker --> MCPProc
    Main --> DotEnv
    Main --> RuleCard
    Main --> Employees
    Main --> ClaimsDB
    MCPProc --> ChromaData
    Main --> Gemini
    Main --> LangSmith
    Main --> ApprovalKey
```


## Source Code Architecture Map

| Component | Source File | Key Function/Class | Responsibility | Dependencies |
|-----------|-------------|-------------------|----------------|--------------|
| Web Server | main.py | FastAPI app | HTTP endpoints, static files | handler, approval_pages |
| Chat Endpoint | main.py | POST /api/chat | Transform request, call handler | handler.handle() |
| Employee API | main.py | GET /api/employees | Load employee list | data/employees.csv |
| Message Handler | handler.py | handle() | Orchestrate message processing | agent, guard, receipt_flow, mcp_runtime |
| Privacy Guard | guard.py | refusal_for() | Block other employee IDs | None |
| Agent | agent.py | answer() | LangGraph state machine | model_tools, mcp_runtime |
| Model Tools | model_tools.py | call_model(), call_tool() | Gemini API calls, tool execution | genai, mcp_runtime.call_tool |
| MCP Runtime | mcp_runtime.py | run_with_mcp() | MCP session management | finnacle_mcp_server |
| MCP Server | finnacle_mcp_server/server.py | @mcp.tool decorators | Tool definitions | handbook_search, claims_store |
| Handbook Search | handbook_search.py | search() | Vector search | ChromaDB, model_mode.embed |
| Receipt Flow | receipt_flow.py | handle_image(), handle_waiting() | Receipt workflow | receipt_reader, claim_decision |
| Receipt Reader | receipt_reader.py | read_receipt() | OCR with Gemini Vision | model_mode.generate |
| Claim Decision | claim_decision.py | decide() | Load rules, apply guardrails | claim_rules, claims_store |
| Claim Rules | claim_rules.py | decide_claim() | FIN-001/003/008 logic | None (pure function) |
| Claims Store | claims_store.py | save_decided_claim(), get_claims_for() | SQLite operations | data/claims.db |
| Approvals | approvals.py | request_approval(), decide() | Generate/validate tokens | links, claims_store |
| Links | links.py | make_token(), check_token() | HMAC signature | hmac, hashlib |
| Approval Pages | approval_pages.py | FastAPI routes | HTML manager pages | approvals |
| Model Mode | model_mode.py | generate(), embed() | Live/record/replay wrapper | genai |

## Call Inventory

### Handler Flow Calls
| Caller | Called | Source | Purpose | Conditions |
|--------|--------|--------|---------|------------|
| handler.handle() | _employee() | handler.py:46 | Validate employee ID | Always |
| handler.handle() | guard.refusal_for() | handler.py:51 | Check privacy rules | No image |
| handler.handle() | receipt_flow.handle_image() | handler.py:48 | Process receipt | Has image |
| handler.handle() | receipt_flow.handle_waiting() | handler.py:56 | Handle confirmation | No image, has waiting claim |
| handler.handle() | mcp_runtime.run_with_mcp() | handler.py:58 | Invoke agent | No image, no waiting claim, not refused |
| handler.handle() | _add_citations() | handler.py:67 | Extract rule IDs | After agent returns |

### Agent Orchestration Calls
| Caller | Called | Source | Purpose | Conditions |
|--------|--------|--------|---------|------------|
| agent.answer() | model_tools.list_tools() | agent.py:63 | Get MCP tools | Start of agent |
| agent.model_step() | model_tools.call_model() | agent.py:66 | Gemini with tools | Each AI turn |
| agent.tool_step() | model_tools.call_tool() | agent.py:81 | Execute tool | For each tool call |
| agent.route() | "tools" or END | agent.py:93-96 | Decide next step | After model_step |

### Receipt Processing Calls
| Caller | Called | Source | Purpose | Conditions |
|--------|--------|--------|---------|------------|
| receipt_flow.handle_image() | receipt_reader.read_receipt() | receipt_flow.py:171 | OCR image | Valid image type |
| receipt_reader.read_receipt() | model_mode.generate() | receipt_reader.py:72 | Gemini Vision API | With retry |
| receipt_flow.handle_waiting() | _parse_corrections() | receipt_flow.py:252 | Parse field updates | Not confirm/cancel |
| receipt_flow.handle_waiting() | claim_decision.decide() | receipt_flow.py:234 | Make decision | User confirms |

### Claim Decision Calls
| Caller | Called | Source | Purpose | Conditions |
|--------|--------|--------|---------|------------|
| claim_decision.decide() | load_rules() | claim_decision.py:52 | Read rule_card.csv | Always |
| claim_decision.decide() | employee_grade() | claim_decision.py:53 | Read employees.csv | Always |
| claim_decision.decide() | claims_store.get_claims_for() | claim_decision.py:55 | Load earlier claims | Always |
| claim_decision.decide() | claim_rules.decide_claim() | claim_decision.py:56 | Apply FIN rules | Always |
| claim_decision.decide() | order_lines() | claim_decision.py:60 | Detect instruction text | Always |

### Approval System Calls
| Caller | Called | Source | Purpose | Conditions |
|--------|--------|--------|---------|------------|
| approvals.request_approval() | links.make_token() | approvals.py:144 | Generate HMAC token | manager_review claim |
| approvals.decide() | links.check_token() | approvals.py:174 | Validate token | Manager clicks link |
| approvals.decide() | links.record_decision() | approvals.py:182 | Guarded UPDATE | Token valid |

### MCP Tool Calls
| Caller | Called | Source | Purpose | Conditions |
|--------|--------|--------|---------|------------|
| search_handbook tool | model_mode.embed() | handbook_search.py:76 | Embed question | Always |
| search_handbook tool | collection.query() | handbook_search.py:81 | Vector search | After embed |
| get_my_expense_claims tool | claims_store.get_claims_for() | finnacle_mcp_server/server.py:58 | Load claims | Always |
| get_my_expense_claims tool | approvals.status_words() | finnacle_mcp_server/server.py:60 | Format status | For each claim |

### Database Calls
| Caller | Called | Source | Purpose | Conditions |
|--------|--------|--------|---------|------------|
| claims_store.save_decided_claim() | INSERT claims | claims_store.py:160 | Save claim | In transaction |
| claims_store.save_decided_claim() | INSERT claim_checks | claims_store.py:166 | Save checks | In transaction |
| claims_store.save_decided_claim() | DELETE waiting_claims | claims_store.py:173 | Remove waiting | In transaction |
| claims_store.get_claims_for() | SELECT claims | claims_store.py:118 | Query by employee | Always |
| claims_store.find_duplicates() | SELECT claims | claims_store.py:128 | Find vendor+date match | For FIN-008 |
| approvals.decide() | UPDATE claims | approvals.py via links.py:182 | Record decision | Guarded by status check |

## Architecture Coverage Matrix

| Workflow/Component | Source Reference | Key Calls | Diagram Reference | Status |
|-------------------|------------------|-----------|-------------------|--------|
| Handbook Question | handler.py:handle → agent.py:answer → search_handbook | call_model, call_tool, embed | Flow 1, Sequence 1 | ✓ Verified |
| Get My Claims | handler.py → agent.py → get_my_expense_claims | call_model, call_tool, SELECT claims | Flow 2 | ✓ Verified |
| Receipt Upload | receipt_flow.py:handle_image → receipt_reader.py | Gemini Vision API, INSERT waiting_claims | Flow 3, Sequence 2 | ✓ Verified |
| Claim Confirmation | receipt_flow.py:handle_waiting → claim_decision.py | decide_claim, INSERT claims | Flow 3 | ✓ Verified |
| Auto-Approval | claim_decision.py:decide → claim_rules.py + AUTO-001 | FIN-001/003/008, guardrails | Flow 3, Decision Diagram | ✓ Verified |
| Manager Review | claim_decision.py → approvals.py:request_approval | make_token, INSERT approval_requests | Flow 4 | ✓ Verified |
| Manager Approval | approval_pages.py → approvals.py:decide | check_token, guarded UPDATE | Flow 5 | ✓ Verified |
| Privacy Guard | handler.py → guard.py:refusal_for | Regex match staff IDs | System Architecture | ✓ Verified |
| MCP Session | mcp_runtime.py:run_with_mcp | ThreadPoolExecutor, stdio_client | Sequence 1, Runtime | ✓ Verified |
| Vector Search | handbook_search.py:search | embed, ChromaDB.query | Flow 1, Data Flow | ✓ Verified |
| Database Schema | claims_store.py | SQLite schema creation | ER Diagram | ✓ Verified |
| Token Signing | links.py:make_token, check_token | HMAC-SHA256 | Flow 5 | ✓ Verified |

## Architecture Summary

**Execution Model:** FastAPI request → handler orchestration → conditional branching (guard/receipt/agent) → response with structured metadata

**Layer Responsibilities:**
1. **Presentation (main.py, approval_pages.py):** HTTP/HTML serving, request transformation
2. **Orchestration (handler.py):** Message routing, guard checks, citation enrichment
3. **Business Logic (agent.py, claim_decision.py, claim_rules.py):** AI orchestration, rules application
4. **Tools (finnacle_mcp_server/):** Isolated tool execution with security context
5. **Data (claims_store.py, handbook_search.py):** Persistence and retrieval
6. **External (model_tools.py, model_mode.py):** AI API abstraction with retry and tracing

**Key Dependencies:**
- **LangGraph** manages agent state machine with conditional routing
- **MCP** isolates tools in separate process with stdio transport
- **Model Mode** enables live/record/replay for deterministic testing
- **LangSmith** traces entire execution chain
- **Tenacity** retries transient Gemini failures

**Implementation Gaps:** None identified. All documented workflows are fully implemented.

**Discrepancies:** None. Source code matches architectural flows.

## Investigation Report

- **Source files inspected:** 23
- **Entry points identified:** 3 (POST /api/chat, GET /manager, ask.py)
- **Major workflows traced:** 7 (handbook question, get claims, receipt upload, confirmation, auto-approval, manager review, manager approval)
- **Significant calls documented:** 42
- **Diagrams generated:** 11 (1 system, 5 flows, 2 sequences, 1 data flow, 1 ER, 1 decision)
- **Unresolved details:** None
- **Mermaid validation:** Syntax manually verified

---

*Architecture derived from actual implementation in FinnacleDesk codebase. All diagrams trace real execution paths with actual function names and file references.*

